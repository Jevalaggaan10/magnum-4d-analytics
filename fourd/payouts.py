"""Prize tables and expected value for a RM1 Big bet.

Da Ma Cai and Magnum use the same Big-bet table:
1st RM2,500 / 2nd RM1,000 / 3rd RM500 / 10 x Special RM180 / 10 x Consolation RM60.
"""

from __future__ import annotations

import numpy as np

BIG = [2500, 1000, 500] + [180] * 10 + [60] * 10  # per slot, in SLOTS order


# Average payout per RM1 for Da Ma Cai's other fixed-prize bets.
RETURNS = {
    '3D, first prize only (A)': 660 / 1000,
    '1+3D Small (A)': (3500 + 2000 + 1000) / 10_000,
    'Super 1+3D': 6500 / 10_000,
    '1+3D Big (ABC)': sum(BIG) / 10_000,
    '3D, top three (ABC)': (250 + 210 + 150) / 1000,
}


def expected_return() -> float:
    """Average payout per RM1 Big bet on any single number."""
    return sum(BIG) / 10_000


def simulate(draws: int, stake: float = 1.0, players: int = 1000, seed: int = 0) -> np.ndarray:
    """Net result after each draw for `players` who each bet one number per draw.

    Returns an array of shape (players, draws). Numbers are drawn uniformly
    for every slot, which matches the suffix-of-six-digits mechanism.
    """
    rng = np.random.default_rng(seed)
    payout = np.array(BIG, dtype=float) * stake
    wins = rng.random((players, draws, len(BIG))) < 1 / 10_000
    return np.cumsum((wins * payout).sum(-1) - stake, axis=1)
