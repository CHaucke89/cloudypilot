#!/usr/bin/env bash

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null && pwd )"
TOUCH_COUNT="/sys/class/input/input2/device/touch_count"
FAKE_TOUCH_COUNT="/data/touch_count"


source "$DIR/launch_env.sh"

function agnos_init {
  # TODO: move this to agnos
  sudo rm -f /data/etc/NetworkManager/system-connections/*.nmmeta
  rm -f /data/scons_cache/config.lock

  # set success flag for current boot slot
  sudo abctl --set_success

  # Check if AGNOS update is required
  if [ "$(< /VERSION)" != "$AGNOS_VERSION" ]; then
    AGNOS_PY="$DIR/openpilot/common/hardware/comma/agnos.py"
    MANIFEST="$DIR/openpilot/system/hardware/comma/agnos.json"
    if "$AGNOS_PY" --verify "$MANIFEST"; then
      sudo reboot
    fi
    while true; do
      "$DIR/openpilot/common/hardware/comma/updater" "$AGNOS_PY" "$MANIFEST"
    done
  fi
}

function ci_runner_limits {
  # AGNOS caps every service at 128M and system.slice at 512M, which OOM-kills the GitHub runner's builds.
  # /run is tmpfs: it costs no rootfs space and is re-applied each boot, since AGNOS updates reset /etc.
  local unit name dir
  for unit in /etc/systemd/system/actions.runner.*.service; do
    [ -f "$unit" ] || continue
    name="$(basename "$unit")"
    dir="/run/systemd/system/$name.d"
    [ -f "$dir/background.conf" ] && continue
    sudo mkdir -p "$dir"
    # same name as AGNOS's service.d/background.conf, so it replaces that drop-in for this unit
    printf '[Service]\nMemoryMax=infinity\n' | sudo tee "$dir/background.conf" > /dev/null
    printf '[Service]\nSlice=ci.slice\n' | sudo tee "$dir/slice.conf" > /dev/null
    sudo systemctl daemon-reload
    sudo systemctl try-restart "$name"
  done
}

function setup_aliases {
  BASH_ALIASES="$HOME/.bash_aliases";
  ALIASES="alias gf='git fetch'
  alias gsu='git submodule update --recursive'
  alias gp='git pull'
  alias grh='git reset --hard'
  alias rb='sudo reboot'
  alias sr='sudo systemctl restart comma'
  alias sc='scons -u -j8'
  alias update='gp && gsu && rb'
  alias supdate='gp && gsu && sr'
  alias ta='tmux a'
  alias srta='sr && sleep 2 && ta'";

  grep -qxF "$ALIASES" "$BASH_ALIASES" || echo "$ALIASES" > "$BASH_ALIASES";
}

function override_touch_count {
  # Mount fake touch_count on launch to avoid system reset prompt with soft reboot.
  # Bind mount does not persist across reboots, so default behavior is preserved with a standard reboot.
  if ! grep -q "/dev/sda12 $TOUCH_COUNT" /etc/mtab; then
    echo "touch_count entry not found in mtab"
    if [ ! -f "$FAKE_TOUCH_COUNT" ]; then
      echo "Dummy touch_count not found, creating"
      echo -e "0" > "$FAKE_TOUCH_COUNT"
    fi
    echo "Bind mounting dummy touch_count"
    sudo mount --bind -o ro "$FAKE_TOUCH_COUNT" "$TOUCH_COUNT"
  fi
}

function launch {
  # Remove orphaned git lock if it exists on boot
  [ -f "$DIR/.git/index.lock" ] && rm -f "$DIR/.git/index.lock"

  # Check to see if there's a valid overlay-based update available. Conditions
  # are as follows:
  #
  # 1. The DIR init file has to exist, with a newer modtime than anything in
  #    the DIR Git repo. This checks for local development work or the user
  #    switching branches/forks, which should not be overwritten.
  # 2. The FINALIZED consistent file has to exist, indicating there's an update
  #    that completed successfully and synced to disk.

  if [ -f "${DIR}/.overlay_init" ]; then
    find "${DIR}/.git" -newer "${DIR}/.overlay_init" | grep -q '.' 2> /dev/null
    if [ $? -eq 0 ]; then
      echo "${DIR} has been modified, skipping overlay update installation"
    else
      if [ -f "${STAGING_ROOT}/finalized/.overlay_consistent" ]; then
        if [ ! -d /data/safe_staging/old_openpilot ]; then
          echo "Valid overlay update found, installing"
          LAUNCHER_LOCATION="${BASH_SOURCE[0]}"

          mv "$DIR" /data/safe_staging/old_openpilot
          mv "${STAGING_ROOT}/finalized" "$DIR"
          cd "$DIR"
          # releases before the openpilot/ move can't swap AGNOS on newer AGNOS, use ours
          [ ! -L system/hardware/tici/agnos.json ] && /data/safe_staging/old_openpilot/openpilot/common/hardware/comma/agnos.py --verify system/hardware/tici/agnos.json && sudo reboot

          # msgq queues survive a soft reboot, and a version with smaller ones would write past their end
          rm -f /dev/shm/msgq_*

          echo "Restarting launch script ${LAUNCHER_LOCATION}"
          unset AGNOS_VERSION
          exec "${LAUNCHER_LOCATION}"
        else
          echo "openpilot backup found, not updating"
          # TODO: restore backup? This means the updater didn't start after swapping
        fi
      fi
    fi
  fi

  # handle pythonpath
  ln -sfn "$(pwd)" /data/pythonpath
  export PYTHONPATH="$PWD"

  # submodule package symlinks for PYTHONPATH imports on device.
  # on PC these come from editable installs via pyproject.toml / uv.
  ln -sfn msgq_repo/msgq msgq
  ln -sfn opendbc_repo/opendbc opendbc
  ln -sfn rednose_repo/rednose rednose
  ln -sfn teleoprtc_repo/teleoprtc teleoprtc
  ln -sfn tinygrad_repo/tinygrad tinygrad

  # ~/ is too small to hold the server needed to connect these via ssh.
  # symlink to /data/ where there's plenty of room, and it's persistent.
  mkdir -p /data/.claude
  mkdir -p /data/.zed_server
  ln -sfT /data/.claude "$HOME/.claude"
  ln -sfT /data/.zed_server "$HOME/.zed_server"

  # hardware specific init
  if [ -f /AGNOS ]; then
    agnos_init
    ci_runner_limits
  fi

  # write tmux scrollback to a file
  tmux capture-pane -pq -S-1000 > /tmp/launch_log

  # start manager
  cd openpilot/system/manager
  if [ ! -f "$DIR/prebuilt" ]; then
    ./build.py
  fi
  ./manager.py

  # if broken, keep on screen error
  while true; do sleep 1; done
}

override_touch_count
setup_aliases
launch
