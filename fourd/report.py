"""Print the randomness tests and the walk-forward backtest.

    python -m fourd.report                     # Da Ma Cai, targets from 2018
    python -m fourd.report --operator magnum --start 2010-01-01
"""

from __future__ import annotations

import argparse

from . import backtest, randomness
from .data import load
from .payouts import RETURNS


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description='Randomness tests and backtest.')
    parser.add_argument('--operator', default='damacai', choices=['damacai', 'magnum'])
    parser.add_argument('--start', default='2018-01-01', help='first backtest target date')
    args = parser.parse_args(argv)

    history = load(args.operator)
    print(f'{args.operator}: {len(history):,} draws, '
          f'{history.dates[0]:%d %b %Y} to {history.dates[-1]:%d %b %Y}\n')

    print('Randomness tests')
    for r in randomness.run_all(history):
        print(f'  {r.name:<56} p = {r.p_value:.3f}   {r.detail}')

    print(f'  Largest edge the drums could still hide: {randomness.largest_edge(history):.2f} x chance')

    results = backtest.run(history, args.start)
    print(f'\nBacktest: {len(results):,} draws from {results.index[0]:%d %b %Y}, '
          f'10 picks, all 23 prizes. Chance: {backtest.P_DRAW:.2%} of draws hit.')
    for s in sorted(backtest.summarize(results), key=lambda s: -s.hit_rate):
        print(f'  {s.lens:<10} {s.hit_draws:>4} hit draws  {s.hit_rate:6.2%}   p = {s.p_value:.2f}')

    print('\nDraws needed to detect an edge (5% one-sided, 80% power)')
    for lift in (0.1, 0.25, 0.5, 1.0):
        n = backtest.draws_needed(lift)
        print(f'  +{lift:.0%} hit rate: {n:>7,} draws, about {n / 156:.0f} years')

    print('\nChance of at least one prize')
    for k in (1, 10, 100, 300):
        print(f'  {k:>4} numbers: {backtest.hit_chance(k):6.2%}')

    print('\nAverage return per RM1')
    for name, value in RETURNS.items():
        print(f'  {name:<26} RM{value:.2f}')


if __name__ == '__main__':
    main()
