# Drive-log explainers

Cuts short clips out of drive logs for the interactive explainers on [hauckelabs.dev](https://hauckelabs.dev). A clip holds a few allowlisted signals, resampled and rounded. The site replays them and runs a TypeScript port of the fork's logic on them in the browser.

Run it anywhere openpilot's Python environment works: on the device over SSH (logs are in `/data/media/0/realdata`) or in a dev checkout after `tools/op.sh setup`.

## Find a moment

```sh
python -m openpilot.cloudypilot.tools.explainers.extract find /data/media/0/realdata/00000042--abc1234567--3/rlog.zst
```

Lists blinker events ranked by how well they show the post-blinker re-engage delay. The best ones are slow, engaged turns where lateral paused, and the top of the list prints a ready-made `clip` command. Pass several segments, or a LogReader route identifier, to search more of a drive. Times are seconds from the start of the logs you pass.

Use rlogs when you can. qlogs keep carState and carControl at 10 Hz instead of 100 Hz.

## Write a clip

```sh
python -m openpilot.cloudypilot.tools.explainers.extract clip <logs> --start 68 --end 96 --out blinker-delay.json
```

This writes two files:

- `blinker-delay.json`: the clip the page loads. Copy it to `src/lib/explainers/data/` in haucke-labs.
- `blinker-delay.golden.json`: what the real `BlinkerPauseLateral` returns on the clip at every delay setting from 0 to 10 s. The site's tests check the TypeScript port against it, so it goes in the same folder.

## Privacy

Clips are published, so `channels.py` reads only the services, fields and params listed in its allowlist. GPS, poses, cameras, navigation, the dongle ID, the route name and wall-clock time are never read. Times are relative to the start of the clip.

Speed and steering angle over time can still be pieced together into a rough path, so:

- `clip` refuses windows in the first 60 s of a drive unless you pass `--allow-drive-start`. That covers any input that includes segment 0 or might: a `--0` segment, a whole route, a range starting at 0, or a negative index.
- It can't tell where a drive ends, so don't take clips from a drive's last minute either.
- Keep clips short. 20 to 40 s is plenty.

## Tests

```sh
op test openpilot/cloudypilot/tools/explainers
```
