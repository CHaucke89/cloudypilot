import os

import raylib_nb as rl

CLOUDYPILOT_UI = os.getenv("CLOUDYPILOT_UI", "1") == "1"


class GuiApplicationExt:
  background_color: rl.Color = rl.BLACK

  def __init__(self):
    pass

  @staticmethod
  def cloudypilot_ui() -> bool:
    return CLOUDYPILOT_UI
