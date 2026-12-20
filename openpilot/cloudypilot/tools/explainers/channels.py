from bisect import bisect_right
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field

# Clips are published on a public site, so this is the only path from a log to a clip. GPS, poses, cameras,
# navigation, wall-clock time and identifiers like the dongle ID are never read, even indirectly.
ALLOWED_FIELDS: dict[str, tuple[str, ...]] = {
  "carState": ("vEgo", "leftBlinker", "rightBlinker", "steeringAngleDeg", "steeringPressed"),
  "carControl": ("enabled", "latActive"),
}
ALLOWED_PARAMS = ("BlinkerPauseLateralControl", "BlinkerMinLateralControlSpeed", "BlinkerLateralReengageDelay", "IsMetric")

# Mapping, and Sequence in readers: dict and list are invariant, so a list of dict[str, bool] wouldn't be accepted
Sample = tuple[float, Mapping[str, float | bool]]


@dataclass
class Channels:
  samples: dict[str, list[Sample]] = field(default_factory=lambda: {s: [] for s in ALLOWED_FIELDS})
  params: dict[str, str] = field(default_factory=dict)
  commit: str | None = None

  @property
  def t0(self) -> float:
    """Monotonic time of the first allowlisted sample; clip and candidate times are relative to it."""
    return min((s[0][0] for s in self.samples.values() if s), default=0.)

  @property
  def duration(self) -> float:
    return max((s[-1][0] for s in self.samples.values() if s), default=0.) - self.t0


def read_channels(messages: Iterable) -> Channels:
  ch = Channels()
  for msg in messages:
    which = msg.which()
    if which == "initData":
      entries = {e.key: e.value for e in msg.initData.params.entries}
      for key in ALLOWED_PARAMS:
        if key in entries and key not in ch.params:
          ch.params[key] = bytes(entries[key]).decode(errors="replace")
      ch.commit = ch.commit or (msg.initData.gitCommit[:7] or None)
    elif which in ALLOWED_FIELDS:
      struct = getattr(msg, which)
      values = {f: getattr(struct, f) for f in ALLOWED_FIELDS[which]}
      ch.samples[which].append((msg.logMonoTime * 1e-9, {k: (v if isinstance(v, bool) else float(v)) for k, v in values.items()}))

  # Multi-segment readers can interleave segments out of order
  for samples in ch.samples.values():
    samples.sort(key=lambda s: s[0])
  return ch


def time_grid(start: float, end: float, hz: float) -> list[float]:
  return [start + i / hz for i in range(int(round((end - start) * hz)) + 1)]


def hold(samples: Sequence[Sample], grid: list[float], name: str) -> list:
  """Sample-and-hold onto the grid. Averaging would blend booleans and smear edges the explainers point at."""
  if not samples:
    raise ValueError(f"no samples for {name}")
  times = [t for t, _ in samples]
  return [samples[max(bisect_right(times, g) - 1, 0)][1][name] for g in grid]
