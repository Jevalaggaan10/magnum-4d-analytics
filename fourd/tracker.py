"""Public prediction ledger for Da Ma Cai draws.

Each run:
  1. downloads any Da Ma Cai results missing from data/damacai.csv,
  2. scores pending predictions against those results,
  3. publishes ten picks for the next regular draw, together with ten
     seeded random numbers as a control, and
  4. rewrites PREDICTION_LOG.md.

Picks come from the digits lens trained on every draw before the target.
The commit time on GitHub shows each prediction was made before its draw.

    python -m fourd.tracker              # normal run
    python -m fourd.tracker --offline    # skip the download
    python -m fourd.tracker --dry-run    # print the log, write nothing
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime, time, timedelta
from zoneinfo import ZoneInfo

import pandas as pd
import requests

from . import lenses
from .backtest import P_DRAW, evidence
from .damacai import Damacai, IncompleteDraw
from .data import DATA_DIR, ROOT, SLOTS, prize_label, read_csv, to_history, write_csv

CSV = DATA_DIR / 'damacai.csv'
LEDGER = DATA_DIR / 'predictions.json'
LOG = ROOT / 'PREDICTION_LOG.md'

MYT = ZoneInfo('Asia/Kuala_Lumpur')
DRAW_DAYS = {2, 5, 6}   # Wednesday, Saturday, Sunday; draws start 19:00
DEADLINE = time(18, 0)  # publish at least an hour before the draw
METHOD = 'digits'


def next_target(now: datetime) -> str:
    """First regular draw whose publication deadline is still ahead of `now`."""
    local = now.astimezone(MYT)
    for offset in range(8):
        day = local.date() + timedelta(days=offset)
        if day.weekday() in DRAW_DAYS and datetime.combine(day, DEADLINE, MYT) > local:
            return day.strftime('%Y%m%d')
    raise AssertionError('unreachable: a draw day occurs every week')


def sync(results: pd.DataFrame, client: Damacai) -> tuple[pd.DataFrame, list[str], list[str], list[str]]:
    """Add official results missing locally.

    Returns (results, added, failed, official dates). A date that cannot be
    downloaded is reported and skipped so it does not block the others.
    """
    official = client.draw_dates()
    have = set(results['DrawDate'])
    rows, added, failed = [], [], []
    for date in official:
        if date in have:
            continue
        try:
            rows.append({'DrawDate': date, **client.draw(date)})
            added.append(date)
        except IncompleteDraw as error:
            print(f'skipped {error}', file=sys.stderr)
        except requests.RequestException as error:
            print(f'skipped {date}: {error}', file=sys.stderr)
            failed.append(date)
    if rows:
        results = pd.concat([results, pd.DataFrame(rows)], ignore_index=True)
        results = results.sort_values('DrawDate').reset_index(drop=True)
    return results, added, failed, official


def score(picks: list[str], draw: pd.Series) -> list[dict]:
    """Every prize slot a pick matched; a number can match more than one slot."""
    chosen = set(picks)
    return [{'number': draw[slot], 'prize': prize_label(slot)}
            for slot in SLOTS if draw[slot] in chosen]


def verify(ledger: list[dict], results: pd.DataFrame, official: list[str]) -> list[str]:
    by_date = results.set_index('DrawDate')
    done = []
    for entry in ledger:
        if entry['status'] != 'pending':
            continue
        target = entry['target']
        if target in by_date.index:
            draw = by_date.loc[target]
            entry.update(status='verified', hits=score(entry['picks'], draw),
                         control_hits=score(entry['control'], draw))
            done.append(target)
        elif official and target < official[-1] and target not in official:
            entry['status'] = 'no draw'
            done.append(target)
    return done


def predict(ledger: list[dict], results: pd.DataFrame, now: datetime) -> dict | None:
    target = next_target(now)
    if any(entry['target'] == target for entry in ledger):
        return None
    history = to_history(results).before(pd.Timestamp(target))
    picks = lenses.top(lenses.LENSES[METHOD](history.codes))
    entry = {
        'target': target,
        'made_at': now.astimezone(UTC).isoformat(timespec='seconds'),
        'method': METHOD,
        'trained_through': history.dates[-1].strftime('%Y%m%d'),
        'training_draws': len(history),
        'picks': [lenses.fmt(c) for c in picks],
        'control': [lenses.fmt(c) for c in lenses.random_picks(int(target))],
        'status': 'pending',
    }
    ledger.append(entry)
    return entry


def _date(yyyymmdd: str) -> str:
    return datetime.strptime(yyyymmdd, '%Y%m%d').strftime('%a %d %b %Y')


def _hits(hits: list[dict]) -> str:
    return ', '.join(f"**{h['number']}** ({h['prize']})" for h in hits) or '–'


def _tally_row(label: str, entries: list[dict], key: str) -> str:
    draws = len(entries)
    if not draws:
        return f'| {label} | 0 | – | – | – | – |'
    hit_draws = sum(1 for e in entries if e[key])
    slot_hits = sum(len(e[key]) for e in entries)
    return (f'| {label} | {draws} | {hit_draws} | {hit_draws / draws:.1%} | '
            f'{P_DRAW * draws:.2f} | {evidence(slot_hits, draws):.2f} |')


def render_log(ledger: list[dict], results: pd.DataFrame) -> str:
    by_date = results.set_index('DrawDate')
    verified = [e for e in ledger if e['status'] == 'verified']
    pending = [e for e in ledger if e['status'] == 'pending']
    lines = [
        '# Prediction log',
        '',
        'Ten numbers are published before each regular Da Ma Cai draw (Wed, Sat, Sun),',
        'next to ten random numbers seeded by the draw date:',
        '`random.Random(YYYYMMDD).sample(range(10000), 10)`.',
        'A number scores when it matches any of the 23 prizes.',
        '',
        f'By chance alone a set of ten hits at least once in {P_DRAW:.2%} of draws',
        f'(about 1 in {1 / P_DRAW:.0f}). This file is rewritten by `python -m fourd.tracker`.',
        '',
    ]
    for entry in pending:
        lines += [f"## Next: {_date(entry['target'])}", '',
                  f"Picks ({entry['method']}, trained on {entry['training_draws']:,} draws "
                  f"through {_date(entry['trained_through'])}): "
                  + ', '.join(f'`{n}`' for n in entry['picks']), '',
                  'Random control: ' + ', '.join(f'`{n}`' for n in entry['control']), '']
    lines += ['## Tally', '',
              '| Set | Draws | Draws with a hit | Rate | Expected hit draws | Evidence |',
              '|---|--:|--:|--:|--:|--:|',
              *(_tally_row(f'Model: {m}', [e for e in verified if e['method'] == m], 'hits')
                for m in dict.fromkeys([METHOD, *(e['method'] for e in reversed(verified))])),
              _tally_row('Random control', verified, 'control_hits'), '',
              f'Expected rate {P_DRAW:.2%}. Evidence near or below 1 means no sign of an edge; above 20 would',
              'be worth a look. `uniform` was a placeholder that always published 0000 to 0009.',
              '', '## Results', '',
              '| Draw | Method | 1st / 2nd / 3rd | Model hits | Control hits |',
              '|---|---|---|---|---|']
    for entry in sorted(ledger, key=lambda e: e['target'], reverse=True):
        if entry['status'] == 'pending':
            continue
        if entry['status'] == 'no draw':
            lines.append(f"| {_date(entry['target'])} | {entry['method']} | no draw | – | – |")
            continue
        draw = by_date.loc[entry['target']]
        top3 = ' / '.join(draw[s] for s in SLOTS[:3])
        lines.append(f"| {_date(entry['target'])} | {entry['method']} | {top3} | "
                     f"{_hits(entry['hits'])} | {_hits(entry['control_hits'])} |")
    return '\n'.join(lines) + '\n'


def main(argv: list[str] | None = None, now: datetime | None = None,
         client: Damacai | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--offline', action='store_true', help='skip downloading results')
    parser.add_argument('--dry-run', action='store_true', help='print the log, write nothing')
    args = parser.parse_args(argv)
    now = now or datetime.now(UTC)

    results = read_csv(CSV)
    ledger = json.loads(LEDGER.read_text())
    official, failed = [], []
    if not args.offline:
        try:
            results, added, failed, official = sync(results, client or Damacai())
            print(f"downloaded: {', '.join(added) or 'nothing new'}")
        except requests.RequestException as error:
            print(f'download failed: {error}', file=sys.stderr)
            failed = ['all']

    for target in verify(ledger, results, official):
        print(f'scored {target}')
    if entry := predict(ledger, results, now):
        print(f"predicted {entry['target']}: {' '.join(entry['picks'])}")

    log = render_log(ledger, results)
    if args.dry_run:
        print(log)
    else:
        write_csv(results, CSV)
        LEDGER.write_text(json.dumps(ledger, indent=1) + '\n')
        LOG.write_text(log)
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
