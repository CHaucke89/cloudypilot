"""Nord palette (nordtheme.com), plus the few in-between shades the UI needs."""
import raylib_nb as rl

# Polar Night: surfaces, darkest at the back
NORD0 = rl.Color(0x2E, 0x34, 0x40, 0xFF)
NORD1 = rl.Color(0x3B, 0x42, 0x52, 0xFF)
NORD2 = rl.Color(0x43, 0x4C, 0x5E, 0xFF)
NORD3 = rl.Color(0x4C, 0x56, 0x6A, 0xFF)

# Snow Storm: text and icons
NORD4 = rl.Color(0xD8, 0xDE, 0xE9, 0xFF)
NORD5 = rl.Color(0xE5, 0xE9, 0xF0, 0xFF)
NORD6 = rl.Color(0xEC, 0xEF, 0xF4, 0xFF)

# Frost: accents
NORD7 = rl.Color(0x8F, 0xBC, 0xBB, 0xFF)
NORD8 = rl.Color(0x88, 0xC0, 0xD0, 0xFF)
NORD9 = rl.Color(0x81, 0xA1, 0xC1, 0xFF)
NORD10 = rl.Color(0x5E, 0x81, 0xAC, 0xFF)

# Aurora: status
NORD11 = rl.Color(0xBF, 0x61, 0x6A, 0xFF)  # red
NORD12 = rl.Color(0xD0, 0x87, 0x70, 0xFF)  # orange
NORD13 = rl.Color(0xEB, 0xCB, 0x8B, 0xFF)  # yellow
NORD14 = rl.Color(0xA3, 0xBE, 0x8C, 0xFF)  # green
NORD15 = rl.Color(0xB4, 0x8E, 0xAD, 0xFF)  # purple
# NORD11 is too close to NORD12 where only the color tells two states apart
DEEP_RED = rl.Color(0xAE, 0x47, 0x51, 0xFF)

# NORD12 and NORD15 are too dim to read on NORD1, and Nord has no pink
ORANGE = rl.Color(0xE0, 0x95, 0x72, 0xFF)
VIOLET = rl.Color(0xB3, 0xA7, 0xEE, 0xFF)
PINK = rl.Color(0xE0, 0xA0, 0xBC, 0xFF)
DEEP_ORANGE = rl.Color(0x9F, 0x5A, 0x3A, 0xFF)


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
# Nord has no shade between NORD3 and NORD4, and NORD3 is unreadable as text on these surfaces
TEXT_MUTED = mix(NORD0, NORD4, 0.75)
TEXT_DISABLED = mix(NORD0, NORD4, 0.45)

# Light enough that text on it has to be TEXT_INK
ACCENT = ORANGE
ACCENT_PRESSED = mix(ORANGE, NORD0, 0.2)
ACCENT_DISABLED = mix(ORANGE, NORD1, 0.6)
