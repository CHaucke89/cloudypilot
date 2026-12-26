from types import SimpleNamespace

HZ = 100.


def message(which: str, t: float, **fields) -> SimpleNamespace:
  return SimpleNamespace(which=lambda: which, logMonoTime=int(round(t * 1e9)), **{which: SimpleNamespace(**fields)})


def init_data(params: dict[str, bytes], commit: str = "0123456789abcdef") -> SimpleNamespace:
  entries = [SimpleNamespace(key=k, value=v) for k, v in params.items()]
  return SimpleNamespace(which=lambda: "initData", logMonoTime=0, initData=SimpleNamespace(params=SimpleNamespace(entries=entries), gitCommit=commit))


def drive(phases: list[dict], t0: float = 1000.) -> list[SimpleNamespace]:
  """carState and carControl at 100 Hz. Each phase holds its values for `s` seconds."""
  msgs, t = [], t0
  for phase in phases:
    for _ in range(int(round(phase["s"] * HZ))):
      msgs.append(message("carState", t, vEgo=phase.get("v", 20.), leftBlinker=phase.get("left", False), rightBlinker=phase.get("right", False),
                          steeringAngleDeg=phase.get("angle", 0.), steeringPressed=False))
      msgs.append(message("carControl", t, enabled=phase.get("enabled", True), latActive=phase.get("lat", True)))
      t += 1. / HZ
  return msgs


# Engaged, slows for a left turn with lateral paused by the blinker, then re-engages
SLOW_TURN = [
  {"s": 10., "v": 12.},
  {"s": 4., "v": 6., "left": True, "angle": 120., "lat": False},
  {"s": 1.5, "v": 7., "angle": 20., "lat": False},
  {"s": 8., "v": 12.},
]
# A highway lane change: fast, small angle, lateral never pauses
LANE_CHANGE = [
  {"s": 10., "v": 30.},
  {"s": 3., "v": 30., "right": True, "angle": 3.},
  {"s": 10., "v": 30.},
]
