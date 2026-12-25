ALWAYS_ON = 0  # ScreenSaverTimeout, otherwise in seconds
DURATIONS = (*range(60, 601, 60), 900, 1800, 3600, 7200, 14400, ALWAYS_ON)


def duration_label(seconds: int) -> str:
  if seconds == ALWAYS_ON:
    return "Always On"
  return f"{seconds // 3600} h" if seconds >= 3600 else f"{seconds // 60} m"
