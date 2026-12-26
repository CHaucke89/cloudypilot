import os
import re
from collections.abc import Iterable
from pathlib import Path

from openpilot.common.hardware.hw import Paths
from openpilot.system.loggerd.config import SEGMENT_LENGTH

SEGMENT_RE = re.compile(r"(?P<drive>[0-9A-Za-z-]+--[0-9A-Za-z-]+)--(?P<segment>\d+)")
LOG_SUFFIXES = (".zst", ".bz2", "")

Segments = dict[int, Path]


def log_roots() -> tuple[Path, ...]:
  return Path(Paths.log_root()), Path(Paths.log_root_external())


def find_log(segment: Path, kind: str) -> Path | None:
  return next((path for suffix in LOG_SUFFIXES if (path := segment / f"{kind}{suffix}").is_file()), None)


def find_drives(roots: Iterable[Path] | None = None) -> dict[str, Segments]:
  drives: dict[str, Segments] = {}
  for root in roots or log_roots():
    try:
      entries = list(os.scandir(root))
    except OSError:
      continue
    for entry in entries:
      if (match := SEGMENT_RE.fullmatch(entry.name)) and entry.is_dir():
        drives.setdefault(match["drive"], {}).setdefault(int(match["segment"]), Path(entry.path))
  return {drive: dict(sorted(segments.items())) for drive, segments in drives.items()}


def approximate_start(segments: Segments) -> float:
  """Epoch seconds, from when the last segment's log was written."""
  last, path = max(segments.items())
  log_path = find_log(path, "qlog") or find_log(path, "rlog") or path
  return log_path.stat().st_mtime - (last + 1) * SEGMENT_LENGTH
