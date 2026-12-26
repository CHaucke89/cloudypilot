from openpilot.common.test import OpenpilotTestCase
from openpilot.selfdrive.ui.cloudypilot.theme import missing_constants


class TestTheme(OpenpilotTestCase):
  def test_themed_constants_exist(self):
    assert missing_constants() == []
