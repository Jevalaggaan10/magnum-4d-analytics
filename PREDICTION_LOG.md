# Prediction log

Ten numbers are published before each regular Da Ma Cai draw (Wed, Sat, Sun),
next to ten random numbers seeded by the draw date:
`random.Random(YYYYMMDD).sample(range(10000), 10)`.
A number scores when it matches any of the 23 prizes.

By chance alone a set of ten hits at least once in 2.27% of draws
(about 1 in 44). This file is rewritten by `python -m fourd.tracker`.

## Next: Sat 28 Nov 2026

Picks (frequency, trained on 3,674 draws through Sun 22 Nov 2026): `4169`, `7405`, `5452`, `8895`, `0329`, `0419`, `1660`, `2017`, `2057`, `8131`

Random control: `7551`, `1876`, `1563`, `0234`, `6453`, `6394`, `5896`, `8985`, `0931`, `3814`

## Tally

| Set | Draws | Draws with a hit | Rate | Expected hit draws | p-value |
|---|--:|--:|--:|--:|--:|
| Model picks | 9 | 1 | 11.1% | 0.20 | 0.19 |
| Random control | 9 | 0 | 0.0% | 0.20 | 1.00 |

Expected rate 2.27%. The p-value tests slot hits against chance (two-sided).

## Results

| Draw | Method | 1st / 2nd / 3rd | Model hits | Control hits |
|---|---|---|---|---|
| Wed 25 Nov 2026 | frequency | 1631 / 4068 / 7087 | – | – |
| Sun 22 Nov 2026 | frequency | 8012 / 9381 / 9818 | – | – |
| Sat 14 Nov 2026 | uniform | 0899 / 0514 / 0010 | – | – |
| Wed 11 Nov 2026 | uniform | 0938 / 7244 / 3962 | **0007** (Special) | – |
| Sun 08 Nov 2026 | uniform | 7663 / 4916 / 9390 | – | – |
| Sat 07 Nov 2026 | uniform | 6236 / 8906 / 0614 | – | – |
| Wed 04 Nov 2026 | consensus | 2734 / 7119 / 0579 | – | – |
| Sat 31 Oct 2026 | consensus | 5378 / 9967 / 5184 | – | – |
| Wed 28 Oct 2026 | consensus | 2694 / 6382 / 3450 | – | – |
