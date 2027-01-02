#!/usr/bin/env python3
"""Closed-loop sim of an angle-steering car's CarController: step or ramp a target angle and print what it commands."""
import argparse
import sys
from collections import defaultdict

import numpy as np

from opendbc.car import structs
from opendbc.car.car_helpers import interfaces
from opendbc.car.common.conversions import Conversions as CV
from opendbc.car.common.filter_simple import FirstOrderFilter
from opendbc.car.interfaces import DT_CTRL
from openpilot.cloudypilot.selfdrive.modeld.car_lag import get_lat_lag

# CCNC (0x161/0x162) plus LFA_ALT (0xcb) on the camera bus is what makes an HKG CAN FD car steer through LFA_ALT
LFA_ALT_CAN = ["2:0xcb", "2:0x161", "2:0x162"]


def build(car_name: str, can: list[str]):
  fingerprint: dict[int, dict[int, int]] = defaultdict(dict)
  for entry in can:
    bus, addr = entry.split(":")
    fingerprint[int(bus)][int(addr, 0)] = 8
  CarInterface = interfaces[car_name]
  CP = CarInterface.get_params(car_name, fingerprint, [], alpha_long=False, is_release=False, docs=False)
  CP_SP = CarInterface.get_params_sp(CP, car_name, fingerprint, [], alpha_long=False, is_release_sp=False, docs=False)
  return CarInterface(CP, CP_SP)


def plot(path: str, title: str, rows: list[tuple]):
  import matplotlib
  matplotlib.use("Agg")
  import matplotlib.pyplot as plt

  data = np.array(rows)
  fig, ax = plt.subplots(figsize=(9, 4.5))
  for i, label in enumerate(["target", "filter", "command", "measured"], start=1):
    ax.plot(data[:, 0], data[:, i], label=label)
  ax.set_xlabel("s")
  ax.set_ylabel("deg")
  ax.grid(alpha=0.3)
  gain_ax = ax.twinx()
  gain_ax.plot(data[:, 0], data[:, 5], "k--", lw=1, label="tq_out")
  gain_ax.set_ylim(0, 1.05)
  gain_ax.set_ylabel("tq_out")
  lines = ax.get_lines() + gain_ax.get_lines()
  ax.legend(lines, [str(line.get_label()) for line in lines], loc="lower right")
  ax.set_title(title)
  fig.tight_layout()
  fig.savefig(path, dpi=100)


def main():
  p = argparse.ArgumentParser(description=__doc__)
  p.add_argument("--car", default="KIA_EV9", help="opendbc platform name (default KIA_EV9)")
  p.add_argument("--lfa-alt", action="store_true", help="fingerprint as an LFA_ALT car (CCNC + LFA_ALT messages)")
  p.add_argument("--can", action="append", default=[], metavar="BUS:ADDR", help="extra fingerprint message, e.g. 2:0x110")
  p.add_argument("--speed", type=float, default=10.0, help="m/s")
  p.add_argument("--target", type=float, default=10.0, help="target steering angle, deg")
  p.add_argument("--ramp", type=float, default=0.0, help="deg/s toward --target; 0 steps it in at t=0")
  p.add_argument("--start-angle", type=float, default=0.0)
  p.add_argument("--driver-torque", type=float, default=0.0, help="CarState.steeringTorque for the whole run")
  p.add_argument("--eps-tau", type=float, default=0.05, help="s; made-up lag from commanded to measured angle")
  p.add_argument("--seconds", type=float, default=1.0)
  p.add_argument("--every", type=int, default=10, help="print every N frames (100 Hz)")
  p.add_argument("--plot", metavar="PNG", help="also save a plot")
  args = p.parse_args()

  CI = build(args.car, args.can + (LFA_ALT_CAN if args.lfa_alt else []))
  CP = CI.CP
  if CP.steerControlType != structs.CarParams.SteerControlType.angle:
    sys.exit(f"{args.car} is a {CP.steerControlType} steering car; this sim only drives angle cars")
  limits = CI.CC.params.ANGLE_LIMITS
  print(" ".join([f"car={CP.carFingerprint}", f"lfa_alt={getattr(CI.CC, 'lfa_alt_steering', None)}",
                  f"angle_max={limits.STEER_ANGLE_MAX}", f"max_rate={limits.MAX_ANGLE_RATE}",
                  f"car_lat_lag={get_lat_lag(CP, args.speed):.3f}s", f"speed={args.speed:.1f}m/s ({args.speed * CV.MS_TO_MPH:.0f} mph)"]))

  measured = args.start_angle
  eps = FirstOrderFilter(args.start_angle, args.eps_tau, DT_CTRL)
  delta = args.target - args.start_angle
  CC_SP = structs.CarControlSP()
  rows = []
  print(f"{'t':>5} {'target':>7} {'filter':>7} {'command':>8} {'measured':>8} {'tq_out':>6} msgs")
  for frame in range(int(args.seconds / DT_CTRL)):
    t = frame * DT_CTRL
    target = args.target if args.ramp <= 0 else args.start_angle + np.sign(delta) * min(args.ramp * t, abs(delta))
    # an empty CAN update fills the stock messages the controller copies (LKAS11, CCNC 0x161...) with defaults
    CI.update([])
    CI.CS.out = structs.CarState(vEgo=args.speed, vEgoRaw=args.speed, steeringAngleDeg=measured,
                                 steeringTorque=args.driver_torque, steeringPressed=abs(args.driver_torque) > 0)
    CC = structs.CarControl(enabled=True, latActive=True)
    CC.actuators.steeringAngleDeg = float(target)
    actuators, can_sends = CI.apply(CC.as_reader(), CC_SP, int(t * 1e9))
    measured = eps.update(actuators.steeringAngleDeg)
    filt = getattr(getattr(CI.CC, "angle_filter", None), "x", float("nan"))
    rows.append((t, target, filt, actuators.steeringAngleDeg, measured, actuators.torqueOutputCan))
    if frame % args.every == 0:
      row = (t, target, filt, actuators.steeringAngleDeg, measured)
      print(" ".join(f"{v:{w}.2f}" for v, w in zip(row, (5, 7, 7, 8, 8), strict=True)), f"{actuators.torqueOutputCan:6.3f} {len(can_sends)}")

  if args.plot:
    plot(args.plot, f"{CP.carFingerprint} at {args.speed:.1f} m/s, driver torque {args.driver_torque:.0f}", rows)
    print(f"saved {args.plot}")


if __name__ == "__main__":
  main()
