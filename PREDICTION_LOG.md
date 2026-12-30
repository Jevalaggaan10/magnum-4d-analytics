# Prediction log

Ten numbers are published before each regular Da Ma Cai draw (Wed, Sat, Sun),
next to ten random numbers seeded by the draw date:
`random.Random(YYYYMMDD).sample(range(10000), 10)`.
A number scores when it matches any of the 23 prizes.

By chance alone a set of ten hits at least once in 2.27% of draws
(about 1 in 44). This file is rewritten by `python -m fourd.tracker`.

## Next: Sat 02 Jan 2027

Picks (recent, trained on 3,691 draws through Wed 30 Dec 2026): `2016`, `0035`, `0466`, `0514`, `0579`, `0756`, `1142`, `1240`, `1349`, `1460`

Random control: `3799`, `0861`, `2417`, `1609`, `5748`, `8903`, `9987`, `8142`, `4764`, `5179`

Close matches per method since 2018, most first: recent 1,249, digits 1,235, frequency 1,231, cold 1,203, overdue 1,180. The leader makes the picks.

## Tally

| Set | Draws | Draws with a hit | Rate | Expected hit draws | Close matches | Expected close | Evidence |
|---|--:|--:|--:|--:|--:|--:|--:|
| Model: recent | 2 | 0 | 0.0% | 0.05 | 1 | 2 | 0.96 |
| Model: frequency | 15 | 1 | 6.7% | 0.34 | 10 | 13 | 1.33 |
| Model: uniform | 4 | 1 | 25.0% | 0.09 | 13 | 3 | 1.75 |
| Model: consensus | 3 | 0 | 0.0% | 0.07 | 1 | 3 | 0.94 |
| Random control | 24 | 0 | 0.0% | 0.55 | 22 | 20 | 0.63 |

A close match has at least three of the four digits in the right place.
Expected rate 2.27%. Evidence near or below 1 means no sign of an edge; above 20 would
be worth a look. `uniform` was a placeholder that always published 0000 to 0009.

## Results

| Draw | Method | 1st / 2nd / 3rd | Model hits | Control hits |
|---|---|---|---|---|
| Wed 30 Dec 2026 | recent | 2246 / 4803 / 4772 | – | – |
| Sun 27 Dec 2026 | recent | 2783 / 3195 / 5231 | – | – |
| Sat 26 Dec 2026 | frequency | 1790 / 6957 / 7002 | **8895** (Consolation) | – |
| Wed 23 Dec 2026 | frequency | 7268 / 1687 / 9028 | – | – |
| Sun 20 Dec 2026 | frequency | 1729 / 2408 / 8813 | – | – |
| Sat 19 Dec 2026 | frequency | 8767 / 5269 / 5272 | – | – |
| Wed 16 Dec 2026 | frequency | 9170 / 3354 / 1428 | – | – |
| Sun 13 Dec 2026 | frequency | 3573 / 8470 / 9633 | – | – |
| Sat 12 Dec 2026 | frequency | 5850 / 7192 / 5464 | – | – |
| Wed 09 Dec 2026 | frequency | 2857 / 9069 / 2511 | – | – |
| Sun 06 Dec 2026 | frequency | 8985 / 0756 / 7581 | – | – |
| Sat 05 Dec 2026 | frequency | 9553 / 6908 / 7624 | – | – |
| Wed 02 Dec 2026 | frequency | 7392 / 3250 / 4070 | – | – |
| Sun 29 Nov 2026 | frequency | 6780 / 7155 / 4596 | – | – |
| Sat 28 Nov 2026 | frequency | 9934 / 9675 / 2140 | – | – |
| Wed 25 Nov 2026 | frequency | 1631 / 4068 / 7087 | – | – |
| Sun 22 Nov 2026 | frequency | 8012 / 9381 / 9818 | – | – |
| Sat 14 Nov 2026 | uniform | 0899 / 0514 / 0010 | – | – |
| Wed 11 Nov 2026 | uniform | 0938 / 7244 / 3962 | **0007** (Special) | – |
| Sun 08 Nov 2026 | uniform | 7663 / 4916 / 9390 | – | – |
| Sat 07 Nov 2026 | uniform | 6236 / 8906 / 0614 | – | – |
| Wed 04 Nov 2026 | consensus | 2734 / 7119 / 0579 | – | – |
| Sat 31 Oct 2026 | consensus | 5378 / 9967 / 5184 | – | – |
| Wed 28 Oct 2026 | consensus | 2694 / 6382 / 3450 | – | – |

## Predicted vs actual

Each pick next to the winning number it came closest to. Matching two digits is normal:
every pick is compared with 23 numbers.

<details>
<summary>Wed 30 Dec 2026: best match 2 of 4 digits</summary>

| Pick | Closest winning number | Prize | Digits in place |
|---|---|---|--:|
| 2016 | 2246 | 1st | 2 |
| 0035 | 0097 | Consolation | 2 |
| 0466 | 0860 | Special | 2 |
| 0514 | 4814 | Consolation | 2 |
| 0756 | 2246 | 1st | 1 |
| 1142 | 6122 | Consolation | 2 |
| 1240 | 2246 | 1st | 2 |
| 1349 | 1338 | Special | 2 |
| 1460 | 0860 | Special | 2 |
| 1710 | 4772 | 3rd | 1 |

All winning numbers: 2246 4803 4772 4012 9396 6582 6495 2153 6048 1338 9198 4251 0860 0309 0097 6212 6122 2047 7070 4814 6573 0933 1972

</details>

<details>
<summary>Sun 27 Dec 2026: best match 3 of 4 digits</summary>

| Pick | Closest winning number | Prize | Digits in place |
|---|---|---|--:|
| 2016 | 2783 | 1st | 1 |
| 0035 | 4235 | Special | 2 |
| 0270 | 4272 | Consolation | 2 |
| 0466 | 4414 | Special | 1 |
| 0514 | 4414 | Special | 2 |
| 0756 | 2783 | 1st | 1 |
| 1240 | 1142 | Special | 2 |
| 1349 | 2349 | Special | 3 |
| 1460 | 5430 | Special | 2 |
| 1710 | 1791 | Special | 2 |

All winning numbers: 2783 3195 5231 2349 5071 4414 1791 5430 9624 1142 4235 3576 3594 8139 5877 1696 4272 7763 6242 1139 4075 3226 2353

</details>

<details>
<summary>Sat 26 Dec 2026: best match 4 of 4 digits</summary>

| Pick | Closest winning number | Prize | Digits in place |
|---|---|---|--:|
| 4169 | 7168 | Special | 2 |
| 7405 | 7002 | 3rd | 2 |
| 5452 | 6957 | 2nd | 1 |
| 8895 | 8895 | Consolation | 4 |
| 0329 | 4388 | Special | 1 |
| 0419 | 0214 | Consolation | 2 |
| 1660 | 1790 | 1st | 2 |
| 1729 | 1790 | 1st | 2 |
| 2017 | 2019 | Consolation | 3 |
| 2057 | 6957 | 2nd | 2 |

All winning numbers: 1790 6957 7002 7168 1941 4388 7032 5311 9396 9108 2240 6076 5000 6081 0214 8895 4213 2061 0200 2019 4701 9184 8740

</details>

<details>
<summary>Wed 23 Dec 2026: best match 3 of 4 digits</summary>

| Pick | Closest winning number | Prize | Digits in place |
|---|---|---|--:|
| 4169 | 4099 | Consolation | 2 |
| 7405 | 7461 | Special | 2 |
| 5452 | 3852 | Special | 2 |
| 8895 | 9545 | Special | 1 |
| 0329 | 0229 | Consolation | 3 |
| 0419 | 8412 | Special | 2 |
| 1660 | 1687 | 2nd | 2 |
| 1729 | 0229 | Consolation | 2 |
| 2017 | 2001 | Consolation | 2 |
| 2057 | 2001 | Consolation | 2 |

All winning numbers: 7268 1687 9028 9545 7461 7994 0597 4654 6830 3852 3333 8412 4797 5000 6949 2925 4099 8304 3554 2001 0229 8682 7691

</details>

<details>
<summary>Sun 20 Dec 2026: best match 3 of 4 digits</summary>

| Pick | Closest winning number | Prize | Digits in place |
|---|---|---|--:|
| 4169 | 1729 | 1st | 1 |
| 7405 | 2408 | 2nd | 2 |
| 5452 | 2408 | 2nd | 1 |
| 8895 | 8813 | 3rd | 2 |
| 0329 | 1729 | 1st | 2 |
| 0419 | 1729 | 1st | 1 |
| 1660 | 1210 | Consolation | 2 |
| 2017 | 2016 | Consolation | 3 |
| 2057 | 2016 | Consolation | 2 |
| 8131 | 9151 | Special | 2 |

All winning numbers: 1729 2408 8813 6344 0528 9151 3806 9022 7314 9850 8724 4488 2975 2016 5286 1035 2863 2908 1075 8345 0781 9137 1210

</details>

<details>
<summary>Sat 19 Dec 2026: best match 2 of 4 digits</summary>

| Pick | Closest winning number | Prize | Digits in place |
|---|---|---|--:|
| 4169 | 5269 | 2nd | 2 |
| 7405 | 6425 | Consolation | 2 |
| 5452 | 5272 | 3rd | 2 |
| 8895 | 8767 | 1st | 1 |
| 0329 | 0720 | Consolation | 2 |
| 0419 | 0432 | Consolation | 2 |
| 1660 | 8767 | 1st | 1 |
| 2017 | 8767 | 1st | 1 |
| 2057 | 3457 | Special | 2 |
| 8131 | 8767 | 1st | 1 |

All winning numbers: 8767 5269 5272 6338 6555 2290 3230 6862 8914 0943 0834 3457 2261 0432 9115 0720 0540 1456 6606 3213 6425 5609 5779

</details>

<details>
<summary>Wed 16 Dec 2026: best match 3 of 4 digits</summary>

| Pick | Closest winning number | Prize | Digits in place |
|---|---|---|--:|
| 4169 | 9170 | 1st | 1 |
| 7405 | 1428 | 3rd | 1 |
| 5452 | 3354 | 2nd | 1 |
| 8895 | 8298 | Consolation | 2 |
| 0329 | 3354 | 2nd | 1 |
| 0419 | 6919 | Consolation | 2 |
| 1660 | 1630 | Consolation | 3 |
| 2017 | 2207 | Special | 2 |
| 2057 | 2207 | Special | 2 |
| 8131 | 9170 | 1st | 1 |

All winning numbers: 9170 3354 1428 3283 6636 1628 7599 5697 1251 6587 7284 6506 2207 5838 9806 1027 6924 8298 6221 1630 6919 5298 0713

</details>

<details>
<summary>Sun 13 Dec 2026: best match 3 of 4 digits</summary>

| Pick | Closest winning number | Prize | Digits in place |
|---|---|---|--:|
| 4169 | 8139 | Special | 2 |
| 7405 | 1305 | Special | 2 |
| 5452 | 4442 | Consolation | 2 |
| 8895 | 8497 | Special | 2 |
| 0329 | 8139 | Special | 1 |
| 0419 | 4416 | Consolation | 2 |
| 1660 | 1340 | Consolation | 2 |
| 2017 | 2071 | Special | 2 |
| 2057 | 2071 | Special | 2 |
| 8131 | 8139 | Special | 3 |

All winning numbers: 3573 8470 9633 2071 4884 8702 8658 7790 8139 6704 1305 2211 8497 7955 2839 1340 4442 6122 7000 1197 1805 4416 7858

</details>

<details>
<summary>Sat 12 Dec 2026: best match 2 of 4 digits</summary>

| Pick | Closest winning number | Prize | Digits in place |
|---|---|---|--:|
| 4169 | 8869 | Consolation | 2 |
| 7405 | 6406 | Consolation | 2 |
| 5452 | 5850 | 1st | 2 |
| 8895 | 2896 | Special | 2 |
| 0329 | 0157 | Special | 1 |
| 0419 | 5464 | 3rd | 1 |
| 1660 | 8664 | Special | 2 |
| 2017 | 0157 | Special | 1 |
| 2057 | 0157 | Special | 2 |
| 8131 | 7192 | 2nd | 1 |

All winning numbers: 5850 7192 5464 3703 0157 6056 3978 2896 9994 8664 2880 6508 9738 8869 4256 2733 6406 8772 9707 6728 8387 2881 9155

</details>

<details>
<summary>Wed 09 Dec 2026: best match 3 of 4 digits</summary>

| Pick | Closest winning number | Prize | Digits in place |
|---|---|---|--:|
| 4169 | 9069 | 2nd | 2 |
| 7405 | 7208 | Consolation | 2 |
| 5452 | 2857 | 1st | 1 |
| 8895 | 8397 | Consolation | 2 |
| 0329 | 9069 | 2nd | 1 |
| 0419 | 9069 | 2nd | 1 |
| 1660 | 1269 | Consolation | 2 |
| 2017 | 2857 | 1st | 2 |
| 2057 | 2857 | 1st | 3 |
| 8131 | 8537 | Consolation | 2 |

All winning numbers: 2857 9069 2511 2869 1021 2901 5086 5213 6343 8944 2968 5869 2851 7823 8537 0154 7208 8758 8397 0035 2476 1269 3783

</details>

<details>
<summary>Sun 06 Dec 2026: best match 3 of 4 digits</summary>

| Pick | Closest winning number | Prize | Digits in place |
|---|---|---|--:|
| 4169 | 1178 | Special | 1 |
| 7405 | 7468 | Consolation | 2 |
| 5452 | 5752 | Consolation | 3 |
| 8895 | 8985 | 1st | 2 |
| 0329 | 0756 | 2nd | 1 |
| 0419 | 0446 | Special | 2 |
| 1660 | 1178 | Special | 1 |
| 2017 | 2115 | Consolation | 2 |
| 2057 | 5557 | Special | 2 |
| 8131 | 8985 | 1st | 1 |

All winning numbers: 8985 0756 7581 3304 1178 0446 9335 1413 5557 1221 4211 7347 1341 1834 9791 5009 2115 1142 3447 5752 2758 9684 7468

</details>

<details>
<summary>Sat 05 Dec 2026: best match 3 of 4 digits</summary>

| Pick | Closest winning number | Prize | Digits in place |
|---|---|---|--:|
| 4169 | 0060 | Special | 1 |
| 7405 | 3485 | Special | 2 |
| 5452 | 9456 | Special | 2 |
| 8895 | 3485 | Special | 1 |
| 0329 | 1349 | Consolation | 2 |
| 0419 | 0217 | Special | 2 |
| 1660 | 0060 | Special | 2 |
| 2017 | 0217 | Special | 2 |
| 2057 | 9553 | 1st | 1 |
| 8131 | 9131 | Special | 3 |

All winning numbers: 9553 6908 7624 0060 6574 3485 3277 9131 9456 0217 7758 8061 4680 7519 8530 1349 7560 6559 1286 0238 5702 0042 0466

</details>

<details>
<summary>Wed 02 Dec 2026: best match 2 of 4 digits</summary>

| Pick | Closest winning number | Prize | Digits in place |
|---|---|---|--:|
| 4169 | 4070 | 3rd | 1 |
| 7405 | 7107 | Consolation | 2 |
| 5452 | 5410 | Consolation | 2 |
| 8895 | 7392 | 1st | 1 |
| 0329 | 6389 | Special | 2 |
| 0419 | 2479 | Special | 2 |
| 1660 | 1930 | Special | 2 |
| 2017 | 0011 | Consolation | 2 |
| 2057 | 3250 | 2nd | 1 |
| 8131 | 8933 | Special | 2 |

All winning numbers: 7392 3250 4070 2479 3700 6389 4583 1493 8933 4873 1930 7743 4507 5410 5308 7521 8239 7324 9427 2233 0011 0016 7107

</details>

<details>
<summary>Sun 29 Nov 2026: best match 2 of 4 digits</summary>

| Pick | Closest winning number | Prize | Digits in place |
|---|---|---|--:|
| 4169 | 1165 | Special | 2 |
| 7405 | 7155 | 2nd | 2 |
| 5452 | 7155 | 2nd | 1 |
| 8895 | 8415 | Special | 2 |
| 0329 | 3327 | Special | 2 |
| 0419 | 8415 | Special | 2 |
| 1660 | 1165 | Special | 2 |
| 2017 | 2337 | Consolation | 2 |
| 2057 | 2337 | Consolation | 2 |
| 8131 | 7155 | 2nd | 1 |

All winning numbers: 6780 7155 4596 3327 5909 2583 1165 1836 9593 6872 8415 1754 8710 2337 4481 4687 7530 2085 1928 4917 2870 6910 9394

</details>

<details>
<summary>Sat 28 Nov 2026: best match 3 of 4 digits</summary>

| Pick | Closest winning number | Prize | Digits in place |
|---|---|---|--:|
| 4169 | 7109 | Special | 2 |
| 7405 | 7109 | Special | 2 |
| 5452 | 2155 | Special | 1 |
| 8895 | 9675 | 2nd | 1 |
| 0329 | 8527 | Special | 1 |
| 0419 | 8119 | Special | 2 |
| 1660 | 9675 | 2nd | 1 |
| 2017 | 2016 | Consolation | 3 |
| 2057 | 2155 | Special | 2 |
| 8131 | 8119 | Special | 2 |

All winning numbers: 9934 9675 2140 8527 2155 5333 4928 4814 5780 2540 7109 0653 8119 4755 7186 2016 5508 7904 6723 7049 9919 2108 5686

</details>

<details>
<summary>Wed 25 Nov 2026: best match 2 of 4 digits</summary>

| Pick | Closest winning number | Prize | Digits in place |
|---|---|---|--:|
| 4169 | 4068 | 2nd | 2 |
| 7405 | 7087 | 3rd | 1 |
| 5452 | 5416 | Special | 2 |
| 8895 | 0675 | Consolation | 1 |
| 0329 | 9323 | Special | 2 |
| 0419 | 5416 | Special | 2 |
| 1660 | 1631 | 1st | 2 |
| 2017 | 7087 | 3rd | 2 |
| 2057 | 7087 | 3rd | 2 |
| 8131 | 1631 | 1st | 2 |

All winning numbers: 1631 4068 7087 9212 9430 5416 3713 3218 9381 9323 6234 3934 5712 4638 0675 2720 4288 7053 6682 7983 4337 7154 2008

</details>

<details>
<summary>Sun 22 Nov 2026: best match 2 of 4 digits</summary>

| Pick | Closest winning number | Prize | Digits in place |
|---|---|---|--:|
| 4169 | 4154 | Special | 2 |
| 7405 | 7801 | Consolation | 2 |
| 5452 | 8012 | 1st | 1 |
| 8895 | 8012 | 1st | 1 |
| 0329 | 9529 | Consolation | 2 |
| 0419 | 8219 | Consolation | 2 |
| 1660 | 0680 | Special | 2 |
| 2017 | 8012 | 1st | 2 |
| 2057 | 8012 | 1st | 1 |
| 8131 | 0631 | Special | 2 |

All winning numbers: 8012 9381 9818 0631 1958 7310 4154 9918 8471 3242 0680 8016 9210 4441 8219 7732 7801 4564 3937 0035 5109 0270 9529

</details>

<details>
<summary>Sat 14 Nov 2026: best match 3 of 4 digits</summary>

| Pick | Closest winning number | Prize | Digits in place |
|---|---|---|--:|
| 0000 | 0010 | 3rd | 3 |
| 0001 | 0010 | 3rd | 2 |
| 0002 | 0010 | 3rd | 2 |
| 0003 | 0010 | 3rd | 2 |
| 0004 | 0514 | 2nd | 2 |
| 0005 | 0010 | 3rd | 2 |
| 0006 | 0010 | 3rd | 2 |
| 0007 | 0010 | 3rd | 2 |
| 0008 | 0010 | 3rd | 2 |
| 0009 | 0899 | 1st | 2 |

All winning numbers: 0899 0514 0010 7285 2168 3646 1291 7594 8719 9353 2718 6196 5978 6721 1406 5213 0243 1040 5789 7819 3920 6396 5435

</details>

<details>
<summary>Wed 11 Nov 2026: best match 4 of 4 digits</summary>

| Pick | Closest winning number | Prize | Digits in place |
|---|---|---|--:|
| 0000 | 0007 | Special | 3 |
| 0001 | 0007 | Special | 3 |
| 0002 | 0007 | Special | 3 |
| 0003 | 0007 | Special | 3 |
| 0004 | 0007 | Special | 3 |
| 0005 | 0007 | Special | 3 |
| 0006 | 0007 | Special | 3 |
| 0007 | 0007 | Special | 4 |
| 0008 | 0007 | Special | 3 |
| 0009 | 0007 | Special | 3 |

All winning numbers: 0938 7244 3962 1416 3672 1573 3893 6645 7881 0007 1565 6569 2732 1795 7804 6454 7633 9321 1731 8072 0241 7122 6978

</details>

<details>
<summary>Sun 08 Nov 2026: best match 2 of 4 digits</summary>

| Pick | Closest winning number | Prize | Digits in place |
|---|---|---|--:|
| 0000 | 6800 | Special | 2 |
| 0001 | 5052 | Special | 1 |
| 0002 | 5052 | Special | 2 |
| 0003 | 7663 | 1st | 1 |
| 0004 | 5052 | Special | 1 |
| 0005 | 6705 | Special | 2 |
| 0006 | 0636 | Special | 2 |
| 0007 | 5047 | Consolation | 2 |
| 0008 | 5052 | Special | 1 |
| 0009 | 5052 | Special | 1 |

All winning numbers: 7663 4916 9390 5052 3414 8221 6705 0636 7562 2352 6800 1349 4855 5693 5047 6563 1780 0466 2185 9328 3748 9487 7400

</details>

<details>
<summary>Sat 07 Nov 2026: best match 3 of 4 digits</summary>

| Pick | Closest winning number | Prize | Digits in place |
|---|---|---|--:|
| 0000 | 0606 | Special | 2 |
| 0001 | 1501 | Special | 2 |
| 0002 | 0606 | Special | 2 |
| 0003 | 0203 | Consolation | 3 |
| 0004 | 0614 | 3rd | 2 |
| 0005 | 0606 | Special | 2 |
| 0006 | 0606 | Special | 3 |
| 0007 | 0606 | Special | 2 |
| 0008 | 0606 | Special | 2 |
| 0009 | 0606 | Special | 2 |

All winning numbers: 6236 8906 0614 4680 1501 8748 7184 0606 2310 9771 3973 0635 7223 0749 5683 2950 2932 6964 6310 0203 4265 8458 4120

</details>

<details>
<summary>Wed 04 Nov 2026: best match 3 of 4 digits</summary>

| Pick | Closest winning number | Prize | Digits in place |
|---|---|---|--:|
| 2857 | 2756 | Special | 2 |
| 2557 | 2756 | Special | 2 |
| 5557 | 5584 | Special | 2 |
| 2050 | 2756 | Special | 2 |
| 5728 | 5422 | Special | 2 |
| 2555 | 7505 | Special | 2 |
| 2751 | 2756 | Special | 3 |
| 6552 | 0579 | 3rd | 1 |
| 2552 | 2756 | Special | 2 |
| 2551 | 2756 | Special | 2 |

All winning numbers: 2734 7119 0579 7505 5422 8799 2756 5584 6489 1240 1423 2970 1740 5306 2349 3733 4470 1756 4844 7671 1460 9103 5614

</details>

<details>
<summary>Sat 31 Oct 2026: best match 2 of 4 digits</summary>

| Pick | Closest winning number | Prize | Digits in place |
|---|---|---|--:|
| 3845 | 3148 | Consolation | 2 |
| 1830 | 5539 | Special | 1 |
| 3830 | 3760 | Special | 2 |
| 1840 | 1147 | Special | 2 |
| 3840 | 3760 | Special | 2 |
| 1833 | 5539 | Special | 1 |
| 1834 | 5184 | 3rd | 1 |
| 3833 | 5539 | Special | 1 |
| 1831 | 5539 | Special | 1 |
| 1835 | 5539 | Special | 1 |

All winning numbers: 5378 9967 5184 5539 0905 0372 2298 2302 1147 0644 3151 7393 3760 7789 7580 3109 8650 3148 7561 4070 1179 5958 7349

</details>

<details>
<summary>Wed 28 Oct 2026: best match 2 of 4 digits</summary>

| Pick | Closest winning number | Prize | Digits in place |
|---|---|---|--:|
| 3845 | 3811 | Consolation | 2 |
| 1830 | 3450 | 3rd | 1 |
| 3830 | 3450 | 3rd | 2 |
| 1840 | 1544 | Consolation | 2 |
| 3840 | 3450 | 3rd | 2 |
| 1833 | 9734 | Special | 1 |
| 1834 | 9734 | Special | 2 |
| 3833 | 3811 | Consolation | 2 |
| 1831 | 3811 | Consolation | 2 |
| 1835 | 9734 | Special | 1 |

All winning numbers: 2694 6382 3450 9734 7257 5042 1252 9108 8339 8614 9088 9886 6365 1488 9732 1544 0862 6598 4289 8227 5147 3811 8100

</details>
