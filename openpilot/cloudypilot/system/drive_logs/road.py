"""The last drive's road and steering, for the Road Replay and Steering Trace screen savers."""
import sys
from collections.abc import Callable, Iterable
from typing import Any

import numpy as np

from openpilot.cloudypilot.system.drive_logs.cache import load_road, save_road
from openpilot.cloudypilot.system.drive_logs.drives import Segments, approximate_start, find_log
from openpilot.cloudypilot.system.drive_logs.parser import event_type, read_events

STEP_M = 5.0
STEP_S = 0.1
MIN_LENGTH_M = 1000
MAX_SEGMENTS = 30
MAX_DRIVES = 5
# Curvature is mostly noise below this
MIN_SPEED = 1.0
# Longer gaps are missing logs, not road
MAX_GAP_S = 0.5

# Time, speed, curvature, requested curvature and whether steering was on; curvature is right positive
Sample = tuple[float, float, float, float, bool]


def samples(events: Iterable[Any]) -> list[Sample]:
  """Everything logged while moving."""
  controls = None
  active = False
  found = []
  for event in events:
    which = event_type(event)
    if which == "controlsState":
      controls = event.controlsState
    elif which == "carControl":
      active = event.carControl.latActive
    elif which == "carState" and controls is not None and event.carState.vEgo > MIN_SPEED:
      found.append((event.logMonoTime / 1e9, event.carState.vEgo, controls.curvature, controls.desiredCurvature, active))
  return found


def shape(found: list[Sample]) -> dict[str, Any]:
  """Speed and curvature every STEP_M along the road."""
  if len(found) < 2:
    return {"step": STEP_M, "speed": [], "curvature": []}
  t, speed, curvature, _, _ = np.array(sorted(found)).T
  distance = np.concatenate(([0.0], np.cumsum(speed[1:] * np.minimum(np.diff(t), MAX_GAP_S))))
  grid = np.arange(0.0, distance[-1], STEP_M)
  return {
    "step": STEP_M,
    "speed": np.interp(grid, distance, speed).round(1).tolist(),
    "curvature": np.interp(grid, distance, curvature).round(5).tolist(),
  }


def steering(found: list[Sample]) -> dict[str, Any]:
  """Requested and actual lateral acceleration every STEP_S of moving, left positive."""
  if len(found) < 2:
    return {"step": STEP_S, "requested": [], "actual": []}
  t, speed, curvature, requested, active = np.array(sorted(found)).T
  moving = np.concatenate(([0.0], np.cumsum(np.minimum(np.diff(t), MAX_GAP_S))))
  grid = np.arange(0.0, moving[-1], STEP_S)
  on = np.interp(grid, moving, active) > 0.5
  requested = np.interp(grid, moving, -requested * speed ** 2).round(3).tolist()
  return {
    "step": STEP_S,
    "requested": [value if is_on else None for value, is_on in zip(requested, on, strict=True)],
    "actual": np.interp(grid, moving, -curvature * speed ** 2).round(3).tolist(),
  }


def update_road(drives: dict[str, Segments], is_parked: Callable[[], bool]) -> None:
  newest = sorted(drives, key=lambda drive: approximate_start(drives[drive]), reverse=True)[:MAX_DRIVES]
  saved = load_road()
  if not newest or (saved is not None and saved["newest"] == newest[0]):
    return

  for drive in newest:
    found: list[Sample] = []
    for path in list(drives[drive].values())[-MAX_SEGMENTS:]:
      if not is_parked():
        return
      try:
        if log_path := find_log(path, "qlog"):
          found += samples(read_events(log_path))
      except Exception as e:
        print(f"drive_logs: can't read {path}: {e!r}", file=sys.stderr)
    road = shape(found)
    if len(road["speed"]) * STEP_M >= MIN_LENGTH_M:
      save_road({"newest": newest[0], "drive": drive, **road, "steering": steering(found)})
      return
