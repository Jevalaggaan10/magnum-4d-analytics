# 4D Analytics

Tools for looking at Malaysian 4D results (Da Ma Cai and Magnum), testing
whether the draws are fair, and checking whether any picking strategy does
better than chance.

## What the data says

Da Ma Cai, 3,673 draws from January 2005 to November 2026, all 23 prizes:

| Test | p-value |
|---|--:|
| All 10,000 numbers equally likely | 0.42 |
| Digits uniform in every slot and position (92 tests, Bonferroni) | 0.70 |
| Numbers repeat from the previous draw at chance rate | 0.30 |
| No serial correlation between draws (Ljung-Box) | 0.83 |
| Digit mix unchanged before and after 2015 | 1.00 |

None of these find anything. The draws behave like independent, uniform
four-digit numbers.

Backtest: for each of the 1,402 draws since 2018, every method picks ten
numbers using only earlier draws. By chance, ten numbers win at least one
prize in 2.27% of draws.

| Method | Draws with a hit | Rate |
|---|--:|--:|
| Recent (last 40 draws) | 37 | 2.64% |
| Random | 36 | 2.57% |
| Positional digit frequency | 35 | 2.50% |
| Cold numbers | 33 | 2.35% |
| Overdue numbers | 32 | 2.28% |
| All-time frequency | 27 | 1.93% |

All of these are within noise of 2.27%. An earlier version of this project
also tried Markov chains, ARIMA, XGBoost and an LSTM. None of them helped, and
scored as probability forecasts, frequency-based models came out slightly
worse than treating every number as equally likely.

Even a real edge would be hard to see. Detecting a 25% improvement in hit
rate takes about 4,600 draws, or roughly 29 years of three draws a week. A RM1
Big bet returns RM0.64 on average, so a system would need a hit rate about
1.5 times chance just to break even.

Run `python -m fourd.report` to reproduce these numbers.

## Prediction log

A scheduled GitHub Action downloads each Da Ma Cai result, scores the
previous prediction, and publishes ten picks for the next regular draw. Ten
random numbers seeded by the draw date are published next to them as a
control. The commit history shows each prediction went out before its draw.
See [PREDICTION_LOG.md](PREDICTION_LOG.md).

The log has a gap: no predictions were made for 15, 18 and 21 November 2026,
because a broken test stopped the job.

## Usage

```sh
python -m pip install -r requirements-app.txt
streamlit run app.py              # explorer: draws, your number, tests, backtest, odds
python -m fourd.report            # randomness tests and backtest in the terminal
python -m fourd.tracker --dry-run # what the scheduled job would do
pytest
```

The tracker itself only needs `requirements.txt`.

## Layout

```
fourd/
  data.py        loading, normalising, the draw matrix
  damacai.py     client for Da Ma Cai's public results endpoint
  lenses.py      frequency, cold, recent, overdue and digit rankings
  backtest.py    walk-forward evaluation against chance
  randomness.py  fairness tests
  payouts.py     Big-bet prize table, expected value, bankroll simulation
  tracker.py     the scheduled prediction log
  report.py      command-line summary
app.py           Streamlit explorer
data/
  damacai.csv     every published Da Ma Cai draw, updated by the tracker
  magnum.csv      Magnum draws, May 1992 to December 2025 (static)
  predictions.json
```

## Data notes

- `damacai.csv` matches the full date list on damacai.com.my. Its four-digit
  prizes are the last four digits of six-digit draws, so the same number can
  appear twice in one draw. That happens about once every 40 draws, which is
  what chance predicts.
- `magnum.csv` is a static historical file and is not updated.
- A missing prize is stored as an empty cell, never as `0000`.

## Further reading

- Ungar (2025), [randomness tests on the Romanian 6/49 lottery](https://ideas.repec.org/a/blg/reveco/v77y2025i1p13-24.html):
  2,706 draws, no departure from uniform.
- Genest, Lockhart and Stephens (2002), [chi-square tests for lotteries drawn without replacement](https://www.sfu.ca/~lockhart/Research/Papers/GenestLockhartStephensJRSSD02.pdf).
- Hollmann et al. (2025), [TabPFN](https://www.nature.com/articles/s41586-024-08328-6),
  a pretrained model for small tables. It works when the data has a signal to
  find. Here it has none, so it was not tried.
- Most known cases of beating a lottery involved insider fraud with the
  random number generator or flaws in printed scratch cards, not analysis of
  past results ([example](https://www.schneier.com/blog/archives/2016/04/hacking_lottery.html)).
