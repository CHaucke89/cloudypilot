#!/usr/bin/env bash
# Checks the fork invariants an upstream sync tends to break. Run from the cloudypilot root.
# Usage: check_sync.sh [BASE] [REF]   REF defaults to HEAD; BASE, the pre-sync master, defaults to
# REF's first parent when REF is a merge, else origin/master.
set -uo pipefail

REF="${2:-HEAD}"
if git rev-parse -q --verify "$REF^2" >/dev/null; then BASE="${1:-$REF^1}"; else BASE="${1:-origin/master}"; fi
OPENDBC_URL="https://github.com/CHaucke89/opendbc"
GITHUB_LFS_URL="https://github.com/CHaucke89/cloudypilot.git/info/lfs"
fails=0
pass() { echo "PASS  $*"; }
fail() { echo "FAIL  $*"; fails=$((fails + 1)); }

markers="$(git grep -nE '^(<<<<<<<|>>>>>>>) ' "$REF" -- . ':!*.patch' ':!*.diff' 2>/dev/null)"
[ -z "$markers" ] && pass "no conflict markers" || fail "conflict markers:"$'\n'"$markers"

keep_re='^\.github/workflows/(tests\.yaml|cereal_validation\.yaml|test_models\.yml|claude\.yaml|claude-review\.yaml|cloudypilot-[^/]+\.yaml)$'
kept="$(git ls-tree -r --name-only "$REF" .github/workflows | grep -E "$keep_re")"
used="$(for wf in $kept; do git show "$REF:$wf"; done | grep -oE 'uses: *\./\.github/workflows/[^ @/]+' | sed -E 's#.*/##' | sort -u)"
extra="$(git ls-tree -r --name-only "$REF" .github/workflows | grep -vE "$keep_re" \
  | grep -vE "^\.github/workflows/($(paste -sd'|' <<<"${used:-none}"))/")"
[ -z "$extra" ] && pass "only fork workflows and the actions they use" || fail "sunnypilot-only workflows to delete:"$'\n'"$extra"

for f in .github/workflows/tests.yaml .github/workflows/cloudypilot-build-prebuilt.yaml \
         .github/workflows/cloudypilot-gitlab-lfs-sync.yaml scripts/manage-powersave.py \
         tools/lfs_pull.sh tools/lfs_sync_gitlab.sh CLAUDE.md; do
  git cat-file -e "$REF:$f" 2>/dev/null && pass "kept $f" || fail "missing fork file $f"
done

tree="$(git ls-tree -r --name-only "$REF")"
dangling=""
for wf in $(grep -E '^\.github/workflows/[^/]+\.ya?ml$' <<<"$tree"); do
  body="$(git show "$REF:$wf")"
  for a in $(grep -oE 'uses: *\./[^ @]+' <<<"$body" | sed -E 's/uses: *\.\///'); do
    grep -qxE "${a%/}/action\.ya?ml" <<<"$tree" || dangling+="  $wf uses $a"$'\n'
  done
  for f in $(grep -oE '(^|[ "=(])(scripts|tools|release)/[A-Za-z0-9_./-]+\.(py|sh)' <<<"$body" | sed -E 's/^[ "=(]//' | sort -u); do
    grep -qxF "$f" <<<"$tree" || dangling+="  $wf runs $f"$'\n'
  done
done
[ -z "$dangling" ] && pass "every local action and script the workflows use exists" \
  || fail "workflows reference paths that don't exist:"$'\n'"$(sort -u <<<"${dangling%$'\n'}")"

missing_mods="$(git ls-tree -r --name-only "$REF" | python3 -c '
import ast, subprocess, sys
ref = sys.argv[1]
tree = set(sys.stdin.read().split())
dirs = {p.rsplit("/", i)[0] for p in tree for i in range(1, p.count("/") + 1)}
def exists(mod):
    p = mod.replace(".", "/")
    return p in dirs or any(p + ext in tree for ext in (".py", ".pyx", ".pyi", ".cc", ".so"))
for path in sorted(t for t in tree if t.endswith(".py") and "/cloudypilot/" in "/" + t):
    src = subprocess.run(["git", "show", f"{ref}:{path}"], capture_output=True, text=True).stdout
    try:
        nodes = ast.walk(ast.parse(src))
    except SyntaxError as e:
        print(f"  {path}: syntax error line {e.lineno}")
        continue
    for n in nodes:
        mods = [a.name for a in n.names] if isinstance(n, ast.Import) else [n.module] if isinstance(n, ast.ImportFrom) and n.module and not n.level else []
        for m in mods:
            if m.startswith("openpilot.") and not exists(m):
                print(f"  {path}:{n.lineno} imports {m}")
' "$REF")"
[ -z "$missing_mods" ] && pass "fork Python imports only openpilot modules that exist" \
  || fail "fork code imports openpilot modules that are gone:"$'\n'"$missing_mods"

for f in lfs.py tools/lfs.sh; do
  git cat-file -e "$REF:$f" 2>/dev/null && fail "upstream $f should be deleted" || pass "no $f"
done

lfs_url="$(git show "$REF:.lfsconfig" | git config -f - lfs.url)"
[[ "$lfs_url" == *gitlab.com/CHaucke89/cloudypilot-lfs* ]] && pass ".lfsconfig points at the fork's GitLab" \
  || fail ".lfsconfig lfs.url is $lfs_url"

sub_url="$(git show "$REF:.gitmodules" | git config -f - submodule.opendbc.url)"
[[ "$sub_url" == *CHaucke89/opendbc* ]] && pass "opendbc submodule URL is the fork" || fail "opendbc submodule URL is $sub_url"

unsafe="$(git grep -niE 'permalatch|perma_latch|alwaysoffdm|always_off_dm' "$REF" -- . ':!.claude' 2>/dev/null)"
[ -z "$unsafe" ] && pass "no PermaLatch / Always-Off DM on master" || fail "unsafe dev-only code:"$'\n'"$unsafe"

pin="$(git ls-tree "$REF" opendbc_repo | awk '{print $3}')"
tmp="$(mktemp -d)"
git init -q --bare "$tmp"
branches="$(git ls-remote --heads "$OPENDBC_URL" | awk '{print $2}')"
on=""
for b in $branches; do
  git -C "$tmp" fetch -q --depth 300 "$OPENDBC_URL" "$b:${b#refs/heads/}" 2>/dev/null || continue
  git -C "$tmp" merge-base --is-ancestor "$pin" "${b#refs/heads/}" 2>/dev/null && { on="${b#refs/heads/}"; break; }
done
rm -rf "$tmp"
[ -n "$on" ] && pass "opendbc_repo pin ${pin:0:8} is on CHaucke89/opendbc $on" \
  || fail "opendbc_repo pin ${pin:0:8} is on no CHaucke89/opendbc branch (push the opendbc sync first)"

new="$(comm -13 <(git lfs ls-files --long "$BASE" 2>/dev/null | awk '{print $1}' | sort -u) \
                <(git lfs ls-files --long "$REF" | awk '{print $1}' | sort -u))"
if [ -z "$new" ]; then
  pass "no new LFS objects since $BASE"
else
  objects="$(git lfs ls-files --json "$REF" | jq -c --arg n "$new" '[.files[] | select(.oid as $o | $n | split("\n") | index($o)) | {oid, size}] | unique_by(.oid)')"
  missing="$(jq -n --argjson o "$objects" '{operation: "download", transfer: ["basic"], objects: $o}' \
    | curl -fsS -X POST -H "Accept: application/vnd.git-lfs+json" -H "Content-Type: application/vnd.git-lfs+json" \
        "$GITHUB_LFS_URL/objects/batch" -d @- \
    | jq -r '.objects[] | select(.actions.download == null) | .oid')"
  if [ -z "$missing" ]; then
    pass "$(jq length <<<"$objects") new LFS objects all on GitHub LFS"
  else
    names="$(git lfs ls-files --long "$REF" | grep -F -f <(echo "$missing") | awk '{print "  " $1 "  " $3}')"
    fail "new LFS objects missing on GitHub LFS (push them):"$'\n'"$names"
  fi
fi

echo
[ "$fails" -eq 0 ] && echo "All checks passed." || echo "$fails check(s) failed."
exit $((fails > 0))
