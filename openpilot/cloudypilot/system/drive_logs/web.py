import subprocess
import sys
import threading
from pathlib import Path
from typing import Any

from flask import Blueprint, Response, abort, jsonify, render_template, send_from_directory

from openpilot.cloudypilot.common.themes import read_theme
from openpilot.cloudypilot.system.drive_logs.cache import DriveCache, load_tuning
from openpilot.cloudypilot.system.drive_logs.drives import Segments, approximate_start, find_drives, find_log
from openpilot.cloudypilot.system.drive_logs.parser import combine
from openpilot.cloudypilot.system.drive_logs.tuning import compare
from openpilot.cloudypilot.system.drive_logs.worker import is_parked
from openpilot.common.basedir import BASEDIR
from openpilot.common.params import Params
from openpilot.system.loggerd.config import SEGMENT_LENGTH

WORKER = [sys.executable, "-m", "openpilot.cloudypilot.system.drive_logs.worker"]
STEERING_TIMEOUT_S = 120
# Read ahead when the list is opened, so recent drives show their counts
RECENT_DRIVES = 5
FONT_DIR = Path(BASEDIR) / "openpilot/selfdrive/assets/fonts"
FONT_MAX_AGE_S = 7 * 24 * 3600

drive_logs = Blueprint("drive_logs", __name__, url_prefix="/drives", static_folder="static", static_url_path="/static", template_folder="static")
steering_lock = threading.Lock()


class Summarizer:
  """Runs at most one summarize worker. An opened drive interrupts read-ahead, but waits for another opened drive."""

  def __init__(self):
    self.lock = threading.Lock()
    self.proc: subprocess.Popen | None = None
    self.drives: list[str] = []
    self.read_ahead = False

  def request(self, drives: list[str], read_ahead: bool = False) -> bool:
    """Returns False if the worker crashed on these drives."""
    with self.lock:
      if self.proc is not None and self.proc.poll() is None:
        if read_ahead or not self.read_ahead or self.drives[0] == drives[0]:
          return True
        self.proc.terminate()
        self.proc.wait()
      elif self.proc is not None and self.proc.returncode > 0 and self.drives == drives:
        self.proc = None
        return False
      self.drives, self.read_ahead = drives, read_ahead
      self.proc = subprocess.Popen([*WORKER, "summarize", *drives], cwd=BASEDIR)
      return True


summarizer = Summarizer()


def get_segments(drive: str) -> Segments:
  segments = find_drives().get(drive)
  if segments is None:
    abort(404)
  return segments


@drive_logs.route("/")
def index():
  return render_template("index.html", theme=read_theme())


@drive_logs.route("/fonts/<name>")
def font(name: str):
  return send_from_directory(FONT_DIR, name, max_age=FONT_MAX_AGE_S)


@drive_logs.route("/api/drives")
def list_drives():
  drives: list[dict[str, Any]] = []
  for drive, segments in find_drives().items():
    try:
      cache, start = DriveCache(drive, segments), approximate_start(segments)
    except OSError:
      continue  # deleted while listing
    # Not the same as the length, since a drive can be missing segments
    span = [min(segments) * SEGMENT_LENGTH, (max(segments) + 1) * SEGMENT_LENGTH]
    item = {"id": drive, "start": start, "minutes": len(segments), "span": span, "modes": None, "counts": None}
    if not cache.missing:
      combined = combine(cache.summaries())
      item["start"] = combined["epoch"] or start
      item["modes"] = combined["modes"]
      item["counts"] = {kind: len(combined[kind]) for kind in ("disengagements", "alerts", "errors")}
    drives.append(item)
  drives.sort(key=lambda d: d["start"], reverse=True)

  parked = is_parked()
  unread = [d["id"] for d in drives[:RECENT_DRIVES] if d["counts"] is None]
  reading = bool(unread) and parked and summarizer.request(unread, read_ahead=True)
  return jsonify({"drives": drives, "parked": parked, "reading": reading})


@drive_logs.route("/api/tuning")
def get_tuning():
  records = load_tuning()
  stored = find_drives()
  unread = []
  for drive in sorted(stored, reverse=True):
    try:
      if drive not in records or DriveCache(drive, stored[drive]).missing:
        unread.append(drive)
    except OSError:
      continue  # deleted while listing

  parked = is_parked()
  reading = bool(unread) and parked and summarizer.request(unread, read_ahead=True)
  return jsonify({
    **compare({**record, "id": drive, "stored": drive in stored} for drive, record in records.items()),
    "metric": Params().get_bool("IsMetric"),
    "parked": parked,
    "reading": reading,
    "unread": len(unread),
  })


@drive_logs.route("/api/drives/<drive>")
def get_drive(drive: str):
  segments = get_segments(drive)
  cache = DriveCache(drive, segments)
  parked = is_parked()
  failed = bool(cache.missing) and parked and not summarizer.request([drive])

  combined = combine(cache.summaries())
  return jsonify({
    **combined,
    "id": drive,
    "epoch": combined["epoch"] or approximate_start(segments),
    "metric": Params().get_bool("IsMetric"),
    "parked": parked,
    "failed": failed,
    "unread": cache.missing,
    "segments": [
      {"n": n, "failed": cache.entries.get(n, {}).get("summary", {}).get("failed", False), "rlog": find_log(path, "rlog") is not None}
      for n, path in segments.items()
    ],
  })


@drive_logs.route("/api/drives/<drive>/steering/<int:segment>")
def get_steering(drive: str, segment: int):
  path = get_segments(drive).get(segment)
  if path is None:
    abort(404)
  log_path = find_log(path, "rlog") or find_log(path, "qlog")
  if log_path is None:
    abort(404)

  with steering_lock:
    if not is_parked():
      return jsonify({"error": "Steering charts can be opened once the car is parked."}), 409
    try:
      result = subprocess.run([*WORKER, "steering", str(log_path)], cwd=BASEDIR, capture_output=True, timeout=STEERING_TIMEOUT_S, check=True)
    except subprocess.SubprocessError as e:
      print(f"drive_logs: can't read {log_path}: {e!r} {getattr(e, 'stderr', b'')!r}")
      return jsonify({"error": "This minute's log couldn't be read."}), 500

  response = Response(result.stdout, mimetype="application/json")
  response.headers["X-Log-Kind"] = log_path.name.split(".")[0]
  response.headers["Cache-Control"] = "private, max-age=3600"
  return response
