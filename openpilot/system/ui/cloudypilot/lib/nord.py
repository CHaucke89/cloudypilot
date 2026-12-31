"""The palette and theme roles as raylib colors. A theme switch rewrites the role colors in place, so copied references follow it."""
from dataclasses import fields

import raylib_nb as rl
from openpilot.cloudypilot.common import themes


def _color(value: int) -> rl.Color:
  return rl.Color(value >> 16, value >> 8 & 0xFF, value & 0xFF, 0xFF)


# Polar Night: surfaces, darkest at the back
NORD0 = _color(themes.NORD0)
NORD1 = _color(themes.NORD1)
NORD2 = _color(themes.NORD2)
NORD3 = _color(themes.NORD3)

# Snow Storm: text and icons
NORD4 = _color(themes.NORD4)
NORD5 = _color(themes.NORD5)
NORD6 = _color(themes.NORD6)

# Frost: accents
NORD7 = _color(themes.NORD7)
NORD8 = _color(themes.NORD8)
NORD9 = _color(themes.NORD9)
NORD10 = _color(themes.NORD10)

# Aurora: status
NORD11 = _color(themes.NORD11)  # red
NORD12 = _color(themes.NORD12)  # orange
NORD13 = _color(themes.NORD13)  # yellow
NORD14 = _color(themes.NORD14)  # green
NORD15 = _color(themes.NORD15)  # purple
DEEP_RED = _color(themes.DEEP_RED)


def mix(a: rl.Color, b: rl.Color, t: float) -> rl.Color:
  """Opaque blend from a (t=0) to b (t=1)."""
  return rl.Color(round(a.r + (b.r - a.r) * t), round(a.g + (b.g - a.g) * t), round(a.b + (b.b - a.b) * t), 255)


def alpha(color: rl.Color, a: int) -> rl.Color:
  return rl.Color(color.r, color.g, color.b, a)


BACKGROUND = NORD0
SURFACE = NORD1
CONTROL = NORD3
CONTROL_PRESSED = mix(NORD3, NORD4, 0.15)
CONTROL_DISABLED = NORD2
DIVIDER = NORD3

TEXT = NORD6
TEXT_INK = NORD0
TEXT_MUTED = _color(themes.MUTED)
TEXT_DISABLED = mix(NORD0, NORD4, 0.45)

# Every role is its own object, also where a theme gives two of them the same color
theme = themes.Roles(**{field.name: rl.Color(0, 0, 0, 0xFF) for field in fields(themes.Roles)})
ACCENT_PRESSED = rl.Color(0, 0, 0, 0xFF)
ACCENT_DISABLED = rl.Color(0, 0, 0, 0xFF)
DANGER_PRESSED = rl.Color(0, 0, 0, 0xFF)

_current: themes.Theme | None = None


def current_theme() -> themes.Theme:
  assert _current is not None
  return _current


def _write(color: rl.Color, new: rl.Color) -> None:
  color.r, color.g, color.b = new.r, new.g, new.b


def set_theme(name: str | None) -> None:
  global _current
  new = themes.THEMES[themes.theme_name(name)]
  if new is _current:
    return
  _current = new
  for field in fields(themes.Roles):
    _write(getattr(theme, field.name), _color(getattr(new.colors, field.name)))
  _write(ACCENT_PRESSED, mix(theme.accent, NORD0, 0.2))
  _write(ACCENT_DISABLED, mix(theme.accent, NORD1, 0.6))
  _write(DANGER_PRESSED, mix(theme.danger, NORD0, 0.2))


set_theme(themes.DEFAULT_THEME)
