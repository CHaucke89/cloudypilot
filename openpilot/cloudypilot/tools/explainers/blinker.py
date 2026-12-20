from collections.abc import Sequence
from dataclasses import dataclass
from types import SimpleNamespace

from openpilot.common.constants import CV
from openpilot.cloudypilot.tools.explainers.channels import Channels, Sample, hold, time_grid
from openpilot.sunnypilot.selfdrive.controls.lib.blinker_pause_lateral import BlinkerPauseLateral

# Lamp-based blinker signals can drop out briefly between flashes
MERGE_GAP_S = 1.0
ENGAGED_LOOKBACK_S = 5.
REENGAGE_LOOKAHEAD_S = 10.
FULL_TURN_DEG = 180.
CLIP_LEAD_S = 8.
CLIP_TAIL_S = 12.
# The setting's range in the steering settings panel
DELAY_RANGE_S = range(11)


@dataclass(frozen=True)
class BlinkerSettings:
  enabled: bool = False
  min_speed: int = 20
  reengage_delay: int = 0
  is_metric: bool = False

  @classmethod
  def from_params(cls, params: dict[str, str]) -> "BlinkerSettings":
    def get_int(key: str, default: int) -> int:
      try:
        return int(params[key])
      except (KeyError, ValueError):
        return default
    d = cls()
    return cls(
      enabled=bool(get_int("BlinkerPauseLateralControl", int(d.enabled))),
      min_speed=get_int("BlinkerMinLateralControlSpeed", d.min_speed),
      reengage_delay=get_int("BlinkerLateralReengageDelay", d.reengage_delay),
      is_metric=bool(get_int("IsMetric", int(d.is_metric))),
    )

  @property
  def min_speed_ms(self) -> float:
    return self.min_speed * (CV.KPH_TO_MS if self.is_metric else CV.MPH_TO_MS)


def simulate_pause(left: list, right: list, v_ego: list, min_speed: int, reengage_delay: int, is_metric: bool, dt: float) -> list[bool]:
  """Runs the real BlinkerPauseLateral over recorded inputs. Open loop: the recorded drive doesn't react to the result."""
  bpl = BlinkerPauseLateral()
  bpl.enabled, bpl.min_speed, bpl.reengage_delay, bpl.is_metric = True, min_speed, reengage_delay, is_metric
  return [bpl.update(SimpleNamespace(leftBlinker=bool(lb), rightBlinker=bool(rb), vEgo=v), dt) for lb, rb, v in zip(left, right, v_ego, strict=True)]


@dataclass(frozen=True)
class Candidate:
  start: float
  end: float
  min_speed_ms: float
  max_angle_deg: float
  engaged_before: bool
  paused: bool
  reengaged_after: float | None

  @property
  def score(self) -> float:
    return 2. * (self.paused and self.engaged_before) + min(self.max_angle_deg, FULL_TURN_DEG) / FULL_TURN_DEG + 0.5 * (self.reengaged_after is not None)

  def clip_window(self) -> tuple[float, float]:
    return max(self.start - CLIP_LEAD_S, 0.), self.end + CLIP_TAIL_S


def _between(samples: Sequence[Sample], start: float, end: float) -> list[Sample]:
  return [s for s in samples if start <= s[0] <= end]


def blinker_episodes(car_state: Sequence[Sample]) -> list[tuple[float, float]]:
  episodes: list[list[float]] = []
  for t, v in car_state:
    if v["leftBlinker"] != v["rightBlinker"]:
      if episodes and t - episodes[-1][1] <= MERGE_GAP_S:
        episodes[-1][1] = t
      else:
        episodes.append([t, t])
  return [(s, e) for s, e in episodes]


def find_candidates(ch: Channels, settings: BlinkerSettings) -> list[Candidate]:
  cs, cc = ch.samples["carState"], ch.samples["carControl"]
  candidates = []
  for start, end in blinker_episodes(cs):
    during = _between(cs, start, end)
    lat_during = _between(cc, start, end)
    paused_on_record = any(not v["latActive"] for _, v in lat_during)
    reengaged_after = None
    if paused_on_record:
      after = next((t for t, v in _between(cc, end, end + REENGAGE_LOOKAHEAD_S) if v["latActive"]), None)
      reengaged_after = None if after is None else after - end
    candidates.append(Candidate(
      start=start - ch.t0,
      end=end - ch.t0,
      min_speed_ms=min(v["vEgo"] for _, v in during),
      max_angle_deg=max(abs(v["steeringAngleDeg"]) for _, v in during),
      engaged_before=any(v["enabled"] for _, v in _between(cc, start - ENGAGED_LOOKBACK_S, start)),
      paused=any(v["vEgo"] < settings.min_speed_ms for _, v in during),
      reengaged_after=reengaged_after,
    ))
  return sorted(candidates, key=lambda c: c.score, reverse=True)


def build_clip(ch: Channels, start: float, end: float, hz: float, settings: BlinkerSettings) -> tuple[dict, dict]:
  """Returns the public clip and its golden outputs. The golden file stays out of the page; it only feeds the site's tests."""
  if not 0. <= start < end <= ch.duration + 1e-6:
    raise ValueError(f"window {start:.2f}-{end:.2f} s is outside the log (0-{ch.duration:.2f} s)")
  grid = time_grid(ch.t0 + start, ch.t0 + end, hz)
  cs, cc = ch.samples["carState"], ch.samples["carControl"]

  def bits(samples: list[Sample], name: str) -> list[int]:
    return [int(v) for v in hold(samples, grid, name)]

  clip = {
    "version": 1,
    "explainer": "blinker-delay",
    "hz": hz,
    "commit": ch.commit,
    "recorded": {
      "enabled": settings.enabled,
      "minSpeed": settings.min_speed,
      "reengageDelay": settings.reengage_delay,
      "isMetric": settings.is_metric,
    },
    "t": [round(g - grid[0], 2) for g in grid],
    "vEgo": [round(v, 2) for v in hold(cs, grid, "vEgo")],
    "steeringAngleDeg": [round(v, 1) for v in hold(cs, grid, "steeringAngleDeg")],
    "leftBlinker": bits(cs, "leftBlinker"),
    "rightBlinker": bits(cs, "rightBlinker"),
    "steeringPressed": bits(cs, "steeringPressed"),
    "enabled": bits(cc, "enabled"),
    "latActive": bits(cc, "latActive"),
  }

  # Simulated on the rounded, resampled inputs, exactly what the browser port receives
  dt = 1. / hz
  golden = {
    "explainer": "blinker-delay",
    "dt": dt,
    "minSpeed": settings.min_speed,
    "isMetric": settings.is_metric,
    "cases": [
      {"reengageDelay": d, "paused": [int(p) for p in simulate_pause(clip["leftBlinker"], clip["rightBlinker"], clip["vEgo"],
                                                                    settings.min_speed, d, settings.is_metric, dt)]}
      for d in DELAY_RANGE_S
    ],
  }
  return clip, golden
