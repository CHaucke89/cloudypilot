import json
import os
from collections.abc import Iterable
from functools import lru_cache
from pathlib import Path
from typing import Any

from openpilot.cloudypilot.system.drive_logs.drives import Segments, find_log
from openpilot.common.hardware import PC
from openpilot.common.hardware.hw import Paths

CACHE_DIR = Path(Paths.comma_home()) / "drive_logs" if PC else Path("/data/cloudypilot/drive_logs")
# Bump when a segment summary changes
CACHE_VERSION = 2
# Bump only when compare() can't use older records anymore, since they outlive the logs they came from
TUNING_VERSION = 1
ROAD_VERSION = 1


def log_key(log_path: Path | None) -> str:
  if log_path is None:
    return "missing"
  stat = log_path.stat()
  return f"{log_path.name}:{stat.st_size}:{stat.st_mtime_ns}"


class DriveCache:
  """Segment summaries of one drive, dropped when their log file changes."""

  def __init__(self, drive: str, segments: Segments, directory: Path | None = None):
    self.path = (directory or CACHE_DIR) / f"{drive}.json"
    self.logs = {n: find_log(path, "qlog") or find_log(path, "rlog") for n, path in segments.items()}
    self.keys = {n: log_key(path) for n, path in self.logs.items()}
    self.entries = {n: entry for n, entry in _load(self.path).items() if self.keys.get(n) == entry["key"]}

  @property
  def missing(self) -> list[int]:
    return [n for n in self.logs if n not in self.entries]

  def summaries(self) -> list[dict[str, Any]]:
    return [self.entries[n]["summary"] for n in sorted(self.entries)]

  def add(self, segment: int, summary: dict[str, Any]) -> None:
    self.entries[segment] = {"key": self.keys[segment], "summary": summary}

  def save(self) -> None:
    _write_json(self.path, {"version": CACHE_VERSION, "segments": self.entries})


def _write_json(path: Path, data: dict[str, Any]) -> None:
  path.parent.mkdir(parents=True, exist_ok=True)
  tmp = path.with_suffix(f".{os.getpid()}.tmp")
  tmp.write_text(json.dumps(data))
  tmp.replace(path)


def _load(path: Path) -> dict[int, dict[str, Any]]:
  try:
    return _load_version(path, path.stat().st_mtime_ns)
  except (OSError, ValueError, KeyError):
    return {}


@lru_cache(maxsize=64)
def _load_version(path: Path, mtime_ns: int) -> dict[int, dict[str, Any]]:
  data = json.loads(path.read_text())
  if data["version"] != CACHE_VERSION:
    return {}
  return {int(n): entry for n, entry in data["segments"].items()}


def prune(drives: Iterable[str], directory: Path | None = None) -> None:
  keep = set(drives)
  for path in (directory or CACHE_DIR).glob("*.json"):
    if path.stem not in keep:
      path.unlink(missing_ok=True)


def _tuning_dir(directory: Path | None) -> Path:
  return (directory or CACHE_DIR) / "tuning"


def save_tuning(drive: str, record: dict[str, Any], directory: Path | None = None) -> None:
  """Kept after the drive itself is deleted, so tuning can be compared over months."""
  _write_json(_tuning_dir(directory) / f"{drive}.json", {"version": TUNING_VERSION, **record})


def read_tuning(drive: str, directory: Path | None = None) -> dict[str, Any] | None:
  try:
    record = json.loads((_tuning_dir(directory) / f"{drive}.json").read_text())
    return record if record["version"] == TUNING_VERSION else None
  except (OSError, ValueError, KeyError):
    return None


def load_tuning(directory: Path | None = None) -> dict[str, dict[str, Any]]:
  drives = [path.stem for path in _tuning_dir(directory).glob("*.json")]
  return {drive: record for drive in drives if (record := read_tuning(drive, directory))}


def _road_path(directory: Path | None) -> Path:
  # In its own folder, since prune() deletes anything here that isn't named after a drive
  return (directory or CACHE_DIR) / "road" / "last.json"


def save_road(road: dict[str, Any], directory: Path | None = None) -> None:
  _write_json(_road_path(directory), {"version": ROAD_VERSION, **road})


def load_road(directory: Path | None = None) -> dict[str, Any] | None:
  try:
    road = json.loads(_road_path(directory).read_text())
    return road if road["version"] == ROAD_VERSION else None
  except (OSError, ValueError, KeyError):
    return None
