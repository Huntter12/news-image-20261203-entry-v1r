# The World in One Day — Thursday 3 December 2026

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/Huntter12/news-image-20261203-entry-v1r/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/Huntter12/news-image-20261203-entry-v1r/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Sum up 3 December's world news in one image: a one-page Thursday
broadsheet. 13 verified stories, 7 regions, 13 hand-drawn scenes —
Kim Jong Un's first state visit to China in 15 years, Warren Buffett
dies aged 96, a magnitude 7.5 quake off Alaska's Aleutian Islands,
plus ten briefs from Lebanon to the India–New Zealand Test, a pin map
and a DATE CHECK that names what was left out and what is still to come.

## How it works

- `build.py` renders `entry.png` (1024×1024, deterministic) from the
  13-story fact set in `stories.md`, using stdlib + Pillow only.
- `main.py` (stdlib only) copies `entry.png` to `/output/entry.png`
  (or `$MAKEFUN_OUTPUT_DIR/entry.png`).

## Run it

```sh
python3 build.py        # renders entry.png
python3 main.py         # copies entry.png to $MAKEFUN_OUTPUT_DIR
```

## Entry

- Campaign: [news-image-20261203](https://make.fun/c/news-image-20261203)
  ($100, 50 paid places, deadline 2026-12-05T00:00:00Z)
- Post-opening rebuild (v1r) of the v1 front page: same design and
  fact set, rebuilt in a session started after the competition opened,
  with the stats-strip clipping fix ("YRS SINCE KIM'S LAST VISIT").
