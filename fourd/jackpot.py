"""Average return on Da Ma Cai's 1+3D Jackpot for the next draw.

Fixed prizes always return the same on average. The jackpot does not: it grows
until someone wins it. A RM2 bet is a pair of four-digit numbers. From the
published rules (https://www.damacai.com.my/how-to-play):

  Jackpot 1    both numbers in the top three
  Jackpot 2    one number in the top three, one Starter
  other        RM168 / RM68 / RM28 for each top-three / Starter / Consolation match

Each draw adds a fixed share of ticket sales to both jackpots, and winners
split them. Above RM30m with no Jackpot 1 winner, everything over RM20m goes
to that draw's Jackpot 2 winners.

    python -m fourd.jackpot
"""

from __future__ import annotations

import re
from itertools import pairwise
from math import comb, exp

from .damacai import Damacai

PAIRS = comb(10_000, 2)
P1, P2 = 3 / PAIRS, 30 / PAIRS
FIXED = 2 * (3 * 168 + 10 * 68 + 10 * 28) / 10_000  # per RM2 bet
SHARE1, SHARE2 = 0.55 * 0.55, 0.55 * 0.10           # of ticket sales added to each jackpot
START1, MINIMUM2 = 2e6, 1e5
CROWD = 34e6  # sales on 3 May 2025 and 17 Jan 2026, when the jackpot passed RM30m


def _kept(expected_winners: float) -> float:
    """Average fraction of a prize kept after splitting it with other winners."""
    return (1 - exp(-expected_winners)) / expected_winners if expected_winners else 1.0


def expected_return(carried1: float, carried2: float, sales: float) -> float:
    """Average payout per RM1, given the amounts carried into the draw and its ticket sales.

    Assumes other players' pairs are spread evenly over all possible pairs.
    """
    bets = sales / 2
    jackpot1 = carried1 + SHARE1 * sales
    jackpot2 = max(MINIMUM2, carried2 + SHARE2 * sales)
    if jackpot1 > 30e6:
        jackpot2 += (jackpot1 - 20e6) * exp(-bets * P1)
    return (FIXED + P1 * jackpot1 * _kept(bets * P1) + P2 * jackpot2 * _kept(bets * P2)) / 2


def _amount(text: str) -> float:
    return float(text.replace(',', ''))


def carried(draw: dict, jackpot: int) -> float:
    """What is left of a jackpot after `draw`. The site marks it 0 = not won, 1 = won, 2 = partly won."""
    if draw[f'1+3DJackpotWinning{jackpot}'] == '1':
        return START1 if jackpot == 1 else 0.0
    paid = re.search(r'amount of RM([\d,]+\.\d+) has been won', draw[f'oneplusthreedjackpot{jackpot}msg'])
    return _amount(draw[f'1+3DJackpot{jackpot}']) - (_amount(paid[1]) if paid else 0.0)


def sales(previous: dict, draw: dict) -> float:
    """Jackpot ticket sales for `draw`, worked out from how much Jackpot 1 grew."""
    return (_amount(draw['1+3DJackpot1']) - carried(previous, 1)) / SHARE1


def main() -> None:
    client = Damacai()
    dates = client.draw_dates()[-6:]
    draws = [client.raw(date) for date in dates]
    recent = [sales(a, b) for a, b in pairwise(draws)]
    typical = sum(recent) / len(recent)
    left1, left2 = carried(draws[-1], 1), carried(draws[-1], 2)

    print(f'1+3D Jackpot after the draw of {dates[-1]}')
    print(f'  Jackpot 1 carried over  RM{left1:>13,.0f}   chance 1 in {1 / P1:,.0f} per RM2')
    print(f'  Jackpot 2 carried over  RM{left2:>13,.0f}   chance 1 in {1 / P2:,.0f} per RM2')
    print(f'  Recent sales per draw   RM{typical:>13,.0f}')
    print(f'  Average return per RM1  RM{expected_return(left1, left2, typical):>13.2f}')
    if left1 > 20e6:
        crowd = expected_return(left1, left2, CROWD)
        print(f'  ... if a crowd turns up  RM{crowd:>12.2f}   sales reached RM{CROWD / 1e6:.0f}m at past peaks')


if __name__ == '__main__':
    main()
