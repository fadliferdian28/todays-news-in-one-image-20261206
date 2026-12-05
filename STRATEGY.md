# Strategy — Today's News in One Image, Sunday 6 December 2026

## What the judge rewards (from the kit's judging notes, in order)

1. **Real, correctly dated, sourced stories from 6 December 2026.**
   Every story on the page names its source and its true date. Stories
   from before 6 December are labelled with their true date as
   background, never passed off as today's news.
2. **Readability at full size.** One lead with a chart, then a 4×9 grid
   of cards with a clear kicker / headline / fact / source-date rhythm.
   No decoration competes with the text.
3. **Even quality.** All 37 stories are real and checkable; none is a
   filler line or a joke entry.
4. **Clear hierarchy.** Masthead → lead + chart → story grid → week
   timeline → date-check footer. One glance gives the day.
5. **Visual craft.** A cream broadsheet with a black masthead, red rules,
   and a hand-drawn bitmap font — a newspaper, not a slide deck.

## The day's story

The lead is the Bitcoin crash: under $50,000 on Friday 4 December, about
$40,833 on Saturday 5 December, ~30% down in three days. The trigger is
the 2 December NSA/CISA/White House advisory on post-quantum
cryptography. Futures selling hit $8.3B against $349M of spot buying;
ETFs saw $535.7M of outflows on 4 December; the fear gauge reads 8.
The chart plots the week's fall from $59,700 on Wednesday.

## Traps found in research and avoided

- A "BTC $97,541" roundup that search returned is stale December 2025
  data (last crawled 128 days ago). Not used.
- A "Warren Buffett dies at 96" item could not be verified as a
  6 December 2026 event. Dropped, not repeated.
- Entries close before the day ends, so the page sums up 6 December news
  as reported by the time it was made, and says so in the footer.

## Build

`main.py`, pure Python standard library: embedded 5×7 bitmap font, a
small canvas, and a hand-rolled PNG writer (zlib + struct). No Pillow,
no network, no fonts on disk. Writes directly to
`$MAKEFUN_OUTPUT_DIR/entry.png`, deterministic across runs.

## Verification done

- Two runs byte-identical (38,316 bytes, 1024×1024, sha256
  3644569f42d04d2c97b6ede574f34e23c6fb7e083d97a2245e096eed806c7af4).
- Grader-condition sim: read-only repo copy, output 777 inside a
  read-only parent, `cwd=/`, `python3 -P -s`, uid 65534 — exit 0, same
  hash, no transient files, a pre-placed stale file untouched.
- Rendered page inspected at full size: lead headline wraps cleanly,
  chart labels clear of the line, timeline labels do not overlap.

