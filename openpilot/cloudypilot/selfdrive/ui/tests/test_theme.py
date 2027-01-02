from dataclasses import fields
from pathlib import Path
from unittest.mock import patch

from openpilot.cloudypilot.common import themes
from openpilot.common.basedir import BASEDIR
from openpilot.common.params import Params
from openpilot.common.test import OpenpilotTestCase
from openpilot.selfdrive.ui.cloudypilot.theme import missing_constants
from openpilot.system.ui.cloudypilot.lib import nord

CLOUDYPILOT_DIR = Path(BASEDIR) / "openpilot/cloudypilot"
STYLESHEETS = ("system/remote_ui/remote_ui.css", "system/drive_logs/static/drives.css")


def contrast(a: int, b: int) -> float:
  def luminance(color: int) -> float:
    channels = [(color >> shift & 0xFF) / 255 for shift in (16, 8, 0)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

  light, dark = sorted((luminance(a), luminance(b)), reverse=True)
  return (light + 0.05) / (dark + 0.05)


class TestTheme(OpenpilotTestCase):
  def tearDown(self):
    nord.set_theme(themes.DEFAULT_THEME)
    super().tearDown()

  def test_themed_constants_exist(self):
    assert missing_constants() == []

  def test_default_and_fallback(self):
    assert Params().get("ColorTheme", return_default=True) == themes.DEFAULT_THEME
    assert themes.theme_name(None) == themes.theme_name("removed") == themes.DEFAULT_THEME
    with patch("openpilot.common.params.Params", side_effect=RuntimeError):
      assert themes.read_theme() == themes.DEFAULT_THEME

  def test_every_theme_has_a_logo_and_web_colors(self):
    for name in themes.THEMES:
      assert (CLOUDYPILOT_DIR / f"selfdrive/assets/images/spinner_cloudypilot_{name}.png").is_file()
      for stylesheet in STYLESHEETS:
        assert f'[data-theme="{name}"]' in (CLOUDYPILOT_DIR / stylesheet).read_text()

  def test_switch_updates_colors_in_place(self):
    names = [field.name for field in fields(themes.Roles)]
    held = {name: getattr(nord.theme, name) for name in names}
    assert len({id(color) for color in held.values()}) == len(names)
    for theme_name, theme in themes.THEMES.items():
      nord.set_theme(theme_name)
      for name in names:
        color = held[name]
        assert color.r << 16 | color.g << 8 | color.b == getattr(theme.colors, name), f"{theme_name} {name}"

  def test_text_contrast(self):
    # Frost keeps its original colors, and its accent is only behind large text
    for name in themes.THEMES.keys() - {"frost"}:
      colors = themes.THEMES[name].colors
      pairs = [(colors.on_accent, colors.accent), (themes.NORD6, colors.danger), (themes.NORD6, colors.map_download), (colors.date, themes.NORD0)]
      pairs += [(color, themes.NORD1) for color in (colors.model_card, colors.software_card)]
      pairs += [(color, themes.NORD0) for color in (colors.system_heading, colors.driving_heading, colors.appearance_heading, colors.more_heading)]
      for text, background in pairs:
        assert contrast(text, background) >= 4.5, f"{name}: {text:06x} on {background:06x}"
