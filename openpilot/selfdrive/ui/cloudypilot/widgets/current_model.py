import re

from openpilot.selfdrive.ui.cloudypilot.widgets.card import Card
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.system.ui.cloudypilot.lib import nord
from openpilot.system.ui.lib.multilang import tr


class ModelWidget(Card):
  def __init__(self):
    super().__init__(lambda: tr("Driving Model"), nord.theme.model_card)

  def set_open_models_callback(self, callback):
    self.set_click_callback(callback)

  def _headline(self) -> str:
    model_manager = ui_state.sm["modelManagerSP"] if "modelManagerSP" in ui_state.sm.services else None
    if model_manager and model_manager.activeBundle.ref:
      return re.sub(r"\s*\([^)]*\)\s*$", "", model_manager.activeBundle.displayName)
    return tr("Default Model")

  def _footer(self) -> str:
    return tr("Tap to change")
