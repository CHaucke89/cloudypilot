<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/banner-light.webp" />
    <img width="560" alt="cloudypilot" src="docs/assets/banner-dark.webp" />
  </picture>
</p>

cloudypilot is a personal fork of [sunnypilot](https://github.com/sunnypilot/sunnypilot), itself a fork of [openpilot](https://github.com/commaai/openpilot). It adds a dashboard home screen, a customizable sidebar, a Remote UI you can open in a browser, and a drive log viewer. The project is primarily maintained for personal use, but you're welcome to use anything you find here however you see fit.

> **This is a potentially unsafe fork.** cloudypilot is not affiliated with, endorsed by, or supported by sunnypilot, comma.ai, or the openpilot developers.

<p align="center">
  <img width="720" alt="cloudypilot home screen" src="docs/screenshots/home.webp" />
  <br />
  <em>The home screen: clock, device status, driving model, software updates, power button, and quick toggles.</em>
</p>

## Safety-critical changes and risk

cloudypilot includes changes to safety-critical code, including steering-angle limits. While this does not explicitly break any of comma's rules, tread carefully if using this fork and uploading to comma connect. Driver-monitoring and longitudinal-engagement safety code have not been intentionally weakened or removed.

This software operates a motor vehicle. Use it only if you understand the risks, follow all local laws, and can maintain constant attention and control. **Install and use cloudypilot entirely at your own risk.** It is alpha-quality research software, not a product, and comes with no warranty.

## Installation

Install cloudypilot using this URL: `installer.hauckelabs.dev`. It installs the `master-prebuilt` branch.

### Which branch to use

Do **not** install the `ch-dev` branch; it will only run on one specific device. Only these two branches should be installed on a device:

- `master` is also the only branch to use for development. It is regularly synced with upstream sunnypilot, so new sunnypilot features land here as well.
- `master-prebuilt` boots considerably faster. It is automatically built on every push to `master`, so it is always up-to-date. Use it only for device installation, as much of the source code is no longer present.

## What cloudypilot adds and changes

### Driving and device settings

- Override the learned steering-ratio value with a custom fixed value.
- Configure the low-voltage shutdown threshold.
- Show GPS altitude in feet in the on-road developer UI.
- Turn the Steering Arc's background fade on or off separately from the arc itself.
- Select the stable.konik.ai API instead of comma connect.
- Configure a 0–10 second post-blinker delay before lateral control re-engages when **Pause Lateral Control with Blinker** is enabled. This feature has since been merged upstream into sunnypilot.

### Interface, reboot, and remote access

- Add a **Soft Reboot** button to the Device panel and support `sudo systemctl restart comma` without triggering the hardware-reset prompt. Standard hardware reboot behavior is preserved.
- Reset configurable options to their defaults by tapping the current value.
- Rework the home screen into a dashboard with a clock, device status, the driving model, software updates, power controls, and quick toggles. See [Home screen](#home-screen).
- Customize and reorder the sidebar, and choose the home screen quick toggles, from the new **Personalize** settings panel. See [Personalize the sidebar and quick toggles](#personalize-the-sidebar-and-quick-toggles).
- Choose a color theme in the **Personalize** panel: Frost (blue), Aurora (orange, violet, and pink), Twilight (violet, blue, and pink), or Fjord (green, gold, and blue). Aurora is the default.
- View and interact with the device from a browser. See [Remote UI](#remote-ui-in-a-browser).
- Review stored drives and compare steering tuning. See [Drive Log Viewer](#drive-log-viewer).

## Home screen

The home screen is a dashboard:

- **Clock** shows the time and date. The time zone is set in the **Personalize** panel, and metric units switch it to 24-hour time.
- **Status** reads "Ready to drive", or names what's in the way: offroad alerts, no panda, a hot device, Always Offroad, or cloudypilot being off. Tap it to open the alerts when there are any.
- **Power button** opens **Soft Reboot**, **Reboot**, and **Power Off**.
- **Driving Model** shows the current driving model. Tap it to open the Models panel.
- **Software** shows the same update status and target branch as the Software panel. Tap it for its options:
  - **Check for Updates** looks for a new version and becomes **Download Update** when there is one.
  - **Install Update** installs a downloaded update with a **Soft Reboot** or a full **Reboot**, and discards local changes. If the update includes a new AGNOS version, a soft reboot turns into a full one by itself.
  - **Change Branch** opens the Software panel.
- **Quick toggles** are tiles that fill with color while they're on. Always Offroad is always there, next to up to three others. The defaults are cloudypilot, Remote UI, and ICBM (Intelligent Cruise Button Management, when the car supports it). Change them in the [**Personalize** panel](#home-screen-quick-toggles).

Until the device is paired, the pairing prompt takes the place of the quick toggles.

## Personalize the sidebar and quick toggles

The **Personalize** panel in Settings controls which status tiles appear in the sidebar. The network indicator can be shown or hidden, and can show the device's IP address in place of the signal strength when connected to Wi-Fi. Up to four of the following tiles can be enabled at once:

- **Temperature**, shown as Good/High or, optionally, in degrees
- **Vehicle** (panda connection)
- **Connect** (comma connect/konik stable status)
- **sunnylink**
- **Storage** (free space)
- **GPS** (fix and satellite count)
- **Car Battery** (voltage)
- **Remote UI** (number of connected clients)
- **Update** (software update status, held at its last offroad value while driving)
- **System Load** (CPU and memory usage)

Once four tiles are on, the rest are disabled until one is turned off.

<p align="center">
  <img width="360" alt="Three sidebar tile layouts" src="docs/screenshots/sidebar-tiles.webp" />
  <br />
  <em>Pick up to four tiles and arrange them however you like.</em>
</p>

To reorder the tiles while parked, hold one for half a second until it lifts, then drag it to a new spot. The order is saved, and hidden tiles keep their place for when they're turned back on.

### Home screen quick toggles

The **Personalize** panel also controls which quick toggles appear on the home screen. Up to three of the following can be shown at once:

- **cloudypilot**
- **Remote UI**
- **ICBM** (Intelligent Cruise Button Management)
- **MADS** (Modular Assistive Driving System)
- **SCC Vision** and **SCC Map** (Smart Cruise Control)
- **Disengage on Gas**
- **Lane Departure** (warnings)
- **Always-On DM** (driver monitoring)
- **Driver Camera** (record and upload)
- **Record Audio**
- **Metric Units**

Once three are on, the rest are disabled until one is turned off. Toggles that don't apply to the car show as unavailable. For example, ICBM is unavailable when cloudypilot controls longitudinal, and SCC is unavailable without either cloudypilot longitudinal or ICBM.

## Remote UI in a browser

To view and interact with the comma device remotely:

1. Turn on the `Remote UI` toggle in Developer settings or its tile on the home screen.
2. Connect to the same Wi-Fi network as the device.
3. Open `http://<device-ip>:8081` in your browser.

<p align="center">
  <img width="640" alt="Remote UI on a phone" src="docs/screenshots/remote-ui.webp" />
  <br />
  <em>Change settings from your phone with Remote UI.</em>
</p>

To see how many clients are connected, turn on the **Remote UI** sidebar tile in the **Personalize** panel.

The server is the [raylib implementation of the openpilot remote UI streamer](https://github.com/CHaucke89/op-remote-ui) and runs alongside the other openpilot/sunnypilot/cloudypilot processes. To check that it's running, connect to the device through SSH and attach to the comma tmux session with `tmux a`, where its output appears.

## Drive Log Viewer

With Remote UI on, open `http://<device-ip>:8081/drives` (or tap **Drives** on the Remote UI page) to look through the drives stored on the device. Each drive shows a timeline of when cloudypilot was engaged, with every disengagement, alert, and logged error. Tap one of these events to chart requested against actual steering around that moment, along with measured lateral acceleration, driver torque, and speed.

**Compare steering tuning** groups your drives by commit and steering settings, and compares how closely the car followed the requested steering and how often you overrode it, at similar speeds and on similar roads. It also charts the steer ratio, angle offset, tire stiffness, and steering delay learned on each drive. These numbers are kept after the drives themselves are deleted.

Logs are only read while the car is parked. Steering charts use the full 100 Hz log, and fall back to the reduced 10 Hz log if the full one is gone.

## Install Remote UI as a web app (PWA)

You can install the Remote UI page to a home screen or desktop for a more app-like, fullscreen experience.

### Before installing

- Make sure the stream server is running and reachable on your local network.
- Rotate phones to landscape for best usability.

### iPhone / iPad (Safari)

1. Open `http://<device-ip>:8081` in Safari.
2. Tap the Share button.
3. Tap **Add to Home Screen**.
4. Launch from the new home-screen icon.

Notes:

- Installing from the home screen gives the best fullscreen behavior.
- If the UI appears stale after an update, close and reopen the app.

### Android (Chrome / Samsung Internet / Other Chromium browsers)

1. Open `http://<device-ip>:8081`.
2. Open the browser menu.
3. Tap **Install app** / **Add to Home screen** (varies by device/browser).
4. Launch from the app drawer or home screen.

### Desktop (Chrome / Edge)

1. Open `http://<device-ip>:8081`.
2. Click the install icon in the address bar, or open the browser menu and choose **Install** / **Apps**.
3. Launch the installed app window from your OS app launcher.

### macOS (Safari)

1. Open `http://<device-ip>:8081` in Safari.
2. Use **File** -> **Add to Dock**.
3. Launch from Dock as a standalone web app.

### Remote UI troubleshooting

- No live updates (only first frame): restart the stream server and reopen the app.
- Inputs work but video is frozen: close all open Remote UI tabs/windows, then reconnect once.
- Scale/layout looks wrong after rotation: rotate back, wait one second, then rotate again.

## Development

- If you find a feature that would be useful upstream in sunnypilot, open an issue. A pull request can be made, if feasible.
- Git LFS files are hosted on GitLab instead of GitHub. `tools/op.sh setup` pulls them with `tools/lfs_pull.sh`, which falls back to GitHub for anything GitLab doesn't have. Run that script instead of `git lfs pull` when pulling LFS files manually.
- Non-draft pull requests are reviewed automatically by Claude, and mentioning `@claude` in an issue or PR comment (write access required) asks it to respond or make changes.

## Related documentation

- [Vehicle support](docs/CARS.md)
- [Safety documentation](docs/SAFETY.md)
- [Limitations](docs/LIMITATIONS.md)
- [Contributing](docs/CONTRIBUTING.md)

## Licensing and attribution

cloudypilot contains original work and substantial portions derived from sunnypilot and openpilot. Credit for the vast majority of the codebase belongs to their respective developers.

> This project uses software from Haibin Wen and SUNNYPILOT LLC and is licensed under a custom license requiring permission for use.
>
> sunnypilot is released under the MIT License. This repository includes original work as well as significant portions of code derived from openpilot by comma.ai, which is also released under the MIT license with additional disclaimers.

The original openpilot license notice, including comma.ai's indemnification and alpha-software disclaimer, is reproduced below as required:

> openpilot is released under the MIT license. Some parts of the software are released under other licenses as specified.
>
> Any user of this software shall indemnify and hold harmless Comma.ai, Inc. and its directors, officers, employees, agents, stockholders, affiliates, subcontractors and customers from and against all allegations, claims, actions, suits, demands, damages, liabilities, obligations, losses, settlements, judgments, costs and expenses (including without limitation attorneys’ fees and costs) which arise out of, relate to or result from any use of this software by user.
>
> **THIS IS ALPHA QUALITY SOFTWARE FOR RESEARCH PURPOSES ONLY. THIS IS NOT A PRODUCT.**
>
> **YOU ARE RESPONSIBLE FOR COMPLYING WITH LOCAL LAWS AND REGULATIONS.**
>
> **NO WARRANTY EXPRESSED OR IMPLIED.**
