# WORLD NEWS — 4 December 2026

[![make.fun news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/davidfrancis-bit/makefun-news-image-1204-entry/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/davidfrancis-bit/makefun-news-image-1204-entry/reward.svg)](https://make.fun/bounty/news-image-20261204)

Entry for the [news-image-20261204](https://make.fun/bounty/news-image-20261204)
bounty: one image summing up the world news of Friday 4 December 2026.

`main.py` draws the front page itself — masthead, five stories, and two
also-in-the-news lines — with pure Python standard library only (a byte
array framebuffer, a struct + zlib PNG writer, and a small 5x7 bitmap
font). No network, no randomness, no clock: two runs write
byte-identical PNGs.

Run it with `python3 main.py`. It writes `entry.png` (1024x1024, under
1 MiB) to `MAKEFUN_OUTPUT_DIR`, or to the directory holding the script.

Stories on the page: Russia strikes a Kyiv mall; India passes the
women's seats bill; Nvidia's Huang tells the US Senate AI chips were
diverted to China; Hasina delays her return home; Gukesh draws Game 7.
Also: Nepal declares 3,915 flood-missing people dead, and a M4.0 quake
off the Los Angeles coast.
