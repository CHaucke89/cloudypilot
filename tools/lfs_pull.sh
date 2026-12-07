#!/usr/bin/env bash
# git lfs pull from the GitLab copy in .lfsconfig, then from GitHub for anything not on GitLab yet
# (a push is only on GitLab after the gitlab-lfs-sync workflow runs). Arguments go to git lfs pull.
set -euo pipefail

GITHUB_LFS_URL="https://github.com/CHaucke89/cloudypilot.git/info/lfs"

# .lfsconfig's fetchexclude lists objects that were never uploaded anywhere. Both git config's
# lfs.fetchexclude and --exclude override it, so it's added back to the merged list.
UNAVAILABLE="$(git config -f "$(git rev-parse --show-toplevel)/.lfsconfig" lfs.fetchexclude || true)"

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
exclude="${exclude:+$exclude,}$UNAVAILABLE"
args+=(--exclude="${exclude%,}")

if ! git lfs pull "${args[@]}"; then
  echo "LFS pull from GitLab failed, fetching what's missing from GitHub" >&2
  git -c lfs.url="$GITHUB_LFS_URL" lfs pull "${args[@]}"
fi
