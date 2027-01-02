#!/usr/bin/env python3
"""Parses logs in a separate low priority process, so the Remote UI stream keeps its CPU time."""
import argparse
import json
import os
import sys
import time
from pathlib import Path

from openpilot.cloudypilot.system.drive_logs.cache import DriveCache, prune, read_tuning, save_tuning
from openpilot.cloudypilot.system.drive_logs.drives import Segments, approximate_start, find_drives
from openpilot.cloudypilot.system.drive_logs.parser import combine, read_events, steering, summarize
from openpilot.cloudypilot.system.drive_logs.road import update_road
from openpilot.cloudypilot.system.drive_logs.tuning import combine_tuning, measure
from openpilot.common.hardware import PC
from openpilot.common.params import Params
from openpilot.common.realtime import drop_realtime

SAVE_INTERVAL_S = 1.0


def is_parked() -> bool:
  return PC or Params().get_bool("IsOffroad")


def summarize_drive(cache: DriveCache) -> None:
  last_save = time.monotonic()
  try:
    for segment in cache.missing:
      if not is_parked():
        return
      log_path = cache.logs[segment]
      try:
        events = list(read_events(log_path)) if log_path else []
        summary = {**summarize(events), "tuning": measure(events), "failed": log_path is None}
      except Exception as e:
        print(f"drive_logs: can't read {log_path}: {e!r}", file=sys.stderr)
        summary = {**summarize([]), "tuning": None, "failed": True}
      cache.add(segment, summary)
      if time.monotonic() - last_save > SAVE_INTERVAL_S:
        cache.save()
        last_save = time.monotonic()
  finally:
    cache.save()


def summarize_tuning(drive: str, segments: Segments, cache: DriveCache) -> None:
  # Drives are deleted a segment at a time, and the record should keep covering the whole drive
  if (record := read_tuning(drive)) and record.get("segments", 0) > len(segments):
    return
  summaries = cache.summaries()
  start = combine(summaries)["epoch"] or approximate_start(segments)
  save_tuning(drive, {"start": start, "segments": len(segments), **combine_tuning(s["tuning"] for s in summaries)})


def main() -> None:
  arg_parser = argparse.ArgumentParser()
  commands = arg_parser.add_subparsers(dest="command", required=True)
  commands.add_parser("summarize").add_argument("drives", nargs="+")
  commands.add_parser("steering").add_argument("log", type=Path)
  commands.add_parser("road")
  args = arg_parser.parse_args()

  # Realtime priority is inherited from the UI, and nice doesn't apply to it
  drop_realtime()
  os.nice(19)
  if args.command == "steering":
    data = json.dumps(steering(read_events(args.log)))
    dump = Path("/data/steering_dumps") / f"{args.log.parent.name}.json"
    dump.parent.mkdir(parents=True, exist_ok=True)
    dump.write_text(data)
    sys.stdout.write(data)
    return

  drives = find_drives()
  if args.command == "road":
    update_road(drives, is_parked)
    return

  prune(drives)
  for drive in args.drives:
    if drive in drives:
      cache = DriveCache(drive, drives[drive])
      summarize_drive(cache)
      if not cache.missing:
        summarize_tuning(drive, drives[drive], cache)


if __name__ == "__main__":
  main()
