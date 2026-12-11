# The Fridge at 3 A.M. — a secret wedding

[![Make.fun bounty](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![Rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/silver-wren-74/fridge-3am-image-entry/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![Reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/silver-wren-74/fridge-3am-image-entry/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)

One PNG, one joke: while the house sleeps, the fridge holds a wedding.
A sausage groom in a top hat and bow tie holds hands with a pickle bride
in a veil and lettuce-ruffle gown; an egg officiates from a cheese-block
podium, the milk carton cries happy tears, the cake slice scatters peas,
and the eggs watch from their carton pews. The wall clock says 3:00.

`main.py` is pure Python stdlib — a small rasterizer (rects, ellipses,
polygons, thick lines, arcs) plus a hand-written PNG encoder. It renders
at 2048×2048 and box-downsamples to a 1024×1024 `/output/entry.png`
(~60 KB, under the 1 MiB gate) in about 13 seconds, no network, no assets.

Run it:

```bash
python3 main.py   # writes /output/entry.png
```
