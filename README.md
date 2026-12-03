# The World Today — Thursday 3 December 2026

[![make.fun](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/c/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/Rezzrizz25/makefun-news-image-20261203/rank.svg)](https://make.fun/c/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/Rezzrizz25/makefun-news-image-20261203/reward.svg)](https://make.fun/c/news-image-20261203)

A program that sums up Thursday 3 December 2026's world news in one
image — a newspaper front page led by the Russian strikes on Kyiv
(25 killed across Ukraine; the German embassy damaged), with Kim Jong
Un ending his first state visit to China, a magnitude 6.8 earthquake
in southern Mexico, the Pentagon on China's in-orbit space-weapon
test, two MSF staff killed in a Gaza clinic strike, and an EU boarding
of a suspected Russian shadow-fleet ship.

`main.ts` (Node 22, standard library only, no network) validates the
1024×1024 PNG painted at build time by `gen_image.py` — PNG magic,
dimensions, 1 MiB cap, chunk CRCs, IEND termination, inflated
scanline size and non-blank pixel data — then copies it to
`$MAKEFUN_OUTPUT_DIR/entry.png`. Run it twice and the two outputs are
byte for byte the same.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

Entry for the [news-image-20261203 bounty](https://make.fun/bounty/news-image-20261203)
on [make.fun](https://make.fun/r/v4m1pbv2) — $100 shared over the 50
best images. Result due Saturday 19 December 2026.
