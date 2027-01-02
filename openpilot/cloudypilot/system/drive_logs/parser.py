import bz2
import json
from collections.abc import Iterable, Iterator
from itertools import pairwise
from pathlib import Path
from typing import Any

import numpy as np
import zstandard as zstd
from capnp.lib.capnp import KjException

from openpilot.cereal import log
from openpilot.common.transformations.orientation import rot_from_euler

FULL, STEERING, CRUISE, OFF = "full", "steering", "cruise", "off"
MODE_BY_STATE = {(True, True): FULL, (True, False): STEERING, (False, True): CRUISE, (False, False): OFF}

# qlogs sample the two engagement messages on different frames, so a change to both shows up as two changes
MODE_SETTLE_S = 0.15
# onroadEvents is only resent once a second while nothing changes
REASON_WINDOW_S = 1.1
REASON_SLACK_S = 0.05
ALERT_MERGE_S = 1.0

MAX_ERRORS_PER_SEGMENT = 100
MAX_MESSAGE_CHARS = 400
MAX_TRACEBACK_CHARS = 4000
HIDDEN_ERROR_SOURCES = ("athenad.py:", "isotp_parallel_query.py:", "prime_state.py:")

Summary = dict[str, Any]


def read_events(path: Path) -> Iterator[Any]:
  data = path.read_bytes()
  if data.startswith(b"BZh9"):
    data = bz2.decompress(data)
  elif data.startswith(b"\x28\xb5\x2f\xfd"):
    with zstd.ZstdDecompressor().stream_reader(data) as reader:
      data = reader.read()

  # A log cut off by power loss ends in a partial event
  try:
    yield from log.Event.read_multiple_bytes(data)
  except KjException:
    return


def event_type(event) -> str | None:
  try:
    return event.which()
  except KjException:
    return None  # written by a newer schema


def _real_cause(names: list[str]) -> str:
  # The car's cruise dropping out (pcmDisable) usually follows whatever really disengaged
  return next((name for name in reversed(names) if name != "pcmDisable"), names[-1])


def _disable_reason(events) -> tuple[str, str] | None:
  """The event that disengaged and who caused it."""
  for flag, by in (("immediateDisable", "system"), ("softDisable", "system"), ("userDisable", "driver")):
    names = [str(e.name) for e in events if getattr(e, flag)]
    if names:
      return _real_cause(names), by
  return None


def _alert_level(alert_type: str, status: str) -> str | None:
  if alert_type.startswith("startup"):
    return None
  if status == "critical":
    return "critical"
  if status == "userPrompt" or alert_type.endswith("/noEntry"):
    return "warning"
  return None


def _parse_error(raw: str) -> dict[str, Any]:
  try:
    record = json.loads(raw)
  except json.JSONDecodeError:
    record = None
  if not isinstance(record, dict):
    return {"message": raw[:MAX_MESSAGE_CHARS], "daemon": "", "source": "", "traceback": ""}

  message = record.get("msg", "")
  if isinstance(message, dict):
    fields = ", ".join(f"{k}={v}" for k, v in message.items() if k != "event")
    message = f"{message.get('event', 'event')}: {fields}"
  return {
    "message": str(message)[:MAX_MESSAGE_CHARS],
    "daemon": str((record.get("ctx") or {}).get("daemon", "")),
    "source": f"{Path(str(record.get('filename', ''))).name}:{record.get('lineno', '')}",
    "traceback": str(record.get("exc_info") or "")[-MAX_TRACEBACK_CHARS:],
  }


def _settle(modes: list[tuple[float, str]]) -> list[tuple[float, str]]:
  settled: list[tuple[float, str]] = []
  for i, (t, mode) in enumerate(modes):
    if settled and i + 1 < len(modes) and modes[i + 1][0] - t < MODE_SETTLE_S:
      modes[i + 1] = (t, modes[i + 1][1])
      continue
    if not settled or settled[-1][1] != mode:
      settled.append((t, mode))
  return settled


def summarize(events: Iterable[Any]) -> Summary:
  """Engagement, alerts and errors of one segment, with times in seconds since the drive started."""
  drive_start = first = last = None
  epoch = car = None
  enabled = False
  mads_available = mads_active = False
  modes: list[tuple[float, str]] = []
  disables: list[tuple[float, str, str]] = []
  alerts: list[dict[str, Any]] = []
  alert_type = ""
  errors: dict[str, dict[str, Any]] = {}

  for event in events:
    which = event_type(event)
    if which is None or which == "sentinel":
      continue
    if drive_start is None:
      drive_start = event.logMonoTime
    if which == "initData":
      # Every segment repeats the drive's first initData, timestamp included
      drive_start = event.logMonoTime
      continue

    t = round((event.logMonoTime - drive_start) / 1e9, 2)
    first = t if first is None else first
    last = t if last is None else max(last, t)

    if which in ("selfdriveState", "selfdriveStateSP"):
      if which == "selfdriveStateSP":
        mads = event.selfdriveStateSP.mads
        mads_available, mads_active = mads.available, mads.active
      else:
        state = event.selfdriveState
        enabled = state.enabled
        if state.alertType != alert_type:
          alert_type = state.alertType
          if level := _alert_level(alert_type, str(state.alertStatus)):
            alerts.append({"t": t, "end": t, "level": level, "type": alert_type, "title": state.alertText1, "text": state.alertText2})
        elif alerts and alerts[-1]["type"] == alert_type:
          alerts[-1]["end"] = t

      mode = MODE_BY_STATE[mads_active if mads_available else enabled, enabled]
      if not modes or modes[-1][1] != mode:
        modes.append((t, mode))
    elif which == "onroadEvents":
      if reason := _disable_reason(event.onroadEvents):
        disables.append((t, *reason))
    elif which == "onroadEventsSP":
      if reason := _disable_reason(event.onroadEventsSP.events):
        disables.append((t, *reason))
    elif which == "errorLogMessage":
      error = _parse_error(event.errorLogMessage)
      key = error["source"] if error["source"].strip(":") else error["message"]
      if key in errors:
        errors[key]["count"] += 1
      elif len(errors) < MAX_ERRORS_PER_SEGMENT:
        errors[key] = {"t": t, "count": 1, **error}
    elif which == "carParams":
      car = event.carParams.carFingerprint
    elif which == "clocks" and event.clocks.wallTimeNanos:
      epoch = event.clocks.wallTimeNanos / 1e9 - t

  return {
    "start": first or 0.0, "end": last or 0.0, "epoch": epoch, "car": car,
    "modes": modes, "disables": disables, "alerts": alerts, "errors": list(errors.values()),
  }


def _disengagements(modes: list[tuple[float, str]], disables: list[tuple[float, str, str]]) -> list[dict[str, Any]]:
  found = []
  for (_, before), (t, after) in pairwise(modes):
    lost_steering = before in (FULL, STEERING) and after in (CRUISE, OFF)
    lost_cruise = before in (FULL, CRUISE) and after in (STEERING, OFF)
    if not lost_steering and not lost_cruise:
      continue
    nearby = {reason: by for dt, reason, by in disables if -REASON_WINDOW_S <= dt - t <= REASON_SLACK_S}
    reason = _real_cause(list(nearby)) if nearby else ""
    found.append({"t": t, "from": before, "to": after, "reason": reason, "by": nearby.get(reason, "")})
  return found


def combine(summaries: Iterable[Summary]) -> Summary:
  """Joins consecutive segments, so changes on a segment boundary aren't missed or counted twice."""
  modes: list[tuple[float, str]] = []
  disables: list[tuple[float, str, str]] = []
  alerts: list[dict[str, Any]] = []
  errors: list[dict[str, Any]] = []
  epoch = car = None

  for summary in summaries:
    modes += [(t, mode) for t, mode in summary["modes"]]
    disables += summary["disables"]
    errors += [e for e in summary["errors"] if not e["source"].startswith(HIDDEN_ERROR_SOURCES)]
    epoch = summary["epoch"] or epoch
    car = summary["car"] or car
    for alert in summary["alerts"]:
      if alerts and alerts[-1]["type"] == alert["type"] and alert["t"] - alerts[-1]["end"] < ALERT_MERGE_S:
        alerts[-1]["end"] = alert["end"]
      else:
        alerts.append(dict(alert))

  modes = _settle(modes)
  return {
    "epoch": epoch, "car": car, "modes": modes, "alerts": alerts, "errors": errors,
    "disengagements": _disengagements(modes, sorted(disables, key=lambda d: d[0])),
  }


def _round(value: float, digits: int) -> float | None:
  return round(float(value), digits) if np.isfinite(value) else None


def steering(events: Iterable[Any]) -> dict[str, Any]:
  """Requested, sent and measured steering for every carState in a segment, left positive."""
  rows: list[tuple] = []
  yaw_rates: list[tuple[float, float]] = []
  calib_from_device = np.eye(3)
  drive_start = None
  control = output = controls = None
  angle_control = False

  for event in events:
    which = event_type(event)
    if drive_start is None or which == "initData":
      drive_start = event.logMonoTime
    if which == "carControl":
      control = event.carControl
    elif which == "carOutput":
      output = event.carOutput.actuatorsOutput
    elif which == "controlsState":
      controls = event.controlsState
      angle_control = controls.lateralControlState.which() == "angleState"
    elif which == "extrinsicsCalibration":
      calib_from_device = rot_from_euler(list(event.extrinsicsCalibration.rpyCalib)).T
    elif which == "deviceMotion" and event.deviceMotion.angularVelocityDevice.valid:
      rate = event.deviceMotion.angularVelocityDevice
      yaw_rates.append((event.logMonoTime, calib_from_device[2] @ (rate.x, rate.y, rate.z)))
    elif which == "carState" and control is not None and output is not None and controls is not None:
      state = event.carState
      active = control.latActive
      rows.append((
        event.logMonoTime,
        round(control.actuators.steeringAngleDeg, 3) if active and angle_control else None,
        round(output.steeringAngleDeg, 3) if active and angle_control else None,
        round(state.steeringAngleDeg, 3),
        # Curvature and yaw rate are right positive
        round(-controls.desiredCurvature * state.vEgo ** 2, 3) if active else None,
        round(state.steeringTorque, 1),
        round(output.torqueOutputCan, 3) if active else None,
        state.vEgo,
        int(state.steeringPressed),
      ))

  rows.sort(key=lambda row: row[0])
  names = ("t", "requested", "sent", "actual", "latAccelRequested", "driverTorque", "output", "speed", "pressed")
  columns = zip(*rows, strict=True) if rows else ([] for _ in names)
  data = {name: list(column) for name, column in zip(names, columns, strict=True)}

  # deviceMotion is only 20 Hz, so holding its last value would add lag to the chart
  yaw_rates.sort()
  yaw_rate = np.interp(data["t"], *zip(*yaw_rates, strict=True), left=np.nan, right=np.nan) if yaw_rates else np.full(len(rows), np.nan)
  return {
    **data,
    "angleControl": angle_control,
    "t": [round((t - drive_start) / 1e9, 3) for t in data["t"]],
    "latAccel": [_round(-rate * speed, 3) for rate, speed in zip(yaw_rate, data["speed"], strict=True)],
    "speed": [round(speed, 2) for speed in data["speed"]],
  }
