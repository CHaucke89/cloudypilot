---
name: sync-upstream
description: Sync cloudypilot and its opendbc fork with sunnypilot's hkg-angle-steering-2025 branch, as real merges, keeping the fork's LFS, workflows and safe master. Use whenever asked to sync, merge or catch up with upstream or sunnypilot, pull in new upstream changes, bump to the latest sunnypilot, or check how far behind upstream the fork is, even if "sync" isn't said.
---

# Sync cloudypilot with upstream

cloudypilot (`CHaucke89/cloudypilot`) and its opendbc submodule (`CHaucke89/opendbc`) both
track sunnypilot's **`hkg-angle-steering-2025`** branch, not `master`. That branch carries
the HKG angle-steering work the fork builds on, and sunnypilot merges its own `master` into
it every few days, so it already holds everything `master` has.

| Repo | Fork | Upstream |
|---|---|---|
| cloudypilot | `CHaucke89/cloudypilot` `master` | `sunnypilot/sunnypilot` `hkg-angle-steering-2025` |
| opendbc | `CHaucke89/opendbc` `master` | `sunnypilot/opendbc` `hkg-angle-steering-2025` |

Each sync is a **real merge commit** of the upstream branch into the fork's `master`, opendbc
first. Squashing or rebasing loses the merge base, so the next sync re-fights every old
conflict; that happened with the squashed syncs before Oct 2026.

## 0. Scope the sync before touching anything

```bash
git remote add upstream https://github.com/sunnypilot/sunnypilot.git 2>/dev/null
git fetch --depth 400 origin master
git fetch --depth 400 upstream hkg-angle-steering-2025
git merge-base origin/master upstream/hkg-angle-steering-2025   # empty = fetch deeper
git log --oneline origin/master..upstream/hkg-angle-steering-2025 | wc -l
git merge-tree --write-tree --name-only origin/master upstream/hkg-angle-steering-2025 | sed -n '2,/^$/p'
```

Cloud clones are shallow. Fetch with a bounded `--depth` (400, then 1000) until the merge base
shows; `--unshallow` can pull gigabytes. `merge-tree` previews the conflicting paths
without a checkout. Do the same in opendbc against `https://github.com/sunnypilot/opendbc.git`.

If the person only asked how far behind the fork is, stop here and report the commit counts,
the notable upstream changes (`git log --first-parent`) and the expected conflicts.

## 1. opendbc first

cloudypilot pins `opendbc_repo` to a commit, so the opendbc merge has to exist before the
cloudypilot merge can point at it.

```bash
git clone https://github.com/CHaucke89/opendbc /workspace/opendbc   # or opendbc_repo after `git submodule update --init opendbc_repo`
cd /workspace/opendbc
git remote add upstream https://github.com/sunnypilot/opendbc.git
git fetch --depth 400 upstream hkg-angle-steering-2025
git switch -c sync-$(date +%Y%m%d) origin/master
git merge --no-ff --no-commit upstream/hkg-angle-steering-2025
# resolve, then:
git commit -m "Merge remote-tracking branch 'upstream/hkg-angle-steering-2025'" --trailer "Assisted-by: Claude"
```

Conflict rules for opendbc:
- **Keep the fork's Hyundai tuning** in `opendbc/car/hyundai/` (carcontroller torque reduction
  gain, angle filter time constants, EV9 as baseline model). These are deliberate.
- The fork raises ISO lateral accel/jerk limits on purpose, so ~19 Hyundai angle tests and the
  BYD jerk test fail by design. Don't "fix" them by lowering the limits; report them as expected.
- Everything else: take upstream.

## 2. cloudypilot merge

```bash
git switch -c sync-$(date +%Y%m%d) origin/master
git merge --no-ff --no-commit upstream/hkg-angle-steering-2025
```

`--no-commit` holds the merge open even when nothing conflicts, so the opendbc pin below lands
in the merge commit itself rather than in a separate bump.

Conflicts are the easy part: git stops and shows them. The breakage that reached master in past
syncs came from **clean** merges, where upstream deleted or moved something fork code still
uses and git took the change silently (`manage-powersave.py`, the mock actions,
`shader_polygon`, `pyray`). So after resolving the conflicts, list what upstream removed or
renamed since the last sync and look for fork references to each:

```bash
git diff --name-status -M HEAD...MERGE_HEAD | grep -E '^(D|R)'   # MERGE_HEAD is upstream while the merge is open
git grep -n '<old name>' -- openpilot/cloudypilot '*/cloudypilot/*' .github scripts tools
```

Conflict rules, each from a past sync that went wrong:
- **Fork code lives in `openpilot/cloudypilot/`** and is hooked into stock files at small touch
  points. When a stock file conflicts, take upstream's version and re-apply only the fork's
  hook. Read `git log -p origin/master -- <file>` for the fork's side if unsure what it added.
- **LFS stays Git LFS on GitLab.** Keep the fork's `.lfsconfig`, `tools/lfs_pull.sh`,
  `tools/lfs_sync_gitlab.sh`, `op.sh` setup, and the LFS bits of `tests.yaml` and
  `pyproject.toml` (`comma-deps-git-lfs`, no `hf-xet`). Delete upstream's `lfs.py` and
  `tools/lfs.sh` (a Hugging Face bucket client); `updated.py` falls back to `git lfs pull`.
- **Workflows:** keep `tests.yaml`, `cereal_validation.yaml`, `test_models.yml`,
  `claude.yaml`, `claude-review.yaml` and every `cloudypilot-*.yaml`. Delete every other
  workflow that comes in (release, docs, stale, jenkins, lfs-maintenance, sunnypilot-build-*,
  ...): they would run on the fork's runners or fail without secrets. **Actions are different:**
  keep any action folder a kept workflow `uses:` (`wait-for-action`, `download-hf-model`, and
  `setup-amd-mock` / `setup-qcom-mock`, which `cloudypilot-build-model.yaml` and
  `test_models.yml` pick up from upstream). The Dec 2026 sync deleted the two mocks and left
  both workflows broken.
- **Keep `scripts/manage-powersave.py`** even if upstream deletes it: the prebuilt device job
  calls it, and losing it killed the build with exit 127 after the Dec 2026 sync.
- **`scripts/lint/check_dependencies.py`** keeps the raised limits for flask / flask-sock
  (Remote UI).
- **`.gitmodules`:** `opendbc_repo` keeps the `CHaucke89/opendbc` URL. Other submodules take
  upstream's URL and pin.
- **Safe master:** `master` must hold no PermaLatch or Always-Off DM code (comma treats them as
  unsafe; they live only on Chris's dev branch, which he rebuilds himself as master plus one
  re-add commit). If upstream touches code those features hooked into, resolve for master
  only and leave dev alone.

Then pin opendbc to the opendbc sync branch head and commit the merge. Give the subject
explicitly: on a branch other than master, git's default adds " into sync-YYYYMMDD".

```bash
git submodule update --init opendbc_repo
git -C opendbc_repo fetch origin sync-YYYYMMDD && git -C opendbc_repo checkout FETCH_HEAD
git add opendbc_repo
git commit -m "Merge remote-tracking branch 'upstream/hkg-angle-steering-2025'" --trailer "Assisted-by: Claude"
```

## 3. Fix what the merge breaks

Upstream refactors often leave fork code calling APIs that moved (Dec 2026: `pyray` →
`raylib_nb`). Put those fixes in **separate commits after the merge commit**, not inside it,
so the merge stays a faithful record of conflict resolution and the fixes are reviewable.

```bash
tools/op.sh setup && source .venv/bin/activate
tools/op.sh build
RAYLIB_BACKEND=headless tools/test_runner.py openpilot/selfdrive/ui openpilot/cloudypilot
scripts/lint/lint.sh   # ty and ruff catch fork code using renamed or banned APIs
```

If the person said to skip the build and tests, still run `ruff check .` (`uvx ruff check .` without
a venv; no build needed):
upstream's banned-API list flags fork code left on a replaced library.

If the merge touched the UI, also drive it with the `run-cloudypilot` skill (home, settings,
Remote UI) and look at the screenshots. `tests.yaml` is the reference for exact CI commands.

## 4. Check the invariants

```bash
.claude/skills/sync-upstream/check_sync.sh [BASE] [REF]   # defaults: REF=HEAD, BASE=REF^1 for a merge
```

It checks conflict markers, the workflow set, that every action and script the workflows call
exists, that fork Python imports only `openpilot` modules that exist, the LFS setup,
`manage-powersave.py`, safe master, that `opendbc_repo` is pinned to a commit on
`CHaucke89/opendbc`, and that every LFS object the branch adds exists on GitHub LFS. Fix every
FAIL before pushing. It only knows the failures seen so far, so a clean run is the minimum, not
a sign-off: the deletion review in step 2 still matters.

The same applies when asked to review a merge someone else made: run the checker, then do the
deletion review against the merge's second parent.

**Missing LFS objects:** new upstream models are on sunnypilot's stores, not the fork's.
Fetch each from sunnypilot's Hugging Face bucket
(`curl -fL https://huggingface.co/buckets/sunnypilot/sunnypilot-lfs/resolve/sha256/<oid>`, no auth;
check the sha256 and put it at `.git/lfs/objects/<oid[0:2]>/<oid[2:4]>/<oid>`), which has had every
object so far. sunnypilot's GitLab store often 404s. Then push to GitHub LFS:

```bash
git -c lfs.url=https://github.com/CHaucke89/cloudypilot.git/info/lfs lfs push --object-id origin <oid>...
```

Pushes straight to GitLab get 403; the `cloudypilot-gitlab-lfs-sync` workflow copies from
GitHub to GitLab on every branch push. A pointer whose object is on no server breaks device
updates (`git reset --hard` fails on smudge) and the stripped release build.

## 5. Push and open the PRs

Push with `--recurse-submodules=no` (the local config has `push.recurseSubmodules=on-demand`).
Open draft PRs against each fork's `master`, opendbc first, as Chris (not as claude[bot]).

Commits end with `Assisted-by: Claude` and nothing else. PR bodies carry no attribution
lines, session links or "Generated with" footers; re-read the body after creating it, since
some tools append one.

PR body, concise, in this shape:

```markdown
Merges `sunnypilot/sunnypilot:hkg-angle-steering-2025` into `master` with a merge commit, and pins `opendbc_repo` to CHaucke89/opendbc#N (land that one first).

## Merge
- <each non-obvious conflict decision, one line>
- Dropped the sunnypilot-only workflows that came in (<names>).

## Fixes after the merge
- <one line per follow-up commit>

## Heads-up
- <only things a driver or Chris will notice: AGNOS update, training guide re-prompt, new toggles>

## Validation
- <commands run and results, including the expected opendbc test failures>
```

## 6. Landing (Chris does this)

Tell Chris the PRs must land **without squash or rebase**: fast-forward `master` to the PR head
(how the Dec 2026 sync landed) or use "Create a merge commit". opendbc lands first.

After landing, watch the `cloudypilot-gitlab-lfs-sync` and `cloudypilot-build-prebuilt` runs on
`master`; they are where a missed LFS object or a deleted fork script shows up. Chris then
rebases his dev branch onto the new `master` himself.

If this sync hit a new gotcha, add it to the conflict rules above so the next one doesn't.
