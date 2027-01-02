import json
import math
import os
import shutil
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import Mock, patch

import zstandard as zstd
from flask import Flask

from openpilot.cereal import messaging
from openpilot.cloudypilot.system.drive_logs import cache, web, worker
from openpilot.cloudypilot.system.drive_logs import road as road_module
from openpilot.cloudypilot.system.drive_logs.drives import find_drives
from openpilot.cloudypilot.system.drive_logs.parser import combine, read_events, steering, summarize
from openpilot.cloudypilot.system.drive_logs.tuning import combine_tuning, compare, measure
from openpilot.common.test import OpenpilotTestCase

DRIVE = "000000db--ee9fe46e57"
DRIVE_START_NS = 50_000_000_000


def event(t, which, size=None, **fields):
  msg = messaging.new_message(which, size) if size is not None else messaging.new_message(which)
  msg.logMonoTime = DRIVE_START_NS + round(t * 1e9)
  for name, value in fields.items():
    setattr(getattr(msg, which), name, value)
  return msg


def init(commit="", params=None, **fields):
  msg = event(0, "initData", gitCommit=commit, **fields)
  msg.initData.params.entries = [{"key": key, "value": value} for key, value in (params or {}).items()]
  return msg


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


def driving(seconds, requested=10., actual=9., speed=30., curvature=0., yaw_rate=0., pressed=(), blinker=False, off=()):
  events = [event(0, "carParams", carFingerprint="KIA_EV9")]
  for i in range(round(seconds * 10)):
    t = i / 10
    # qlogs sample these on different frames
    control = event(t + 0.03, "carControl", latActive=t not in off)
    control.carControl.actuators.steeringAngleDeg = requested(t + 0.03) if callable(requested) else requested
    controls = event(t + 0.06, "controlsState", desiredCurvature=curvature)
    controls.controlsState.lateralControlState.init("angleState")
    angle = actual(t) if callable(actual) else actual
    events += [
      event(t, "carState", vEgo=speed, steeringAngleDeg=angle, steeringPressed=t in pressed, leftBlinker=blinker), control, controls,
      event(t, "deviceMotion", angularVelocityDevice={"z": yaw_rate, "valid": True}),
    ]
  return [init("abc"), *events]


class TestMeasure(OpenpilotTestCase):
  def _cell(self, name="fast-straight", **kwargs):
    return measure(driving(20, **kwargs))["cells"][name]

  def _angle_error(self, **kwargs):
    cell = self._cell(**kwargs)
    return cell["angleError"] / cell["angleSamples"]

  def test_errors(self):
    self.assertAlmostEqual(self._angle_error(), 1., places=3)
    cell = self._cell("fast-curve", curvature=0.002, yaw_rate=0.05)
    self.assertAlmostEqual(cell["accelError"] / cell["accelSamples"], 0.002 * 30 ** 2 - 0.05 * 30, places=3)

  def test_moving_wheel_has_no_sampling_error(self):
    self.assertLess(self._angle_error(requested=lambda t: 20 * t, actual=lambda t: 20 * t), 0.01)

  def test_speed_bands(self):
    for speed, name in ((5, "slow-straight"), (15, "medium-straight"), (30, "fast-straight")):
      self.assertEqual(list(measure(driving(5, speed=speed))["cells"]), [name])
    self.assertEqual(measure(driving(5, speed=1))["cells"], {})

  def test_hands_on_is_an_override_not_an_error(self):
    held = {i / 10 for i in range(50, 71)}
    cell = self._cell(pressed=held, actual=lambda t: 30. if t in held else 9.)
    self.assertEqual(cell["overrides"], 1)
    self.assertAlmostEqual(cell["angleError"] / cell["angleSamples"], 1., places=3)

  def test_flickering_press_is_one_override(self):
    self.assertEqual(self._cell(pressed={5., 5.3, 5.6, 9.})["overrides"], 2)

  def test_override_that_turns_steering_off(self):
    self.assertEqual(self._cell(pressed={5., 5.1}, off={i / 10 for i in range(50, 200)})["overrides"], 1)

  def test_lane_change_nudge_is_not_an_override(self):
    self.assertEqual(self._cell(pressed={5.}, blinker=True)["overrides"], 0)

  def test_only_steering_time_counts(self):
    cell = self._cell(off={i / 10 for i in range(100, 200)})
    self.assertAlmostEqual(cell["seconds"], 10, delta=0.3)
    self.assertEqual(measure(driving(5, off={i / 10 for i in range(50)}))["cells"], {})

  def test_learned_values(self):
    params = event(1, "vehicleParameters", valid=True, steerRatio=15.5, stiffnessFactor=1.25, angleOffsetAverageDeg=-0.5)
    learned = {"steerRatio": 15.5, "stiffness": 1.25, "angleOffset": -0.5}
    self.assertEqual(measure([init(), params, event(2, "lateralDelay", lateralDelay=0.3)])["learned"], learned)
    delay = event(2, "lateralDelay", lateralDelay=0.25, status="estimated")
    self.assertEqual(measure([init(), params, event(1.5, "vehicleParameters", steerRatio=9.), delay])["learned"], {**learned, "delay": 0.25})

  def test_build(self):
    params = {"UseCustomSR": b"1", "CustomSR": b"14.5", "LagdToggle": b"1", "CameraOffset": b"0.0", "ModelManager_ActiveBundle": b'{"displayName": "Fancy"}'}
    build = measure([init("build", params, gitSrcCommit="source", gitSrcCommitDate="1765600000 2025-12-13 04:26:40 +0000")])["build"]
    self.assertEqual((build["commit"], build["commitDate"], build["customSteerRatio"]), ("source", 1765600000, 14.5))
    self.assertEqual(build["settings"], ["steer ratio 14.5", "Fancy model"])
    self.assertEqual(measure([init("build", {"CustomSR": b"14.5", "CameraOffset": b"bad", "ModelManager_ActiveBundle": b"{"})])["build"]["settings"], [])


class TestCompare(OpenpilotTestCase):
  def _drive(self, start, commit="abc", params=None):
    segment = measure([init(commit, params), *driving(5)[1:]])
    return {"id": str(start), "start": start, "stored": True, **combine_tuning([segment, None, segment])}

  def test_segments_add_up(self):
    one = measure(driving(5))["cells"]["fast-straight"]
    self.assertEqual(self._drive(1)["cells"]["fast-straight"], {name: 2 * value for name, value in one.items()})

  def test_groups_by_code_and_settings(self):
    custom = {"UseCustomSR": b"1", "CustomSR": b"15"}
    result = compare([self._drive(1), self._drive(2, params=custom), self._drive(3), self._drive(4, "def")])
    self.assertEqual([(v["commit"], v["settings"], [d["id"] for d in v["drives"]]) for v in result["versions"]],
                     [("def", [], ["4"]), ("abc", [], ["3", "1"]), ("abc", ["steer ratio 15"], ["2"])])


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
    with patch.object(sys, "argv", ["worker", "summarize", DRIVE]), patch.object(os, "nice"):
      worker.main()
    return cache.DriveCache(DRIVE, find_drives()[DRIVE])

  def _get(self, path, page="drives"):
    app = Flask(__name__)
    app.register_blueprint(web.drive_logs)
    response = app.test_client().get(f"/drives/api/{page}{path}")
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

  def _road(self, drive, minutes=1, speed=20.0, curvature=0.01):
    for segment in range(minutes):
      events = []
      for i in range(600):
        t = 60 * segment + i / 10
        events += [event(t, "controlsState", curvature=curvature), event(t + 0.01, "carState", vEgo=speed)]
      write_log(self.root / f"{drive}--{segment}" / "qlog.zst", [init(), *events])

  def _update_road(self):
    with patch.object(sys, "argv", ["worker", "road"]), patch.object(os, "nice"):
      worker.main()
    return cache.load_road()

  def test_road_covers_the_newest_long_enough_drive(self):
    self._road("00000001--aaaaaaaaaa", minutes=2)
    self._road("00000002--bbbbbbbbbb", speed=2.0)
    os.utime(self.root / "00000002--bbbbbbbbbb--0" / "qlog.zst", (4e9, 4e9))
    road = self._update_road()
    self.assertEqual((road["newest"], road["drive"]), ("00000002--bbbbbbbbbb", "00000001--aaaaaaaaaa"))
    self.assertAlmostEqual(len(road["speed"]) * road["step"], 20 * 120, delta=30)
    self.assertEqual((set(road["speed"]), set(road["curvature"])), ({20.0}, {0.01}))

  def test_steering_is_requested_only_while_active(self):
    events = []
    for i in range(1200):
      t = i / 10
      events += [event(t, "controlsState", curvature=0.004, desiredCurvature=0.005), event(t, "carControl", latActive=t >= 60),
                 event(t + 0.01, "carState", vEgo=20.0 if t < 100 else 0.0)]
    write_log(self.root / "00000001--aaaaaaaaaa--0" / "qlog.zst", [init(), *events])
    steering = self._update_road()["steering"]
    self.assertEqual(set(steering["actual"]), {-1.6})
    self.assertAlmostEqual(len(steering["actual"]) * steering["step"], 100, delta=0.5)
    self.assertEqual((set(steering["requested"][:595]), set(steering["requested"][605:])), ({None}, {-2.0}))

  def test_road_skips_unreadable_segments_and_is_kept(self):
    self._road("00000001--aaaaaaaaaa", minutes=2)
    (self.root / "00000001--aaaaaaaaaa--2").mkdir()
    (self.root / "00000001--aaaaaaaaaa--2" / "qlog.zst").write_bytes(b"\x28\xb5\x2f\xfdgarbage")
    os.utime(self.root / "00000001--aaaaaaaaaa--2" / "qlog.zst", (4e9, 4e9))
    road = self._update_road()
    self.assertEqual(road["drive"], "00000001--aaaaaaaaaa")
    with patch.object(road_module, "read_events") as read:
      self.assertEqual(self._update_road(), road)
      read.assert_not_called()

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
    self.assertEqual((listed[0]["span"], listed[0]["modes"]), ([0, 120], [[1, "full"], [60, "off"]]))
    self.assertEqual(self._get(f"/{DRIVE}")[1]["disengagements"][0]["t"], 60)
    self.assertEqual(self._get("/..")[0], 404)
    self.assertEqual(self._get(f"/{DRIVE}/steering/9")[0], 404)

  def test_drive_missing_its_first_minute(self):
    shutil.rmtree(self.root / f"{DRIVE}--0")
    self.assertEqual([(d["minutes"], d["span"], d["modes"]) for d in self._get("")[1]["drives"]], [(1, [60, 120], None)])

  def test_tuning_outlives_the_drive(self):
    write_log(self.root / f"{DRIVE}--0" / "qlog.zst", driving(5))
    with patch.object(web.summarizer, "request", return_value=True) as request:
      unread = self._get("", "tuning")[1]
      self.assertEqual((unread["unread"], unread["reading"], unread["versions"]), (1, True, []))
      request.assert_called_once_with([DRIVE], read_ahead=True)

      self._summarize()
      [version] = self._get("", "tuning")[1]["versions"]
      self.assertEqual((version["commit"], version["car"], version["drives"][0]["stored"]), ("abc", "KIA_EV9", True))

      for path in self.root.glob(f"{DRIVE}--*"):
        shutil.rmtree(path)
      cache.prune([])
      after = self._get("", "tuning")[1]
      self.assertEqual((after["unread"], after["versions"][0]["drives"][0]["stored"]), (0, False))

  def test_partly_deleted_drive_keeps_its_tuning(self):
    write_log(self.root / f"{DRIVE}--0" / "qlog.zst", driving(5))
    self._summarize()
    before = cache.load_tuning()[DRIVE]
    shutil.rmtree(self.root / f"{DRIVE}--0")
    (self.cache_dir / f"{DRIVE}.json").unlink()
    self.assertEqual(self._summarize().missing, [])
    self.assertEqual(cache.load_tuning()[DRIVE], before)
