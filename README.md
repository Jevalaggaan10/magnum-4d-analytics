# 4D Analytics

Tests whether Malaysian 4D results (Da Ma Cai and Magnum) can be predicted, and
publishes ten picks before every Da Ma Cai draw to check. So far they can't:
no method beats random picks.

```sh
pip install -r requirements-app.txt
streamlit run app.py         # browse draws, look up a number, see the tests
python -m fourd.report       # fairness tests, backtest and odds
python -m fourd.jackpot      # average return on the 1+3D Jackpot right now
```

Live picks, and predicted vs actual for every draw: [PREDICTION_LOG.md](PREDICTION_LOG.md)

## Results

Backtest on 1,416 Da Ma Cai draws since 2018. Each method picks ten numbers
using only earlier draws.

| Method | Draws with a hit | Rate |
|---|--:|--:|
| Recent (last 40 draws) | 37 | 2.61% |
| Random | 36 | 2.54% |
| Digit frequency by position | 35 | 2.47% |
| Cold | 33 | 2.33% |
| Overdue | 32 | 2.26% |
| All-time frequency | 27 | 1.91% |
| Learning (uses whichever has come closest so far) | 23 | 1.62% |
| *Expected by chance* | *32* | *2.27%* |

Other searches, none of which found anything:

| Search | Real draws | With a planted pattern |
|---|---|---|
| Fairness tests (5) | lowest p = 0.35 | |
| Every linear rule between two numbers, 10⁸ at once | p = 0.21 | found, 5% of numbers |
| Boosted trees on 14 features (AUC, 0.5 = guessing) | 0.500 | 0.513, 3% of prizes |
| Transformer on the digit sequence (information per digit, 0 = guessing) | −0.0005 | +0.0085, 5% of numbers |

The live picks use the learning method. After every draw it recounts how often
each method got at least three of the four digits right, and the leader makes
the next picks. It finds a planted pattern in the tests; the real draws have
given it nothing to learn from.

Da Ma Cai draws each digit from its own drum of ten balls, so an uneven drum is
the only lasting bias the machine could have. After 3,687 draws, the largest such bias the data still
allows would make the best ten numbers win 1.12 times as often as chance.

## Odds

| Different numbers played | Chance of at least one prize |
|--:|--:|
| 1 | 0.23% |
| 10 | 2.27% |
| 100 | 20.64% |
| 300 | 50.37% |

| Bet | Average return per RM1 |
|---|--:|
| 3D, first prize only (A) | RM0.66 |
| 1+3D Small, Super 1+3D | RM0.65 |
| 1+3D Big | RM0.64 |
| 3D, top three (ABC) | RM0.61 |
| 1+3D Jackpot | varies |

Only the jackpot's return changes between draws. It was above RM1 in 2 of 318
draws from January 2025 to December 2026 (RM1.03 on 3 May 2025 and RM1.04 on
17 January 2026), when the pot passed RM30m. About 85% of that return comes
from prizes with odds of 1 in 1.7 million or longer, so nearly everyone still
loses.

## Layout

```
fourd/       data loading, picking methods, backtest, tests, odds, tracker
research/    slower one-off searches (relations, boosting, transformer)
data/        draw histories and the prediction ledger
app.py       Streamlit explorer
```

A GitHub Action runs `python -m fourd.tracker` twice a day: it downloads new
results, scores the last picks and publishes the next ones.

## Data

- `damacai.csv`: every published draw since January 2005, updated automatically.
- `magnum.csv`: May 1992 to December 2025, not updated. The last draw is missing
  11 of its 23 prizes.
- Da Ma Cai's four-digit prizes are the last four digits of six-digit numbers,
  so a number can appear twice in one draw.

## References

- [Da Ma Cai: prizes](https://www.damacai.com.my/how-to-play) and
  [draw procedure](https://www.damacai.com.my/general-information/)
- Genest, Lockhart and Stephens (2002),
  [Chi-square tests for lotteries](https://www.sfu.ca/~lockhart/Research/Papers/GenestLockhartStephensJRSSD02.pdf)
- Ramdas et al. (2023), [Game-theoretic statistics](https://arxiv.org/abs/2210.01948),
  the basis for the evidence column in the log
- Abrams and Garibaldi (2010),
  [Finding good bets in the lottery, and why you shouldn't take them](https://arxiv.org/abs/2507.01993)
