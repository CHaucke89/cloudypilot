import argparse
import unittest
from unittest import mock

from openpilot.cloudypilot.tools.explainers import extract


ROUTE = "a2a0ccea32023010|2026-12-01--09-00-00"


class TestStartsDrive(unittest.TestCase):
  def test_first_segments(self):
    for log in ("/data/media/0/realdata/00000012--abc1234567--0/rlog.zst", "C:\\logs\\2026-12-01--09-00-00--0\\qlog.zst",
                "/logs/00000012--abc1234567--0", f"{ROUTE}/0", f"{ROUTE}--0", f"{ROUTE}/0:3", f"{ROUTE}/0/q"):
      self.assertTrue(extract.starts_drive([log]), log)

  def test_ranges_that_may_include_segment_zero(self):
    # A bare route is read from segment 0; negative indexes and steps depend on the route's length
    for log in (ROUTE, f"{ROUTE}/q", "a2a0ccea32023010_2026-12-01--09-00-00", "a2a0ccea32023010/2026-12-01--09-00-00",
                f"{ROUTE}/:3", f"{ROUTE}/-1", f"{ROUTE}/-3:", f"{ROUTE}/5::-1",
                "https://connect.comma.ai/a2a0ccea32023010/2026-12-01--09-00-00/30/200"):
      self.assertTrue(extract.starts_drive([log]), log)

  def test_later_segments(self):
    for log in ("/data/media/0/realdata/00000012--abc1234567--3/rlog.zst", "/logs/00000012--abc1234567--10/rlog.zst",
                f"{ROUTE}/4", f"{ROUTE}--4", f"{ROUTE}/10:12", f"{ROUTE}/2:/q", f"{ROUTE}/1::2",
                "https://connect.comma.ai/a2a0ccea32023010/2026-12-01--09-00-00/300/420"):
      self.assertFalse(extract.starts_drive([log]), log)

  def test_any_log_can_start_the_drive(self):
    later = "/logs/00000012--abc1234567--3/rlog.zst"
    self.assertFalse(extract.starts_drive([later]))
    self.assertTrue(extract.starts_drive([later, "/logs/00000012--abc1234567--0/rlog.zst"]))

  def test_refuses_drive_start_without_reading_logs(self):
    args = argparse.Namespace(logs=["/logs/r--0/rlog.zst"], start=10., end=30., hz=20., out="x.json", allow_drive_start=False)
    with mock.patch.object(extract, "load") as load:
      self.assertEqual(extract.cmd_clip(args), 1)
      load.assert_not_called()


if __name__ == "__main__":
  unittest.main()
