from openpilot.selfdrive.ui.cloudypilot.widgets.software import install_sheet
from openpilot.selfdrive.ui.sunnypilot.layouts.settings.software import SoftwareLayoutSP
from openpilot.system.ui.lib.application import gui_app


class SoftwareLayoutCP(SoftwareLayoutSP):
  def __init__(self):
    super().__init__()
    self._install_sheet = install_sheet()

  def _on_install_update(self):
    gui_app.push_widget(self._install_sheet)
