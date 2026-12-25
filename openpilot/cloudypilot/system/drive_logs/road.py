"""The shape of the last drive's road, for the Road Replay screen saver."""
import sys
from collections.abc import Callable, Iterable
from typing import Any

import numpy as np

from openpilot.cloudypilot.system.drive_logs.cache import load_road, save_road
from openpilot.cloudypilot.system.drive_logs.drives import Segments, approximate_start, find_log
from openpilot.cloudypilot.system.drive_logs.parser import event_type, read_events

STEP_M = 5.0
MIN_LENGTH_M = 1000
MAX_SEGMENTS = 30
MAX_DRIVES = 5
# Curvature is mostly noise below this
MIN_SPEED = 1.0
# Longer gaps are missing logs, not road
MAX_GAP_S = 0.5

Sample = tuple[float, float, float]


def samples(events: Iterable[Any]) -> list[Sample]:
  """Time, speed and curvature, right positive, while moving."""
  curvature = None
  found = []
  for event in events:
    which = event_type(event)
    if which == "controlsState":
      curvature = event.controlsState.curvature
    elif which == "carState" and curvature is not None and event.carState.vEgo > MIN_SPEED:
      found.append((event.logMonoTime / 1e9, event.carState.vEgo, curvature))
  return found


def shape(found: list[Sample]) -> dict[str, Any]:
  """Speed and curvature every STEP_M along the road."""
  if len(found) < 2:
    return {"step": STEP_M, "speed": [], "curvature": []}
  t, speed, curvature = np.array(sorted(found)).T
  distance = np.concatenate(([0.0], np.cumsum(speed[1:] * np.minimum(np.diff(t), MAX_GAP_S))))
  grid = np.arange(0.0, distance[-1], STEP_M)
  return {
    "step": STEP_M,
    "speed": np.interp(grid, distance, speed).round(1).tolist(),
    "curvature": np.interp(grid, distance, curvature).round(5).tolist(),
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
      save_road({"newest": newest[0], "drive": drive, **road})
      return
