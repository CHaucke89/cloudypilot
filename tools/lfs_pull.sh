#!/usr/bin/env bash
# git lfs pull from the GitLab copy in .lfsconfig, then from GitHub for anything not on GitLab yet
# (a push is only on GitLab after the gitlab-lfs-sync workflow runs). Arguments go to git lfs pull.
set -euo pipefail

GITHUB_LFS_URL="https://github.com/CHaucke89/cloudypilot.git/info/lfs"

if ! git lfs pull "$@"; then
  echo "LFS pull from GitLab failed, fetching what's missing from GitHub" >&2
  git -c lfs.url="$GITHUB_LFS_URL" lfs pull "$@"
fi
