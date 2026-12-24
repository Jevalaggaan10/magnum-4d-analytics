"""Walk-forward backtest: rank numbers using only earlier draws, then score.

For every target draw from `start` onward, each lens sees the draws strictly
before it and picks ten numbers. A pick scores once for every prize slot it
matches (Da Ma Cai's four-digit numbers are suffixes of six-digit draws, so
the same number can win twice in one draw).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import stats

from .data import History
from .lenses import LENSES, N, random_picks, top

PICKS = 10
SLOTS = 23
P_SLOT = PICKS / N


def hit_chance(numbers: int) -> float:
    """Chance that at least one of this many different numbers wins a prize."""
    return 1 - (1 - numbers / N) ** SLOTS


P_DRAW = hit_chance(PICKS)


@dataclass
class Score:
    lens: str
    draws: int
    hit_draws: int
    slot_hits: int

    @property
    def hit_rate(self) -> float:
        return self.hit_draws / self.draws if self.draws else 0.0

    @property
    def p_value(self) -> float:
        """Two-sided binomial test of slot hits against pure chance."""
        return stats.binomtest(self.slot_hits, self.draws * SLOTS, P_SLOT).pvalue


def run(history: History, start: str = '2018-01-01', lenses=None) -> pd.DataFrame:
    """Per-target slot hits for each lens plus a random control."""
    lenses = lenses or LENSES
    first = int(history.dates.searchsorted(pd.Timestamp(start)))
    rows = []
    for i in range(max(first, 1), len(history)):
        past, target = history.codes[:i], history.codes[i]
        date = history.dates[i]
        row = {'date': date}
        for name, lens in lenses.items():
            row[name] = int(np.isin(target, top(lens(past), PICKS)).sum())
        row['random'] = int(np.isin(target, random_picks(int(date.strftime('%Y%m%d')))).sum())
        rows.append(row)
    return pd.DataFrame(rows).set_index('date')


def summarize(results: pd.DataFrame) -> list[Score]:
    return [Score(name, len(col), int((col > 0).sum()), int(col.sum()))
            for name, col in results.items()]


def evidence(slot_hits: int, draws: int) -> float:
    """How much better the hits fit an edge (1.25 to 3 times chance) than no edge.

    This can be checked after every draw: if picks are no better than chance,
    the probability of it ever reaching 20 is at most 1 in 20. A p-value
    recomputed after each draw has no such guarantee.
    """
    misses = draws * SLOTS - slot_hits
    return float(np.mean([lift ** slot_hits * ((1 - lift * P_SLOT) / (1 - P_SLOT)) ** misses
                          for lift in (1.25, 1.5, 2.0, 3.0)]))


def draws_needed(lift: float, alpha: float = 0.05, power: float = 0.8) -> int:
    """Draws needed to detect a relative lift in hit-draw rate (one-sided)."""
    p0, p1 = P_DRAW, P_DRAW * (1 + lift)
    za, zb = stats.norm.ppf(1 - alpha), stats.norm.ppf(power)
    n = ((za * np.sqrt(p0 * (1 - p0)) + zb * np.sqrt(p1 * (1 - p1))) / (p1 - p0)) ** 2
    return int(np.ceil(n))
