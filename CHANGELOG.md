cloudypilot Version 0.2.0 (2026-12-27)
========================
* Synced with sunnypilot master (December 18, 2026), which includes openpilot 1.0
  * See RELEASES.md for the openpilot release notes
* Vehicle & Controls
  * HKG angle steering: lateral acceleration and jerk limits are back to sunnypilot's values; the raised limits in 0.1.0 now apply only to the developer's own device
  * HKG angle steering: less resistance when you steer against it, and full torque when you lightly steer into a turn with it
  * HKG angle steering: low-speed steering lag is now accounted for when planning
  * HKG angle steering: steering drops out cleanly when a request is outside the safety limits
  * Holding the distance button no longer triggers a soft reboot while engaged
* Bluetooth Controllers
  * Pair an Xbox or other Bluetooth LE controller and test its inputs from the Bluetooth settings
  * Steer, accelerate, and brake with a paired controller in Joystick Debug Mode
* Home Screen & Theme
  * New dashboard home screen with a clock, device status, driving model, software updates, power button, and quick toggles
  * Software card: check for, download, and install updates from the home screen
  * Nord dark theme across the UI, startup screens, onroad border, and web pages, with a new logo and boot spinner
  * Settings tabs are grouped into colored sections
  * The speed limit sign is hidden when no limit is known
* Personalize Panel
  * Choose up to four sidebar tiles, including new Storage, GPS, Car Battery, Remote UI, Update, and System Load tiles
  * Hold and drag sidebar tiles to reorder them while parked
  * Choose up to three home screen quick toggles
  * Show the IP address in the sidebar network indicator, and set the clock's time zone
* Screen Saver
  * New Drifting Clouds, Road Replay, and Steering Trace animations, with an optional clock
  * Longer durations, up to Always On
* Drive Log Viewer
  * Review drives stored on the device at `http://<device-ip>:8081/drives`, with engagements, alerts, errors, and steering charts
  * Compare steering tuning across drives
* Remote UI
  * Reconnects more reliably after the connection drops
  * Fixed the server failing to start because port 8081 was already in use
  * Fixed quick clicks being missed, and unchanged frames are no longer re-encoded
* Release
  * `master-prebuilt` is now built on GitHub runners
  * Git LFS files moved to GitLab

cloudypilot Version 0.1.0 (2026-11-01)
========================
* Initial release of cloudypilot, a personal fork of sunnypilot
  * Based on sunnypilot master (October 29, 2026), which includes sunnypilot v2026.002.000
  * See CHANGELOG-SP.md for the full sunnypilot and openpilot changelog history
* Vehicle & Controls
  * HKG angle-steering support for 2025+ CAN-FD Hyundai/Kia/Genesis vehicles, including adjusted steering-angle limits
  * Custom Steer Ratio: override the learned steering ratio with a fixed value, with the current learned value shown for reference
  * Blind Spot Audible Alert: play an alert when a vehicle is in the blind spot while the blinker is on, even if lateral control is inactive
  * Minimum Battery Voltage: configurable low-voltage shutdown threshold
* Remote UI
  * Built-in Remote UI streamer: view and control the device from a browser at `http://<device-ip>:8081`
  * Toggle in Developer settings; runs alongside other processes
  * Adaptive frame streaming, resolution scaling, and keyboard input support
  * Remote input is blocked while engaged
  * Installable as a Progressive Web App (PWA)
  * Remote UI dependencies are auto-installed after AGNOS updates
* User Interface
  * Home screen shows the active model, current branch, and Always Offroad controls
  * Soft Reboot button in the Device panel; `sudo systemctl restart comma` no longer triggers the hardware-reset prompt
  * Reset configurable options to their defaults by tapping the current value
  * Screen Saver Animation: choose Bounce, Drop, or Bounce (Rotating)
  * Steering Arc Fade: toggle the steering arc background fade independently
  * Developer UI: option to show altitude in feet
  * cloudypilot branding, boot spinner, path colors, and sidebar
* Connectivity
  * Use Konik API: option to use stable.konik.ai instead of comma connect
* Release
  * `master-prebuilt` branch is automatically built on every push to `master` for faster boot times
