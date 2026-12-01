#!/usr/bin/env bash
# Copy the LFS objects REF (default HEAD) references from GitHub to the GitLab copy in .lfsconfig,
# since GitLab's free tier can't mirror LFS from GitHub. Only objects GitLab lacks are downloaded,
# to keep GitHub LFS bandwidth down. Needs GITLAB_LFS_TOKEN, a token with write_repository.
set -euo pipefail

REF="${1:-HEAD}"
GITHUB_LFS_URL="https://github.com/CHaucke89/cloudypilot.git/info/lfs"
GITLAB_LFS_URL="$(git config -f "$(git rev-parse --show-toplevel)/.lfsconfig" lfs.url)"
export GITLAB_LFS_TOKEN

files="$(git lfs ls-files --json "$REF")"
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
git -c lfs.url="$GITHUB_LFS_URL" lfs fetch --include="$include" origin "$REF"

mapfile -t missing_oids < <(jq -r '.[]' <<<"$missing")
# shellcheck disable=SC2016
git -c lfs.url="$GITLAB_LFS_URL" -c credential.helper= \
  -c credential.helper='!f() { echo username=oauth2; echo "password=$GITLAB_LFS_TOKEN"; }; f' \
  lfs push --object-id origin "${missing_oids[@]}"
