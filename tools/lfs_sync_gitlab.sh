#!/usr/bin/env bash
# Copy the LFS objects REF (default HEAD) references from GitHub to the GitLab copy in .lfsconfig,
# since GitLab's free tier can't mirror LFS from GitHub. Only objects GitLab lacks are downloaded,
# to keep GitHub LFS bandwidth down. Needs GITLAB_LFS_TOKEN, a token with write_repository.
set -euo pipefail

REF="${1:-HEAD}"
GITHUB_LFS_URL="https://github.com/CHaucke89/cloudypilot.git/info/lfs"
LFSCONFIG="$(git rev-parse --show-toplevel)/.lfsconfig"
GITLAB_LFS_URL="$(git config -f "$LFSCONFIG" lfs.url)"
UNAVAILABLE="$(git config -f "$LFSCONFIG" lfs.fetchexclude || true)"
export GITLAB_LFS_TOKEN

files="$(git lfs ls-files --json ${UNAVAILABLE:+--exclude="$UNAVAILABLE"} "$REF")"
objects="$(jq -c '[.files[] | {oid, size}] | unique_by(.oid)' <<<"$files")"

missing="$(jq -n --argjson o "$objects" '{operation: "upload", transfer: ["basic"], objects: $o}' \
  | curl -fsS --retry 3 -u "oauth2:$GITLAB_LFS_TOKEN" -X POST \
      -H "Accept: application/vnd.git-lfs+json" -H "Content-Type: application/vnd.git-lfs+json" \
      "$GITLAB_LFS_URL/objects/batch" -d @- \
  | jq -c '[.objects[] | select(.actions.upload) | .oid]')"

count="$(jq length <<<"$missing")"
echo "$(jq length <<<"$objects") LFS objects at $REF, $count missing on GitLab"
[ "$count" -eq 0 ] && exit 0

include="$(jq -r --argjson m "$missing" '[.files[] | select(.oid as $o | $m | index($o)) | .name] | join(",")' <<<"$files")"
# One object missing on GitHub fails the whole fetch, so push whatever did arrive before failing.
git -c lfs.url="$GITHUB_LFS_URL" lfs fetch --include="$include" origin "$REF" || true

lfs_dir="$(git rev-parse --git-common-dir)/lfs/objects"
fetched=()
lost=()
for oid in $(jq -r '.[]' <<<"$missing"); do
  if [ -f "$lfs_dir/${oid:0:2}/${oid:2:2}/$oid" ]; then fetched+=("$oid"); else lost+=("$oid"); fi
done

if [ "${#fetched[@]}" -gt 0 ]; then
  # shellcheck disable=SC2016
  git -c lfs.url="$GITLAB_LFS_URL" -c credential.helper= \
    -c credential.helper='!f() { echo username=oauth2; echo "password=$GITLAB_LFS_TOKEN"; }; f' \
    lfs push --object-id origin "${fetched[@]}"
fi

if [ "${#lost[@]}" -gt 0 ]; then
  echo "Missing on GitHub LFS too, not synced:" >&2
  jq -r --arg l "${lost[*]}" '.files[] | select(.oid as $o | $l | split(" ") | index($o)) | "  \(.name)"' <<<"$files" >&2
  exit 1
fi
