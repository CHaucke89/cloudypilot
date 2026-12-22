import json
import re
from collections import defaultdict
from collections.abc import Callable, Iterable
from typing import Any

import numpy as np

from openpilot.cloudypilot.system.drive_logs.parser import event_type
from openpilot.common.constants import CV
from openpilot.common.transformations.orientation import rot_from_euler

SPEED_BANDS = (("slow", 0.), ("medium", 25 * CV.MPH_TO_MS), ("fast", 50 * CV.MPH_TO_MS))
CURVE_LAT_ACCEL = 0.5  # m/s^2
MIN_SPEED = 5 * CV.MPH_TO_MS
# The wheel needs a moment to get back to the requested angle after an override or engaging
SETTLE_S = 1.0
# qlogs keep every tenth sample of the 100 Hz messages
SAMPLE_S = 0.1
MAX_GAP_S = 0.5
MAX_TIME_S = 1e9

Tuning = dict[str, Any]


def _model_name(raw: bytes) -> str | None:
  name = json.loads(raw).get("displayName")
  return f"{name} model" if name else None


# Settings that change how a car with angle steering steers, described only when they're not at their default
SETTINGS: dict[str, Callable[[dict[str, bytes]], str | None]] = {
  "UseCustomSR": lambda p: f"steer ratio {float(p.get('CustomSR', b'16')):g}" if p["UseCustomSR"] == b"1" else None,
  "LagdToggle": lambda p: f"fixed delay +{float(p.get('LagdToggleDelay', b'0.2')):g} s" if p["LagdToggle"] == b"0" else None,
  "ModelManager_ActiveBundle": lambda p: _model_name(p["ModelManager_ActiveBundle"]),
  "CameraOffset": lambda p: f"camera offset {offset:g} m" if (offset := float(p["CameraOffset"])) else None,
  "Blendful": lambda p: "Blendful" if p["Blendful"] == b"1" else None,
}


def _settings(params: dict[str, bytes]) -> list[str]:
  found = []
  for key, describe in SETTINGS.items():
    try:
      if params.get(key) and (text := describe(params)):
        found.append(text)
    except (ValueError, AttributeError):
      continue
  return found


def _build(init) -> dict[str, Any]:
  # Prebuilt branches get a new commit for every build, so the source commit is what identifies the code
  commit, date = (init.gitSrcCommit, init.gitSrcCommitDate) if init.gitSrcCommit else (init.gitCommit, init.gitCommitDate)
  epoch = re.search(r"\d{9,}", date)
  params = {entry.key: bytes(entry.value) for entry in init.params.entries}
  return {
    "commit": commit.strip(), "commitDate": int(epoch[0]) if epoch else None, "branch": init.gitBranch, "remote": init.gitRemote,
    "modified": init.dirty, "settings": _settings(params),
    "customSteerRatio": float(params.get("CustomSR") or 16) if params.get("UseCustomSR") == b"1" else None,
  }


def _clear_of(t: np.ndarray, marks: np.ndarray, before: float, after: float) -> np.ndarray:
  """Whether each time has no mark in the seconds before and after it."""
  return np.searchsorted(marks, t - before, side="left") == np.searchsorted(marks, t + after, side="right")


def _interp(t: np.ndarray, samples: list[tuple[float, float]]) -> np.ndarray:
  if not samples:
    return np.full(len(t), np.nan)
  return np.interp(t, *np.array(sorted(samples)).T, left=np.nan, right=np.nan)


def _new_cell() -> dict[str, float]:
  return dict.fromkeys(("seconds", "metres", "overrides", "angleError", "angleSamples", "accelError", "accelSamples"), 0)


def measure(events: Iterable[Any]) -> Tuning:
  """How closely the car followed openpilot's steering in one segment, split by speed and curves."""
  build = car = None
  learned: dict[str, float] = {}
  states: list[tuple] = []
  angles: list[tuple[float, float]] = []
  curvatures: list[tuple[float, float]] = []
  yaw_rates: list[tuple[float, float]] = []
  inactive: list[float] = []
  calib_from_device = np.eye(3)
  angle_control = False

  for event in events:
    which = event_type(event)
    t = event.logMonoTime / 1e9
    if which == "carState":
      state = event.carState
      states.append((t, state.vEgo, state.steeringAngleDeg, state.steeringPressed, state.leftBlinker or state.rightBlinker))
    elif which == "carControl":
      angles.append((t, event.carControl.actuators.steeringAngleDeg))
      if not event.carControl.latActive:
        inactive.append(t)
    elif which == "controlsState":
      curvatures.append((t, event.controlsState.desiredCurvature))
      angle_control = event.controlsState.lateralControlState.which() == "angleState"
    elif which == "extrinsicsCalibration":
      calib_from_device = rot_from_euler(list(event.extrinsicsCalibration.rpyCalib)).T
    elif which == "deviceMotion" and event.deviceMotion.angularVelocityDevice.valid:
      rate = event.deviceMotion.angularVelocityDevice
      yaw_rates.append((t, calib_from_device[2] @ (rate.x, rate.y, rate.z)))
    elif which == "vehicleParameters" and event.vehicleParameters.valid:
      params = event.vehicleParameters
      learned |= {"steerRatio": params.steerRatio, "stiffness": params.stiffnessFactor, "angleOffset": params.angleOffsetAverageDeg}
    elif which == "lateralDelay" and event.lateralDelay.status == "estimated":
      learned["delay"] = event.lateralDelay.lateralDelay
    elif which == "initData" and build is None:
      build = _build(event.initData)
    elif which == "carParams":
      car = event.carParams.carFingerprint

  result = {"build": build, "car": car, "learned": {name: round(value, 4) for name, value in learned.items()}, "cells": {}}
  if len(states) < 2 or not curvatures:
    return result

  t, speed, angle, pressed, blinker = np.array(sorted(states)).T
  pressed, blinker = pressed.astype(bool), blinker.astype(bool)
  # 100 ms between samples is up to a degree of steering in a turn, so line them up instead of using the latest one
  angle_error = np.abs(_interp(t, angles) - angle) if angle_control else np.full(len(t), np.nan)
  requested_accel = _interp(t, curvatures) * speed ** 2
  accel_error = np.abs(requested_accel - _interp(t, yaw_rates) * speed)

  inactive_times, pressed_times = np.array(sorted(inactive)), t[pressed]
  steering = _clear_of(t, inactive_times, SAMPLE_S, SAMPLE_S) & (speed >= MIN_SPEED)
  hands_off = steering & _clear_of(t, inactive_times, SETTLE_S, SAMPLE_S) & _clear_of(t, pressed_times, SETTLE_S, SAMPLE_S)

  # Only looks back, since overriding can also turn steering off
  steering_before = np.concatenate(([False], _clear_of(t, inactive_times, SAMPLE_S, 0)[:-1])) & (speed >= MIN_SPEED)
  not_pressed_before = np.concatenate(([False], np.diff(np.maximum.accumulate(np.where(pressed, t, -MAX_TIME_S))) > SETTLE_S))
  # Nudging the wheel with the blinker on starts a lane change
  overrides = pressed & steering_before & not_pressed_before & ~blinker

  elapsed = np.minimum(np.diff(t, append=t[-1]), MAX_GAP_S)
  band = np.digitize(speed, [low for _, low in SPEED_BANDS]) - 1
  curve = np.abs(requested_accel) >= CURVE_LAT_ACCEL
  for i, (band_name, _) in enumerate(SPEED_BANDS):
    for road, on_road in (("straight", ~curve), ("curve", curve)):
      here = (band == i) & on_road
      if not (here & steering).any():
        continue
      cell = _new_cell()
      cell["seconds"] = float(elapsed[here & steering].sum())
      cell["metres"] = float((elapsed * speed)[here & steering].sum())
      cell["overrides"] = int((here & overrides).sum())
      for name, error in (("angle", angle_error), ("accel", accel_error)):
        known = here & hands_off & np.isfinite(error)
        cell[f"{name}Error"], cell[f"{name}Samples"] = float(error[known].sum()), int(known.sum())
      result["cells"][f"{band_name}-{road}"] = {name: round(value, 3) for name, value in cell.items()}
  return result


def combine_tuning(segments: Iterable[Tuning | None]) -> Tuning:
  """Joins the segments of one drive."""
  build = car = None
  learned: dict[str, float] = {}
  cells: defaultdict[str, dict[str, float]] = defaultdict(_new_cell)
  for segment in segments:
    if segment is None:
      continue
    build = build or segment["build"]
    car = segment["car"] or car
    learned |= segment["learned"]
    for name, cell in segment["cells"].items():
      for key, value in cell.items():
        cells[name][key] += value
  return {"build": build, "car": car, "learned": learned, "cells": dict(cells)}


def compare(drives: Iterable[dict[str, Any]]) -> dict[str, Any]:
  """Groups drives by car, code and steering settings, newest first."""
  versions: dict[tuple, dict[str, Any]] = {}
  learned = []
  for drive in sorted(drives, key=lambda d: d["start"], reverse=True):
    build, car = drive["build"], drive["car"]
    if build is None or car is None:
      continue
    if drive["learned"]:
      learned.append({"id": drive["id"], "start": drive["start"], "car": car, "customSteerRatio": build["customSteerRatio"], **drive["learned"]})
    if drive["cells"]:
      key = (car, build["commit"], build["modified"], *build["settings"])
      version = versions.setdefault(key, {**build, "car": car, "drives": []})
      version["drives"].append({"id": drive["id"], "start": drive["start"], "stored": drive["stored"], "cells": drive["cells"]})
  return {"versions": list(versions.values()), "learned": learned[::-1]}
