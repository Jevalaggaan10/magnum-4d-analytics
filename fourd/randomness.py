"""Tests of whether draws depart from independent, uniform four-digit numbers.

Every test uses complete draws only. A large p-value means the data gives no
reason to doubt fairness; it does not prove fairness.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import stats

from .data import History
from .lenses import N


@dataclass
class Result:
    name: str
    statistic: float
    p_value: float
    detail: str


def _complete(history: History) -> np.ndarray:
    return history.codes[(history.codes >= 0).all(axis=1)].astype(int)


def _digits(codes: np.ndarray) -> np.ndarray:
    return np.stack([(codes // 10 ** (3 - k)) % 10 for k in range(4)], axis=-1)


def number_uniformity(codes: np.ndarray) -> Result:
    counts = np.bincount(codes.ravel(), minlength=N)
    chi2, p = stats.chisquare(counts)
    return Result('All 10,000 numbers equally likely', chi2, p,
                  f'{codes.size:,} prizes, {counts.mean():.1f} expected per number')


def digit_uniformity(codes: np.ndarray) -> Result:
    """Each digit position in each prize slot: 92 chi-square tests, Bonferroni."""
    d = _digits(codes)
    ps = np.array([stats.chisquare(np.bincount(d[:, s, k], minlength=10)).pvalue
                   for s in range(d.shape[1]) for k in range(4)])
    return Result('Digits uniform in every slot and position', float((ps < 0.05).sum()),
                  min(1.0, ps.min() * len(ps)),
                  f'{(ps < 0.05).sum()} of {len(ps)} tests below 0.05 '
                  f'(about {0.05 * len(ps):.1f} expected by chance)')


def repeats(codes: np.ndarray) -> Result:
    """Do numbers come back in the next draw more or less often than chance?"""
    overlap = np.array([np.isin(codes[i], codes[i - 1]).sum() for i in range(1, len(codes))])
    expected = codes.shape[1] * (1 - (1 - 1 / N) ** codes.shape[1])
    t, p = stats.ttest_1samp(overlap, expected)
    return Result('Numbers repeat from the previous draw at chance rate', t, p,
                  f'{overlap.mean():.4f} per draw vs {expected:.4f} expected')


def ljung_box(codes: np.ndarray, lags: int = 10) -> Result:
    """Serial correlation of each draw's average digit sum."""
    x = _digits(codes).sum(-1).mean(1)
    x = x - x.mean()
    n = len(x)
    acf = np.array([(x[k:] * x[:-k]).sum() for k in range(1, lags + 1)]) / (x * x).sum()
    q = n * (n + 2) * np.sum(acf ** 2 / (n - np.arange(1, lags + 1)))
    return Result(f'No serial correlation between draws (Ljung-Box, {lags} lags)', q,
                  stats.chi2.sf(q, lags), f'lag-1 autocorrelation {acf[0]:+.4f}')


def drift(history: History, split: str = '2015-01-01') -> Result:
    """Has the digit mix changed over time? Early vs late, per position."""
    complete = (history.codes >= 0).all(axis=1)
    early = history.codes[complete & (history.dates < split)].astype(int)
    late = history.codes[complete & (history.dates >= split)].astype(int)
    ps = []
    for k in range(4):
        table = [np.bincount(_digits(part)[..., k].ravel(), minlength=10) for part in (early, late)]
        ps.append(stats.chi2_contingency(table)[1])
    return Result(f'Digit mix unchanged before/after {split[:4]}', float(min(ps)),
                  min(1.0, min(ps) * 4), f'{len(early)} vs {len(late)} draws')


def run_all(history: History) -> list[Result]:
    codes = _complete(history)
    return [number_uniformity(codes), digit_uniformity(codes), repeats(codes),
            ljung_box(codes), drift(history)]


def largest_edge(history: History, samples: int = 300, seed: int = 0) -> float:
    """Most that a perfect picker could gain from biased drums, as a multiple of chance.

    Every number is made of one ball from each drum. This takes drum biases as
    large as the data still allows (95th percentile), assumes they are known
    exactly, and returns how often the ten best numbers would then win.
    """
    rng = np.random.default_rng(seed)
    d = _digits(_complete(history))
    counts = [np.bincount(d[..., k].ravel(), minlength=10) for k in range(4)]
    best = []
    for _ in range(samples):
        drums = [rng.dirichlet(c + 1) * 10 for c in counts]
        lift = np.einsum('a,b,c,d->abcd', *drums).ravel()
        best.append(np.partition(lift, -10)[-10:].mean())
    return float(np.quantile(best, 0.95))
