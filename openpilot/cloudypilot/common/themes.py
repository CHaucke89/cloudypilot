"""Color themes. A new one needs an entry in THEMES, a block in each web stylesheet, and a spinner_cloudypilot_<name>.png."""
from dataclasses import dataclass

# Nord (nordtheme.com)
NORD0 = 0x2E3440
NORD1 = 0x3B4252
NORD2 = 0x434C5E
NORD3 = 0x4C566A
NORD4 = 0xD8DEE9
NORD5 = 0xE5E9F0
NORD6 = 0xECEFF4
NORD7 = 0x8FBCBB
NORD8 = 0x88C0D0
NORD9 = 0x81A1C1
NORD10 = 0x5E81AC
NORD11 = 0xBF616A
NORD12 = 0xD08770
NORD13 = 0xEBCB8B
NORD14 = 0xA3BE8C
NORD15 = 0xB48EAD

# Nord has no shade between NORD3 and NORD4, and NORD3 is unreadable as text on NORD0 and NORD1
MUTED = 0xAEB4BF
# NORD11 is too close to NORD12 where only the color tells two states apart
DEEP_RED = 0xAE4751

# NORD12 and NORD15 are too dim to read on NORD1, and Nord has no pink
ORANGE = 0xE09572
VIOLET = 0xB3A7EE
PINK = 0xE0A0BC
DEEP_ORANGE = 0x9F5A3A
DEEP_VIOLET = 0x6A5CB0
# NORD7 is too close to NORD8, and NORD14 is the all is well status
SEA_GREEN = 0x8CCBAE
DEEP_GREEN = 0x3A745D


@dataclass(frozen=True)
class Roles[Color]:
  accent: Color
  on_accent: Color
  danger: Color
  progress: Color
  map_download: Color

  wordmark: Color
  spinner_fill: Color
  sidebar_cloud: Color
  settings_icon: Color
  power_icon: Color

  date: Color
  model_card: Color
  software_card: Color

  system_section: Color
  driving_section: Color
  appearance_section: Color
  more_section: Color
  system_heading: Color
  driving_heading: Color
  appearance_heading: Color
  more_heading: Color

  controller_trigger: Color
  controller_stick: Color

  saver_name_1: Color
  saver_name_2: Color
  saver_name_3: Color
  saver_date: Color
  rain_dark: Color
  rain_light: Color
  rain_glow: Color
  road_near: Color
  road_far: Color
  steering_requested: Color
  steering_actual: Color


@dataclass(frozen=True)
class Theme:
  label: str
  medium_card_titles: bool
  colors: Roles[int]


THEMES = {
  "frost": Theme("Frost", medium_card_titles=False, colors=Roles(
    accent=NORD10,
    on_accent=NORD6,
    danger=NORD11,
    progress=NORD8,
    map_download=NORD10,
    wordmark=NORD8,
    spinner_fill=NORD4,
    sidebar_cloud=NORD4,
    settings_icon=NORD4,
    power_icon=NORD4,
    date=MUTED,
    model_card=MUTED,
    software_card=MUTED,
    system_section=NORD8,
    driving_section=NORD14,
    appearance_section=NORD15,
    more_section=NORD13,
    system_heading=MUTED,
    driving_heading=MUTED,
    appearance_heading=MUTED,
    more_heading=MUTED,
    controller_trigger=NORD8,
    controller_stick=NORD8,
    saver_name_1=NORD7,
    saver_name_2=NORD8,
    saver_name_3=NORD9,
    saver_date=NORD9,
    rain_dark=NORD10,
    rain_light=NORD8,
    rain_glow=NORD9,
    road_near=NORD8,
    road_far=NORD10,
    steering_requested=NORD13,
    steering_actual=NORD8,
  )),
  "aurora": Theme("Aurora", medium_card_titles=True, colors=Roles(
    accent=ORANGE,
    on_accent=NORD0,
    danger=DEEP_RED,
    progress=VIOLET,
    map_download=DEEP_ORANGE,
    wordmark=ORANGE,
    spinner_fill=ORANGE,
    sidebar_cloud=ORANGE,
    settings_icon=PINK,
    power_icon=PINK,
    date=ORANGE,
    model_card=PINK,
    software_card=VIOLET,
    system_section=ORANGE,
    driving_section=PINK,
    appearance_section=VIOLET,
    more_section=NORD13,
    system_heading=ORANGE,
    driving_heading=PINK,
    appearance_heading=VIOLET,
    more_heading=NORD13,
    controller_trigger=ORANGE,
    controller_stick=VIOLET,
    saver_name_1=ORANGE,
    saver_name_2=VIOLET,
    saver_name_3=PINK,
    saver_date=ORANGE,
    rain_dark=VIOLET,
    rain_light=PINK,
    rain_glow=VIOLET,
    road_near=ORANGE,
    road_far=PINK,
    steering_requested=VIOLET,
    steering_actual=ORANGE,
  )),
  "twilight": Theme("Twilight", medium_card_titles=True, colors=Roles(
    accent=VIOLET,
    on_accent=NORD0,
    danger=DEEP_RED,
    progress=NORD8,
    map_download=DEEP_VIOLET,
    wordmark=VIOLET,
    spinner_fill=VIOLET,
    sidebar_cloud=VIOLET,
    settings_icon=NORD8,
    power_icon=NORD8,
    date=VIOLET,
    model_card=NORD8,
    software_card=PINK,
    system_section=VIOLET,
    driving_section=NORD8,
    appearance_section=PINK,
    more_section=NORD13,
    system_heading=VIOLET,
    driving_heading=NORD8,
    appearance_heading=PINK,
    more_heading=NORD13,
    controller_trigger=VIOLET,
    controller_stick=NORD8,
    saver_name_1=VIOLET,
    saver_name_2=NORD8,
    saver_name_3=PINK,
    saver_date=VIOLET,
    rain_dark=DEEP_VIOLET,
    rain_light=VIOLET,
    rain_glow=VIOLET,
    road_near=VIOLET,
    road_far=NORD8,
    steering_requested=NORD13,
    steering_actual=VIOLET,
  )),
  "fjord": Theme("Fjord", medium_card_titles=True, colors=Roles(
    accent=SEA_GREEN,
    on_accent=NORD0,
    danger=DEEP_RED,
    progress=NORD8,
    map_download=DEEP_GREEN,
    wordmark=SEA_GREEN,
    spinner_fill=SEA_GREEN,
    sidebar_cloud=SEA_GREEN,
    settings_icon=NORD8,
    power_icon=NORD8,
    date=SEA_GREEN,
    model_card=NORD13,
    software_card=NORD8,
    system_section=SEA_GREEN,
    driving_section=NORD13,
    appearance_section=NORD8,
    more_section=ORANGE,
    system_heading=SEA_GREEN,
    driving_heading=NORD13,
    appearance_heading=NORD8,
    more_heading=ORANGE,
    controller_trigger=SEA_GREEN,
    controller_stick=NORD13,
    saver_name_1=SEA_GREEN,
    saver_name_2=NORD13,
    saver_name_3=NORD8,
    saver_date=SEA_GREEN,
    rain_dark=DEEP_GREEN,
    rain_light=SEA_GREEN,
    rain_glow=SEA_GREEN,
    road_near=SEA_GREEN,
    road_far=NORD8,
    steering_requested=NORD13,
    steering_actual=NORD8,
  )),
}
DEFAULT_THEME = "aurora"


def theme_name(name: str | None) -> str:
  return name if name in THEMES else DEFAULT_THEME


def read_theme() -> str:
  """For processes that can run before params are built or readable."""
  try:
    from openpilot.common.params import Params
    return theme_name(Params().get("ColorTheme"))
  except Exception:
    return DEFAULT_THEME
