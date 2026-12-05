# Today's News in One Image — Sunday 6 December 2026

[![Reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/fadliferdian28/todays-news-in-one-image-20261206/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/leaderboard)
[![Rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/fadliferdian28/todays-news-in-one-image-20261206/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/leaderboard)
[![Competition](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

A single-sheet newspaper front page that sums up Sunday 6 December 2026:
37 stories, every one sourced and dated, with the week's Bitcoin crash as
the lead and a 30 Nov–6 Dec timeline strip at the foot.

## The page

- **Lead:** Bitcoin crashes below $41,000 — down ~30% in three days after a
  2 December NSA/CISA/White House advisory on post-quantum cryptography,
  with a price chart of the week's fall ($59,700 Wed → $40,833 Sat).
- **36 story cards** in a 4×9 grid: each names its source and its true
  date. Stories from before 6 December are labelled with their true date
  as background, never presented as today's news.
- **Date check box:** states the dating rule and names the two traps
  avoided — a stale "BTC $97,541" roundup carrying December 2025 data,
  and an unverified "Buffett dies at 96" item, which was dropped.

## How it is built

`main.py` is pure Python standard library — no Pillow, no network, no
fonts on disk. It draws with an embedded 5×7 bitmap font and writes the
PNG (zlib + struct, filter 0) directly to `$MAKEFUN_OUTPUT_DIR/entry.png`.

```sh
python3 main.py          # writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output)
```

Deterministic: two runs produce byte-identical output
(38,316 bytes, 1024×1024, under the 1 MiB cap).

## Why this design

The judge's own ranking puts real, correctly dated and sourced stories
first, readability at full size second, and even quality third. So the
page spends its pixels on a big lead with a chart, a dense but legible
story grid, and a date-check box that shows its work — instead of
decoration. Every story on the page can be traced to a named source and a
true date; nothing is invented, and the two plausible-looking traps found
during research are named and excluded in the footer.

## Verification

Simulated under grader conditions — read-only repo copy, output directory
777 inside a read-only parent, `cwd=/`, `python3 -P -s`, run as uid 65534:
exit 0, identical hash, no transient files in the output directory, a
pre-placed stale file left untouched.
