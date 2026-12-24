"""Ways of ranking the 10,000 numbers from past draws.

Each lens takes the draws before a target and returns one score per number,
higher meaning "pick this". These are the usual hot/cold/overdue heuristics
people use. None of them beat chance in the backtest; see README.
"""

from __future__ import annotations

import random

import numpy as np

N = 10_000
CODES = np.arange(N)
DIGITS = np.stack([(CODES // 10 ** (3 - k)) % 10 for k in range(4)], axis=1)


def _valid(codes: np.ndarray) -> np.ndarray:
    return codes[codes >= 0]


def frequency(codes: np.ndarray) -> np.ndarray:
    """Most often drawn across all 23 prize slots."""
    return np.bincount(_valid(codes), minlength=N).astype(float)


def cold(codes: np.ndarray) -> np.ndarray:
    """Least often drawn."""
    return -frequency(codes)


def recent(codes: np.ndarray, window: int = 40) -> np.ndarray:
    """Most often drawn in the last `window` draws (about three months)."""
    return frequency(codes[-window:])


def overdue(codes: np.ndarray) -> np.ndarray:
    """Longest run of draws since last appearance; never-drawn numbers first."""
    rows = np.repeat(np.arange(len(codes)), codes.shape[1])
    flat = codes.ravel()
    last = np.full(N, -1)
    last[flat[flat >= 0]] = rows[flat >= 0]  # rows ascend, so the latest one stays
    return np.where(last < 0, len(codes) + 1, len(codes) - last).astype(float)


def digits(codes: np.ndarray) -> np.ndarray:
    """Product of how often each digit appears in each of the four positions.

    Da Ma Cai draws each position from its own drum of ten balls, so this is
    the only kind of lasting bias the machine could have.
    """
    values = _valid(codes)
    score = np.zeros(N)
    for k in range(4):
        counts = np.bincount((values // 10 ** (3 - k)) % 10, minlength=10) + 1
        score += np.log(counts / counts.sum())[DIGITS[:, k]]
    return score


LENSES = {
    'frequency': frequency,
    'cold': cold,
    'recent': recent,
    'overdue': overdue,
    'digits': digits,
}


def top(scores: np.ndarray, k: int = 10) -> list[int]:
    """Highest `k` scores; ties go to the lower number so results are stable."""
    cutoff = np.partition(scores, -k)[-k]
    best = np.flatnonzero(scores >= cutoff)
    return best[np.argsort(-scores[best], kind='stable')][:k].tolist()


def random_picks(seed: int, k: int = 10) -> list[int]:
    """A reproducible random set, seeded by e.g. the draw date as YYYYMMDD."""
    return random.Random(seed).sample(range(N), k)


def fmt(code: int) -> str:
    return f'{code:04d}'
