import argparse
import unittest
from unittest import mock

from openpilot.cloudypilot.tools.explainers import extract


class TestStartsDrive(unittest.TestCase):
  def test_first_segments(self):
    for log in ("/data/media/0/realdata/00000012--abc1234567--0/rlog.zst", "C:\\logs\\2026-12-01--09-00-00--0\\qlog.zst",
                "/logs/00000012--abc1234567--0", "a2a0ccea32023010|2026-12-01--09-00-00/0", "a2a0ccea32023010|2026-12-01--09-00-00/0:3"):
      self.assertTrue(extract.starts_drive([log]), log)

  def test_later_segments(self):
    for log in ("/data/media/0/realdata/00000012--abc1234567--3/rlog.zst", "/logs/00000012--abc1234567--10/rlog.zst",
                "a2a0ccea32023010|2026-12-01--09-00-00/4", "a2a0ccea32023010|2026-12-01--09-00-00/10:12"):
      self.assertFalse(extract.starts_drive([log]), log)

  def test_refuses_drive_start_without_reading_logs(self):
    args = argparse.Namespace(logs=["/logs/r--0/rlog.zst"], start=10., end=30., hz=20., out="x.json", allow_drive_start=False)
    with mock.patch.object(extract, "load") as load:
      self.assertEqual(extract.cmd_clip(args), 1)
      load.assert_not_called()


if __name__ == "__main__":
  unittest.main()
