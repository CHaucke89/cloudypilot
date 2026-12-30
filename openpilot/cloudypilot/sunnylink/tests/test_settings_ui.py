import json
import re
from pathlib import Path

from openpilot.common.basedir import BASEDIR
from openpilot.common.params import Params
from openpilot.common.test import OpenpilotTestCase
from openpilot.selfdrive.ui.cloudypilot.layouts.settings.display import ANIMATION_NAMES
from openpilot.selfdrive.ui.cloudypilot.layouts.sidebar import MAX_TILES
from openpilot.selfdrive.ui.cloudypilot.widgets.quick_toggles import MAX_QUICK_TOGGLES, QUICK_TOGGLES
from openpilot.sunnypilot.sunnylink.tools.generate_settings_schema import _walk_all_items, collect_all_keys, generate_schema
from openpilot.system.ui.cloudypilot.widgets.screen_saver import SCENES

SETTINGS_DIR = Path(BASEDIR) / "openpilot/selfdrive/ui/cloudypilot/layouts/settings"


def _items() -> dict[str, dict]:
  items: dict[str, dict] = {}
  _walk_all_items(generate_schema(), lambda item: items.update({item["key"]: item}))
  return items


class TestSettingsUICP(OpenpilotTestCase):
  def test_device_settings_are_in_sunnylink(self):
    params = {k.decode() for k in Params().all_keys()}
    source = "".join(p.read_text() for p in SETTINGS_DIR.rglob("*.py"))
    on_device = set(re.findall(r'"(\w+)"', source)) & params
    on_device |= {qt.show_param for qt in QUICK_TOGGLES}
    actions = {"DoSoftReboot"}
    missing = on_device - actions - collect_all_keys(generate_schema())
    assert not missing, f"Missing from sunnylink: {sorted(missing)}"

  def test_screen_saver_animations_match_device(self):
    items = _items()
    options = {o["value"]: o["label"] for o in items["ScreenSaverAnimation"]["options"]}
    assert options == {int(animation): name for animation, name in ANIMATION_NAMES.items()}

    first_scene = next(r["value"] for r in items["ScreenSaverClock"]["enablement"] if r["type"] == "param_compare")
    assert {v for v in options if v >= first_scene} == {int(scene) for scene in SCENES}

  def test_quick_toggle_titles_match_device(self):
    items = _items()
    for qt in QUICK_TOGGLES:
      assert items[qt.show_param]["title"] == f"Quick Toggle: {qt.label()}"
      assert items[qt.show_param]["description"] == f"Show a tile for {qt.name()} on the home screen."

  def test_caps_match_device(self):
    sections = {s["id"]: s for p in generate_schema()["panels"] for s in p.get("sections", [])}
    assert f"fits {MAX_TILES} tiles" in sections["sidebar"]["description"]
    assert f"fits {MAX_QUICK_TOGGLES} quick toggles" in sections["quick_toggles"]["description"]

  def test_schema_is_json_and_stable(self):
    first, second = generate_schema(), generate_schema()
    assert json.dumps(first["panels"]) == json.dumps(second["panels"])
