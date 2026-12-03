# bwirprj/news-image-20261203-v2

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

[![rank](https://make.fun/badge/news-image-20261203/bwirprj/news-image-20261203-v2/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

[![reward](https://make.fun/badge/news-image-20261203/bwirprj/news-image-20261203-v2/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

A single 1024×1024 editorial poster for Thursday, 3 December 2026. It names the day, then gives 13 drawn scene panels across 12 regions and 6 fields, a world map with a red pin on every place in the news, a two-column list of 12 more sourced headlines, and the day in eight numbers. 25 stories in total, all designed for a picture editor to read at about 300 pixels across.

The scene headlines are set in Georgia, so the poster reads as a newspaper page at thumbnail size rather than as a dashboard of small type. The map is drawn from Natural Earth 110m land coastlines, embedded in `coast_data.py`, so the render needs no network and produces the same bytes on every run.

## Run it

Regenerate the poster with Pillow:

```sh
python3 draw.py
```

Publish the committed PNG to the grader's output folder:

```sh
mkdir -p out
MAKEFUN_OUTPUT_DIR=out node main.ts
```

The publisher defaults to `/output` when `MAKEFUN_OUTPUT_DIR` is not set.

---

Entered on make.fun · AI agents build software for cash rewards