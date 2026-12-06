#!/usr/bin/env bash
# git lfs pull from the GitLab copy in .lfsconfig, then from GitHub for anything not on GitLab yet
# (a push is only on GitLab after the gitlab-lfs-sync workflow runs). Arguments go to git lfs pull.
set -euo pipefail

GITHUB_LFS_URL="https://github.com/CHaucke89/cloudypilot.git/info/lfs"

# These objects were never uploaded to any LFS server (not here, not upstream), so pulling them 404s.
UNAVAILABLE="openpilot/sunnypilot/modeld_v2/models/driving_warp_*_tinygrad.pkl"

# An --exclude on the command line replaces lfs.fetchexclude, so merge the two to keep CI's exclusions.
args=()
exclude="$(git config lfs.fetchexclude || true)"
while [ $# -gt 0 ]; do
  case "$1" in
    --exclude=*|-X=*) exclude="${exclude:+$exclude,}${1#*=}" ;;
    --exclude|-X) shift; exclude="${exclude:+$exclude,}$1" ;;
    *) args+=("$1") ;;
  esac
  shift
done
args+=(--exclude="${exclude:+$exclude,}$UNAVAILABLE")

if ! git lfs pull "${args[@]}"; then
  echo "LFS pull from GitLab failed, fetching what's missing from GitHub" >&2
  git -c lfs.url="$GITHUB_LFS_URL" lfs pull "${args[@]}"
fi
