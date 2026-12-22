import json
import math
import os
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import Mock, patch

import zstandard as zstd
from flask import Flask

from openpilot.cereal import messaging
from openpilot.cloudypilot.system.drive_logs import cache, web, worker
from openpilot.cloudypilot.system.drive_logs.drives import find_drives
from openpilot.cloudypilot.system.drive_logs.parser import combine, read_events, steering, summarize
from openpilot.common.test import OpenpilotTestCase

DRIVE = "000000db--ee9fe46e57"
DRIVE_START_NS = 50_000_000_000


def event(t, which, size=None, **fields):
  msg = messaging.new_message(which, size) if size is not None else messaging.new_message(which)
  msg.logMonoTime = DRIVE_START_NS + round(t * 1e9)
  for name, value in fields.items():
    setattr(getattr(msg, which), name, value)
  return msg


def init():
  return event(0, "initData")


def engagement(t, enabled, mads=None, alert="", status="normal", title=""):
  msgs = [event(t, "selfdriveState", enabled=enabled, alertType=alert, alertStatus=status, alertText1=title)]
  if mads is not None:
    msgs.append(event(t, "selfdriveStateSP", mads={"available": True, "active": mads, "enabled": mads}))
  return msgs


def disable(t, name, flag="userDisable"):
  msg = event(t, "onroadEvents", size=1)
  msg.onroadEvents[0] = {"name": name, flag: True}
  return msg


def error(t, raw):
  msg = messaging.new_message(None, errorLogMessage=raw)
  msg.logMonoTime = DRIVE_START_NS + round(t * 1e9)
  return msg


def segment(*events):
  return summarize([init(), *events])


def write_log(path, events):
  path.parent.mkdir(parents=True, exist_ok=True)
  path.write_bytes(zstd.compress(b"".join(e.to_bytes() for e in events)))


class TestSummarize(OpenpilotTestCase):
  def test_disengagement_reason_and_time(self):
    result = combine([segment(*engagement(1, True), disable(5, "pedalPressed"), disable(5.02, "pcmDisable"), *engagement(5.05, False))])
    self.assertEqual(result["disengagements"], [{"t": 5.05, "from": "full", "to": "off", "reason": "pedalPressed", "by": "driver"}])

  def test_system_disengagement(self):
    result = combine([segment(*engagement(1, True), disable(5, "steerUnavailable", "immediateDisable"), *engagement(5, False))])
    self.assertEqual(result["disengagements"][0]["by"], "system")

  def test_old_disable_event_is_not_the_reason(self):
    result = combine([segment(*engagement(1, True), disable(3, "buttonCancel"), *engagement(5, False))])
    self.assertEqual(result["disengagements"][0]["reason"], "")

  def test_disengagement_on_segment_boundary(self):
    result = combine([segment(*engagement(59.9, True), disable(59.95, "pedalPressed")), segment(*engagement(60, False))])
    self.assertEqual([(d["t"], d["reason"]) for d in result["disengagements"]], [(60, "pedalPressed")])

  def test_mads_keeps_steering_when_cruise_drops(self):
    result = combine([segment(*engagement(1, True, mads=True), *engagement(5, False, mads=True), *engagement(9, False, mads=False))])
    self.assertEqual([(d["from"], d["to"]) for d in result["disengagements"]], [("full", "steering"), ("steering", "off")])

  def test_staggered_qlog_samples_are_one_disengagement(self):
    late_mads = event(5.09, "selfdriveStateSP", mads={"available": True, "active": False, "enabled": False})
    result = combine([segment(*engagement(1, True, mads=True), *engagement(5, False), late_mads)])
    self.assertEqual([(d["t"], d["from"], d["to"]) for d in result["disengagements"]], [(5, "full", "off")])

  def test_engaged_at_end_of_drive_is_not_a_disengagement(self):
    self.assertEqual(combine([segment(*engagement(1, True), *engagement(50, True))])["disengagements"], [])

  def test_alerts(self):
    alert = {"alert": "steerSaturated/warning", "status": "userPrompt", "title": "Take Control"}
    result = combine([
      segment(*engagement(1, True, alert="startupMaster/permanent", status="userPrompt"), *engagement(59, True, **alert), *engagement(59.9, True, **alert)),
      segment(*engagement(60, True, **alert), *engagement(62, True, **alert), *engagement(62.1, True)),
    ])
    self.assertEqual([(a["t"], a["end"], a["level"], a["title"]) for a in result["alerts"]], [(59, 62, "warning", "Take Control")])

  def test_errors_group_by_source(self):
    raw = '{"msg": "bad %d", "filename": "/data/openpilot/modeld.py", "lineno": 3, "ctx": {"daemon": "modeld"}, "exc_info": "Traceback"}'
    result = segment(error(1, raw % 1), error(2, raw % 2), error(3, "not json"))
    self.assertEqual([(e["t"], e["count"], e["source"], e["message"]) for e in result["errors"]], [(1, 2, "modeld.py:3", "bad 1"), (3, 1, "", "not json")])


class TestSteering(OpenpilotTestCase):
  def _events(self, lat_active, angle=True):
    control = event(1, "carControl", latActive=lat_active)
    control.carControl.actuators.steeringAngleDeg = 10.
    output = event(1, "carOutput")
    output.carOutput.actuatorsOutput.steeringAngleDeg = 9.
    controls = event(1, "controlsState", desiredCurvature=0.02, curvature=0.01)
    controls.controlsState.lateralControlState.init("angleState" if angle else "torqueState")
    motion = [event(t, "deviceMotion", angularVelocityDevice={"z": z, "valid": True}) for t, z in ((1, -0.1), (1.05, -0.2))]
    states = [event(t, "carState", steeringAngleDeg=8., vEgo=10.) for t in (1.025, 1.06)]
    return [init(), control, output, controls, motion[0], states[0], motion[1], states[1]]

  def test_angle_control(self):
    data = steering(self._events(True))
    self.assertTrue(data["angleControl"])
    self.assertEqual([data[k] for k in ("t", "requested", "sent", "actual")], [[1.025, 1.06], [10.] * 2, [9.] * 2, [8.] * 2])

  def test_request_is_blank_while_not_steering(self):
    data = steering(self._events(False))
    self.assertEqual([data[k] for k in ("requested", "sent", "actual", "latAccelRequested")], [[None] * 2, [None] * 2, [8.] * 2, [None] * 2])

  def test_other_cars_have_no_requested_angle(self):
    data = steering(self._events(True, angle=False))
    self.assertEqual([data[k] for k in ("requested", "sent", "latAccelRequested")], [[None] * 2, [None] * 2, [-2.] * 2])

  def test_measured_lateral_accel(self):
    # Interpolated between yaw rate samples, and blank past the last one
    self.assertEqual(steering(self._events(True))["latAccel"], [1.5, None])

  def test_measured_lateral_accel_corrects_for_mount_pitch(self):
    events = self._events(True)
    events.insert(1, event(0.5, "extrinsicsCalibration", rpyCalib=[0., 0.2, 0.]))
    self.assertAlmostEqual(steering(events)["latAccel"][0], 1.5 * math.cos(0.2), places=3)

  def test_no_motion_data(self):
    self.assertEqual(steering([e for e in self._events(True) if e.which() != "deviceMotion"])["latAccel"], [None] * 2)


class TestSummarizer(OpenpilotTestCase):
  def setUp(self):
    super().setUp()
    self.procs = [Mock(**{"poll.return_value": None}) for _ in range(3)]
    popen = patch.object(web.subprocess, "Popen", side_effect=self.procs)
    popen.start()
    self.addCleanup(popen.stop)
    self.summarizer = web.Summarizer()

  def test_opened_drives_take_turns(self):
    self.summarizer.request(["a"])
    for drive in ("b", "a", "b"):
      self.assertTrue(self.summarizer.request([drive]))
    self.procs[0].terminate.assert_not_called()
    self.procs[0].poll.return_value = self.procs[0].returncode = 0
    self.summarizer.request(["b"])
    self.assertEqual(self.summarizer.drives, ["b"])

  def test_opened_drive_interrupts_read_ahead(self):
    self.summarizer.request(["a", "b"], read_ahead=True)
    self.summarizer.request(["b"])
    self.procs[0].terminate.assert_called_once()
    self.summarizer.request(["a", "c"], read_ahead=True)
    self.assertEqual(self.summarizer.drives, ["b"])


class TestFiles(OpenpilotTestCase):
  def setUp(self):
    super().setUp()
    tmp = tempfile.TemporaryDirectory()
    self.addCleanup(tmp.cleanup)
    self.root, self.cache_dir = Path(tmp.name) / "realdata", Path(tmp.name) / "cache"
    env = patch.dict(os.environ, {"LOG_ROOT": str(self.root)})
    env.start()
    self.addCleanup(env.stop)
    cache_dir = patch.object(cache, "CACHE_DIR", self.cache_dir)
    cache_dir.start()
    self.addCleanup(cache_dir.stop)

    write_log(self.root / f"{DRIVE}--0" / "qlog.zst", [init(), *engagement(1, True)])
    write_log(self.root / f"{DRIVE}--1" / "qlog.zst", [init(), *engagement(60, False)])
    (self.root / "boot").mkdir()

  def _summarize(self):
    worker.summarize_drive(cache.DriveCache(DRIVE, find_drives()[DRIVE]))
    return cache.DriveCache(DRIVE, find_drives()[DRIVE])

  def _get(self, path):
    app = Flask(__name__)
    app.register_blueprint(web.drive_logs)
    response = app.test_client().get(f"/drives/api/drives{path}")
    return response.status_code, json.loads(response.data) if response.is_json else None

  def test_truncated_log_keeps_whole_events(self):
    path = self.root / "cut" / "qlog"
    write_log(path, [])
    path.write_bytes(b"".join(e.to_bytes() for e in (init(), *engagement(1, True), *engagement(2, True)))[:-20])
    self.assertEqual(len(list(read_events(path))), 2)

  def test_cache_is_dropped_when_the_log_changes(self):
    self.assertEqual(self._summarize().missing, [])
    write_log(self.root / f"{DRIVE}--1" / "qlog.zst", [init(), *engagement(60, True), *engagement(61, True)])
    self.assertEqual(cache.DriveCache(DRIVE, find_drives()[DRIVE]).missing, [1])

  def test_unreadable_segment_does_not_block_the_drive(self):
    (self.root / f"{DRIVE}--1" / "qlog.zst").write_bytes(b"\x28\xb5\x2f\xfdgarbage")
    result = self._summarize()
    self.assertEqual(result.missing, [])
    self.assertEqual([s["failed"] for s in result.summaries()], [False, True])

  def test_nothing_is_parsed_while_driving(self):
    with patch.object(worker, "is_parked", return_value=False):
      self.assertEqual(self._summarize().missing, [0, 1])

    with patch.object(web, "is_parked", return_value=False), patch.object(web.subprocess, "Popen") as popen, patch.object(web.subprocess, "run") as run:
      self.assertFalse(self._get("")[1]["parked"])
      self.assertEqual(self._get(f"/{DRIVE}")[1]["unread"], [0, 1])
      self.assertEqual(self._get(f"/{DRIVE}/steering/0")[0], 409)
      popen.assert_not_called()
      run.assert_not_called()

  def test_car_starting_while_a_chart_is_queued(self):
    parked = [True]
    with patch.object(web, "is_parked", side_effect=lambda: parked[0]), patch.object(web.subprocess, "run") as run, ThreadPoolExecutor() as pool:
      with web.steering_lock:
        request = pool.submit(self._get, f"/{DRIVE}/steering/0")
        time.sleep(0.1)
        parked[0] = False
      self.assertEqual(request.result(timeout=5)[0], 409)
      run.assert_not_called()

  def test_api(self):
    self._summarize()
    listed = self._get("")[1]["drives"]
    self.assertEqual([(d["id"], d["minutes"], d["counts"]["disengagements"]) for d in listed], [(DRIVE, 2, 1)])
    self.assertEqual(self._get(f"/{DRIVE}")[1]["disengagements"][0]["t"], 60)
    self.assertEqual(self._get("/..")[0], 404)
    self.assertEqual(self._get(f"/{DRIVE}/steering/9")[0], 404)
