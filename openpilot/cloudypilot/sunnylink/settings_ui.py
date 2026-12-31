# cloudypilot additions to sunnylink's settings_ui.json, applied at load time so the
# upstream definition (and its settings_ui_src/ compiler roundtrip) stays untouched.

from openpilot.cloudypilot.common.screen_saver import DURATIONS, duration_label
from openpilot.cloudypilot.common.themes import THEMES
from openpilot.system.ui.cloudypilot.lib.clock import TIME_ZONES

# The cloudypilot UI only runs on the larger screen
NOT_MICI = [{"type": "not", "condition": {"type": "capability", "field": "device_type", "equals": "mici"}}]


def _param_is(key: str, value: bool | int) -> dict:
  return {"type": "param", "key": key, "equals": value}


def _toggle(key: str, title: str, description: str, **extra) -> dict:
  return {"key": key, "widget": "toggle", "title": title, "description": description, **extra}


STEER_RATIO_SECTION = {
  "id": "steer_ratio",
  "title": "Steer Ratio",
  "description": "Custom steering ratio tuning and presets",
  "items": [
    {
      "key": "UseCustomSR",
      "widget": "toggle",
      "title": "Enable Custom Steer Ratio",
      "description": "Enable custom steering ratio tuning to override default vehicle steering ratio.",
      "sub_items": [
        {
          "key": "CustomSR",
          "widget": "option",
          "title": "Steer Ratio",
          "description": "Adjust the steering ratio.",
          "min": 10.0,
          "max": 20.0,
          "step": 0.1,
          "enablement": [
            {
              "type": "offroad_only"
            },
            {
              "type": "param",
              "key": "UseCustomSR",
              "equals": True
            }
          ]
        }
      ]
    }
  ]
}

CLOCK_SECTION = {
  "id": "clock",
  "title": "Clock",
  "description": "Home screen and screen saver clocks",
  "visibility": NOT_MICI,
  "items": [
    {
      "key": "TimeZone",
      "widget": "option",
      "title": "Time Zone",
      "description": "The time zone for the home screen and screen saver clocks.",
      "options": [{"value": zone, "label": name} for zone, name in TIME_ZONES.items()],
    },
    _toggle("Clock24Hour", "24-Hour Clock",
            "Show 24-hour time on the home screen and screen saver clocks. Metric units always use 24-hour time."),
  ],
}

THEME_SECTION = {
  "id": "theme",
  "title": "Theme",
  "description": "Colors of the UI",
  "visibility": NOT_MICI,
  "items": [
    {
      "key": "ColorTheme",
      "widget": "option",
      "title": "Color Theme",
      "description": "The colors of the UI, the startup screen, and the Remote UI and Drives web pages. Driving alerts and the onroad border "
                     + "look the same in every theme.",
      "options": [{"value": name, "label": theme.label} for name, theme in THEMES.items()],
    },
  ],
}

SIDEBAR_SECTION = {
  "id": "sidebar",
  "title": "Sidebar",
  "description": "The sidebar fits 4 tiles, plus the network status. Any extra tiles that are on stay hidden.",
  "visibility": NOT_MICI,
  "items": [
    _toggle("SidebarShowNetwork", "Sidebar: Network", "Show the signal strength and connection type in the sidebar."),
    _toggle("SidebarNetworkIP", "Sidebar: Network IP Address",
            "Show the device's IP address instead of the signal strength when connected to Wi-Fi.",
            enablement=[_param_is("SidebarShowNetwork", True)]),
    _toggle("SidebarShowTemp", "Sidebar: Temperature", "Show the device temperature status in the sidebar."),
    _toggle("SidebarTempDegrees", "Sidebar: Temperature in Degrees", "Show the device temperature in degrees instead of Good or High.",
            enablement=[_param_is("SidebarShowTemp", True)]),
    _toggle("SidebarShowVehicle", "Sidebar: Vehicle", "Show the vehicle (panda) connection status in the sidebar."),
    _toggle("SidebarShowConnect", "Sidebar: Connect", "Show the comma connect status in the sidebar."),
    _toggle("SidebarShowSunnylink", "Sidebar: sunnylink", "Show the sunnylink status in the sidebar."),
    _toggle("SidebarShowStorage", "Sidebar: Storage", "Show the free storage space in the sidebar."),
    _toggle("SidebarShowGps", "Sidebar: GPS", "Show the GPS fix and satellite count in the sidebar."),
    _toggle("SidebarShowBattery", "Sidebar: Car Battery", "Show the car battery voltage in the sidebar."),
    _toggle("SidebarShowRemoteUI", "Sidebar: Remote UI", "Show the number of connected Remote UI clients in the sidebar."),
    _toggle("SidebarShowUpdate", "Sidebar: Update", "Show the software update status in the sidebar."),
    _toggle("SidebarShowLoad", "Sidebar: System Load", "Show the CPU and memory usage in the sidebar."),
  ],
}

QUICK_TOGGLES_SECTION = {
  "id": "quick_toggles",
  "title": "Quick Toggles",
  "description": "The home screen fits 3 quick toggles. Any extra ones that are on stay hidden.",
  "visibility": NOT_MICI,
  "items": [
    _toggle(key, f"Quick Toggle: {label}", f"Show a tile for {name} on the home screen.") for key, label, name in (
      ("QuickToggleShowCloudypilot", "cloudypilot", "Enable cloudypilot"),
      ("QuickToggleShowRemoteUI", "Remote UI", "Remote UI"),
      ("QuickToggleShowICBM", "ICBM", "Intelligent Cruise Button Management"),
      ("QuickToggleShowMads", "MADS", "Modular Assistive Driving System"),
      ("QuickToggleShowSCCVision", "SCC Vision", "Smart Cruise Control - Vision"),
      ("QuickToggleShowSCCMap", "SCC Map", "Smart Cruise Control - Map"),
      ("QuickToggleShowDisengageOnGas", "Disengage on Gas", "Disengage on Accelerator Pedal"),
      ("QuickToggleShowLDW", "Lane Departure", "Lane Departure Warnings"),
      ("QuickToggleShowAlwaysOnDM", "Always-On DM", "Always-On Driver Monitoring"),
      ("QuickToggleShowRecordFront", "Driver Camera", "Record and Upload Driver Camera"),
      ("QuickToggleShowRecordAudio", "Record Audio", "Record and Upload Microphone Audio"),
      ("QuickToggleShowMetric", "Metric Units", "Use Metric System"),
    )
  ],
}

# (panel id, section to insert, id of the section to insert after)
SECTIONS_CP = [
  ("steering", STEER_RATIO_SECTION, "torque"),
  ("display", CLOCK_SECTION, "brightness_timeout"),
  ("visuals", THEME_SECTION, "alerts_extras"),
  ("visuals", SIDEBAR_SECTION, "theme"),
  ("visuals", QUICK_TOGGLES_SECTION, "sidebar"),
]

# (panel id, section id, item to insert, key of the item to insert after)
ITEMS_CP = [
  ("steering", "lane_change", _toggle(
    "AlwaysOnBsm", "Blind Spot Audible Alert",
    "Play an audible alert when a vehicle is detected in the blind spot while the blinker is on, even if lateral control is inactive.",
  ), "AutoLaneChangeBsmDelay"),
  ("display", "brightness_timeout", {
    "key": "ScreenSaverAnimation",
    "widget": "option",
    "title": "Screen Saver Animation",
    "description": "Bounce and Drop move the cloudypilot name around the screen. The others fill it. Road Replay follows the bends of your last drive. "
                   + "Steering Trace draws its steering: the thin line is what was asked for and the thick one is "
                   + "what the car did. Code Rain is clouds raining code.",
    "options": [
      {"value": 0, "label": "Bounce"},
      {"value": 1, "label": "Drop"},
      {"value": 2, "label": "Bounce (Rotating)"},
      {"value": 3, "label": "Drifting Clouds"},
      {"value": 4, "label": "Road Replay"},
      {"value": 5, "label": "Steering Trace"},
      {"value": 6, "label": "Code Rain"},
    ],
    "visibility": NOT_MICI,
    "enablement": [_param_is("ScreenSaverEnabled", True)],
  }, "ScreenSaverTimeout"),
  ("display", "brightness_timeout", _toggle(
    "ScreenSaverClock", "Screen Saver Clock",
    "Show the time and date on every screen saver that fills the screen. They move to a new spot every minute.",
    visibility=NOT_MICI,
    enablement=[_param_is("ScreenSaverEnabled", True), {"type": "param_compare", "key": "ScreenSaverAnimation", "op": ">=", "value": 3}],
  ), "ScreenSaverAnimation"),
  ("visuals", "hud_elements", _toggle(
    "TorqueBarFade", "Steering Arc Fade",
    "Enable or disable the fade at the bottom of the onroad screen with Steering Arc enabled.",
    visibility=NOT_MICI,
    enablement=[_param_is("TorqueBar", True)],
  ), "TorqueBar"),
  ("visuals", "developer_ui", _toggle(
    "UseFeetGPS", "Altitude: Use Feet",
    "Display GPS altitude in feet instead of meters on the bottom Developer UI bar.",
    enablement=[{"type": "any", "conditions": [_param_is("DevUIInfo", 1), _param_is("DevUIInfo", 3)]}],
  ), "DevUIInfo"),
  ("device", "general", {
    "key": "CustomShutdownVoltage",
    "widget": "option",
    "title": "Minimum Battery Voltage",
    "description": "Device will automatically shutdown if the car battery reaches the set voltage. (11.8V is the default)",
    # Anything under 11.8 turns the voltage check off
    "options": [{"value": 11.7, "label": "Disabled"}, {"value": 11.8, "label": "11.8V (Default)"},
                *({"value": v / 10, "label": f"{v / 10}V"} for v in range(119, 129))],
  }, "MaxTimeOffroad"),
  ("developer", "connectivity", _toggle(
    "KonikApi", "Use Konik API", "Use Konik's API rather than comma's. Requires reboot.",
    enablement=[_param_is("ShowAdvancedControls", True)],
  ), "ShowDebugInfo"),
  ("developer", "connectivity", _toggle(
    "EnableRemoteUI", "Remote UI", "Enable remote UI streaming and the drive log viewer on port 8081.",
  ), "KonikApi"),
]


# item key -> options
OPTIONS_CP = {
  "ScreenSaverTimeout": [{"value": seconds, "label": duration_label(seconds)} for seconds in DURATIONS],
}


def _insert_after(entries: list[dict], entry: dict, field: str, after: str) -> None:
  ids = [e[field] for e in entries]
  if entry[field] not in ids:
    entries.insert(ids.index(after) + 1 if after in ids else len(entries), entry)


def apply_settings_ui_cp(schema: dict) -> None:
  panels = {panel["id"]: panel for panel in schema.get("panels", [])}
  for panel_id, section, after_id in SECTIONS_CP:
    panel = panels.get(panel_id)
    if panel is not None:
      _insert_after(panel.setdefault("sections", []), section, "id", after_id)

  for panel_id, section_id, item, after_key in ITEMS_CP:
    for section in panels.get(panel_id, {}).get("sections", []):
      if section["id"] == section_id:
        _insert_after(section.setdefault("items", []), item, "key", after_key)

  for panel in panels.values():
    for section in panel.get("sections", []):
      for item in section.get("items", []):
        if item["key"] in OPTIONS_CP:
          item["options"] = OPTIONS_CP[item["key"]]
