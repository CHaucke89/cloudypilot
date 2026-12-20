#!/usr/bin/env python3
"""Finds explainer-worthy moments in drive logs and extracts them as public clips for hauckelabs.dev."""
import argparse
import json
import re
import sys
from pathlib import Path

from openpilot.cloudypilot.tools.explainers.blinker import BlinkerSettings, build_clip, find_candidates
from openpilot.cloudypilot.tools.explainers.channels import Channels, read_channels

# The first minute of a drive starts near wherever the car was parked
DRIVE_START_GUARD_S = 60.
# A local segment directory (.../<route>--0/rlog.zst) or a route identifier (dongle|route/0, /0:3)
FIRST_SEGMENT_PATH = re.compile(r"--0(/[^/]+)?$")
FIRST_SEGMENT_ROUTE = re.compile(r"\|[^/]+/0(:|/|$)")


def starts_drive(logs: list[str]) -> bool:
  first = logs[0].replace("\\", "/").rstrip("/")
  return bool(FIRST_SEGMENT_PATH.search(first) or FIRST_SEGMENT_ROUTE.search(first))


def load(logs: list[str]) -> Channels:
  from openpilot.tools.lib.logreader import LogReader, ReadMode
  return read_channels(LogReader(logs if len(logs) > 1 else logs[0], default_mode=ReadMode.RLOG))


def cmd_find(args: argparse.Namespace) -> int:
  ch = load(args.logs)
  settings = BlinkerSettings.from_params(ch.params)
  candidates = find_candidates(ch, settings)[:args.top]

  print(f"{ch.duration:.0f} s of log, commit {ch.commit or 'unknown'}")
  unit, factor = ("km/h", 3.6) if settings.is_metric else ("mph", 2.236936)
  state = "on" if settings.enabled else "OFF (recorded latActive will not show the feature)"
  print(f"blinker pause on record: {state}, min speed {settings.min_speed} {unit}, delay {settings.reengage_delay} s\n")
  if not candidates:
    print("no blinker events found")
    return 0

  print(f"{'score':>5}  {'blinker on':>10}  {'off':>7}  {'min spd':>8}  {'max angle':>9}  engaged  paused  re-engaged")
  for c in candidates:
    reengaged = "-" if c.reengaged_after is None else f"+{c.reengaged_after:.1f} s"
    engaged, paused = ("yes" if c.engaged_before else "no"), ("yes" if c.paused else "no")
    timing = f"{c.score:5.2f}  {c.start:9.1f}s  {c.end:6.1f}s"
    print(f"{timing}  {c.min_speed_ms * factor:5.0f} {unit:<4}{c.max_angle_deg:8.0f}°  {engaged:>7}  {paused:>6}  {reengaged:>10}")

  best_start, best_end = candidates[0].clip_window()
  print("\nextract the top one with:")
  print(f"  extract.py clip {' '.join(args.logs)} --start {best_start:.1f} --end {best_end:.1f} --out blinker-delay.json")
  return 0


def cmd_clip(args: argparse.Namespace) -> int:
  if starts_drive(args.logs) and args.start < DRIVE_START_GUARD_S and not args.allow_drive_start:
    reason = f"the window starts in the first {DRIVE_START_GUARD_S:.0f} s of a drive, near where the car was parked"
    print(f"refusing: {reason}. Pick a later moment or pass --allow-drive-start.", file=sys.stderr)
    return 1

  ch = load(args.logs)
  clip, golden = build_clip(ch, args.start, args.end, args.hz, BlinkerSettings.from_params(ch.params))

  out = Path(args.out)
  out.write_text(json.dumps(clip, separators=(",", ":")) + "\n")
  golden_out = out.with_suffix(".golden.json")
  golden_out.write_text(json.dumps(golden, separators=(",", ":")) + "\n")
  print(f"wrote {out} ({out.stat().st_size / 1024:.1f} KiB, {len(clip['t'])} samples) and {golden_out}")
  print("reminder: avoid the last minute of a drive too; the end of a drive is usually somewhere you go often")
  return 0


def main(argv: list[str] | None = None) -> int:
  parser = argparse.ArgumentParser(description=__doc__)
  sub = parser.add_subparsers(dest="command", required=True)

  find = sub.add_parser("find", help="rank moments worth an explainer")
  find.add_argument("logs", nargs="+", help="rlog/qlog paths or a LogReader route identifier")
  find.add_argument("--top", type=int, default=10)
  find.set_defaults(func=cmd_find)

  clip = sub.add_parser("clip", help="write a public clip and its golden test outputs")
  clip.add_argument("logs", nargs="+", help="rlog/qlog paths or a LogReader route identifier")
  clip.add_argument("--start", type=float, required=True, help="seconds from the start of the logs")
  clip.add_argument("--end", type=float, required=True)
  clip.add_argument("--hz", type=float, default=20.)
  clip.add_argument("--out", required=True)
  clip.add_argument("--allow-drive-start", action="store_true")
  clip.set_defaults(func=cmd_clip)

  args = parser.parse_args(argv)
  return args.func(args)


if __name__ == "__main__":
  sys.exit(main())
