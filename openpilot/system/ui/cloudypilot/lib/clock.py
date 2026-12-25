import datetime
import zoneinfo

TIME_ZONES = {
  "America/New_York": "Eastern",
  "America/Chicago": "Central",
  "America/Denver": "Mountain",
  "America/Phoenix": "Arizona",
  "America/Los_Angeles": "Pacific",
  "America/Anchorage": "Alaska",
  "Pacific/Honolulu": "Hawaii",
}


def local_now(zone: str) -> datetime.datetime:
  # The device's own clock always runs in UTC
  try:
    return datetime.datetime.now(zoneinfo.ZoneInfo(zone))
  except (zoneinfo.ZoneInfoNotFoundError, ValueError):
    return datetime.datetime.now(datetime.UTC)


def format_time(now: datetime.datetime, use_24h: bool) -> str:
  return f"{now:%H:%M}" if use_24h else f"{now.hour % 12 or 12}:{now:%M}"


def format_date(now: datetime.datetime) -> str:
  return f"{now:%A, %B} {now.day}"
