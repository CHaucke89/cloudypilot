#!/usr/bin/env python3
"""Parses logs in a separate low priority process, so the Remote UI stream keeps its CPU time."""
import argparse
import json
import os
import sys
import time
from pathlib import Path

from openpilot.cloudypilot.system.drive_logs.cache import DriveCache, prune
from openpilot.cloudypilot.system.drive_logs.drives import find_drives
from openpilot.cloudypilot.system.drive_logs.parser import read_events, steering, summarize
from openpilot.common.hardware import PC
from openpilot.common.params import Params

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
        summary = summarize(read_events(log_path) if log_path else [])
        summary["failed"] = log_path is None
      except Exception as e:
        print(f"drive_logs: can't read {log_path}: {e!r}", file=sys.stderr)
        summary = {**summarize([]), "failed": True}
      cache.add(segment, summary)
      if time.monotonic() - last_save > SAVE_INTERVAL_S:
        cache.save()
        last_save = time.monotonic()
  finally:
    cache.save()


def main() -> None:
  arg_parser = argparse.ArgumentParser()
  commands = arg_parser.add_subparsers(dest="command", required=True)
  commands.add_parser("summarize").add_argument("drives", nargs="+")
  commands.add_parser("steering").add_argument("log", type=Path)
  args = arg_parser.parse_args()

  os.nice(19)
  if args.command == "steering":
    json.dump(steering(read_events(args.log)), sys.stdout)
    return

  drives = find_drives()
  prune(drives)
  for drive in args.drives:
    if drive in drives:
      summarize_drive(DriveCache(drive, drives[drive]))


if __name__ == "__main__":
  main()
