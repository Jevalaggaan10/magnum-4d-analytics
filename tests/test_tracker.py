import json
from datetime import datetime

import pandas as pd
import pytest
import requests

from fourd import tracker
from fourd.damacai import IncompleteDraw, parse_result
from fourd.data import SLOTS, read_csv


def myt(text: str) -> datetime:
    return datetime.fromisoformat(text + '+08:00')


@pytest.mark.parametrize('now, target', [
    ('2026-11-21T17:59', '20261121'),  # Saturday before the 18:00 deadline
    ('2026-11-21T18:00', '20261122'),  # deadline passed: Sunday
    ('2026-11-22T21:30', '20261125'),  # Sunday evening: Wednesday
    ('2026-11-23T00:30', '20261125'),  # Monday just after midnight
    ('2026-11-24T12:00', '20261125'),  # Tuesday (special draws are not targeted)
    ('2026-11-25T09:00', '20261125'),
])
def test_next_target(now, target):
    assert tracker.next_target(myt(now)) == target


def test_next_target_converts_from_utc():
    # 10:30 UTC is 18:30 in Kuala Lumpur, after Saturday's deadline.
    assert tracker.next_target(datetime.fromisoformat('2026-11-21T10:30+00:00')) == '20261122'


def draw_row(date: str, numbers: list[str]) -> dict:
    return {'DrawDate': date, **dict(zip(SLOTS, numbers))}


def test_score_counts_every_matching_slot():
    numbers = [f'{i:04d}' for i in range(100, 123)]
    numbers[5] = numbers[20] = '0042'  # same suffix on a Special and a Consolation prize
    draw = pd.Series(draw_row('20261121', numbers))
    hits = tracker.score(['0042', '0100', '9999'], draw)
    assert hits == [{'number': '0100', 'prize': '1st'},
                    {'number': '0042', 'prize': 'Special'},
                    {'number': '0042', 'prize': 'Consolation'}]


def test_compare_finds_the_closest_winning_number():
    numbers = [f'{i:04d}' for i in range(100, 123)]
    numbers[2] = '9875'
    draw = pd.Series(draw_row('20261121', numbers))
    assert tracker.compare(['9876', '0100'], draw) == [
        {'pick': '9876', 'closest': '9875', 'prize': '3rd', 'digits': 3},
        {'pick': '0100', 'closest': '0100', 'prize': '1st', 'digits': 4}]
    assert tracker.close_count(['9876'], draw) == 1


def test_parse_result_requires_all_23_prizes():
    data = {'drawDate': '21/11/2026', 'p1': '0001', 'p2': '0002', 'p3': '0003',
            'starterList': [f'{i:04d}' for i in range(10)],
            'consolidateList': [f'{i:04d}' for i in range(10, 20)]}
    assert parse_result(data, '20261121')['1stPrizeNo'] == '0001'
    with pytest.raises(IncompleteDraw):
        parse_result({**data, 'consolidateList': ['----'] * 10}, '20261121')
    with pytest.raises(IncompleteDraw):
        parse_result(data, '20261122')  # endpoint served a different draw
    with pytest.raises(IncompleteDraw):
        parse_result({**data, 'starterList': ['0001'] * 12}, '20261121')


def test_parse_result_orders_keyed_prizes_numerically():
    data = {'p1': '1', 'p2': '2', 'p3': '3',
            'starterList': {str(i): i for i in range(1, 11)}, 'consolidateList': ['9'] * 10}
    draw = parse_result(data, '20261121')
    assert [draw[f'SpecialNo{i}'] for i in range(1, 11)] == [f'{i:04d}' for i in range(1, 11)]


class FakeClient:
    def __init__(self, draws: dict[str, list[str]], fail: bool = False):
        self.draws, self.fail = draws, fail

    def draw_dates(self):
        if self.fail:
            raise requests.ConnectionError('offline')
        return sorted(self.draws)

    def draw(self, date):
        return dict(zip(SLOTS, self.draws[date]))


def numbers(start: int) -> list[str]:
    return [f'{(start + i) % 10_000:04d}' for i in range(23)]


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    history = {f'202611{d:02d}': numbers(d * 100) for d in (1, 4, 7, 8, 11)}
    pd.DataFrame([draw_row(d, n) for d, n in history.items()]).to_csv(tmp_path / 'r.csv', index=False)
    (tmp_path / 'p.json').write_text('[]')
    monkeypatch.setattr(tracker, 'CSV', tmp_path / 'r.csv')
    monkeypatch.setattr(tracker, 'LEDGER', tmp_path / 'p.json')
    monkeypatch.setattr(tracker, 'LOG', tmp_path / 'log.md')
    return tmp_path, history, numbers


def test_full_cycle(workspace):
    path, history, numbers = workspace

    assert tracker.main([], now=myt('2026-11-12T09:00'), client=FakeClient(history)) == 0
    ledger = json.loads((path / 'p.json').read_text())
    assert [e['target'] for e in ledger] == ['20261114']
    entry = ledger[0]
    assert entry['trained_through'] == '20261111' and entry['training_draws'] == 5
    assert len(set(entry['picks'])) == 10 and entry['status'] == 'pending'

    # The draw happens; it contains one of our picks twice.
    result = numbers(5000)
    result[0] = result[22] = entry['picks'][0]
    official = {**history, '20261114': result}
    tracker.main([], now=myt('2026-11-14T21:30'), client=FakeClient(official))

    ledger = json.loads((path / 'p.json').read_text())
    scored = ledger[0]
    assert scored['status'] == 'verified'
    assert [h['prize'] for h in scored['hits']] == ['1st', 'Consolation']
    assert ledger[1]['target'] == '20261115' and ledger[1]['trained_through'] == '20261114'
    assert '20261114' in set(read_csv(path / 'r.csv')['DrawDate'])
    log = (path / 'log.md').read_text()
    assert '## Next: Sun 15 Nov 2026' in log and f"| Model: {scored['method']} | 1 | 1 |" in log
    assert '## Predicted vs actual' in log and 'best match 4 of 4 digits' in log

    # Running again changes nothing.
    before = (path / 'p.json').read_text()
    tracker.main([], now=myt('2026-11-14T22:00'), client=FakeClient(official))
    assert (path / 'p.json').read_text() == before


def test_published_picks_never_change(workspace):
    path, history, _ = workspace
    tracker.main([], now=myt('2026-11-12T09:00'), client=FakeClient(history))
    first = json.loads((path / 'p.json').read_text())[0]['picks']
    more = {**history, '20261112': [f'{i:04d}' for i in range(23)]}  # e.g. a special draw
    tracker.main([], now=myt('2026-11-13T09:00'), client=FakeClient(more))
    ledger = json.loads((path / 'p.json').read_text())
    assert len(ledger) == 1 and ledger[0]['picks'] == first


def test_cancelled_draw_is_marked(workspace):
    path, history, numbers = workspace
    tracker.main([], now=myt('2026-11-12T09:00'), client=FakeClient(history))
    later = {**history, '20261115': numbers(7000)}  # 14 Nov never happened
    tracker.main([], now=myt('2026-11-15T21:30'), client=FakeClient(later))
    ledger = json.loads((path / 'p.json').read_text())
    assert ledger[0]['status'] == 'no draw'


def test_network_failure_still_predicts_and_reports(workspace):
    path, history, _ = workspace
    code = tracker.main([], now=myt('2026-11-12T09:00'), client=FakeClient(history, fail=True))
    assert code == 1
    assert json.loads((path / 'p.json').read_text())[0]['target'] == '20261114'


def test_one_bad_date_does_not_block_the_rest(workspace):
    path, history, numbers = workspace

    class OneBadDate(FakeClient):
        def draw(self, date):
            if date == '20261112':
                raise requests.HTTPError('404')
            return super().draw(date)

    client = OneBadDate({**history, '20261112': numbers(1), '20261114': numbers(2)})
    assert tracker.main([], now=myt('2026-11-14T21:30'), client=client) == 1
    dates = set(read_csv(path / 'r.csv')['DrawDate'])
    assert '20261114' in dates and '20261112' not in dates


def test_dry_run_writes_nothing(workspace, capsys):
    path, history, _ = workspace
    tracker.main(['--dry-run'], now=myt('2026-11-12T09:00'), client=FakeClient(history))
    assert (path / 'p.json').read_text() == '[]' and not (path / 'log.md').exists()
    assert '# Prediction log' in capsys.readouterr().out


def test_bundled_ledger_matches_results():
    """Every scored entry in the real ledger agrees with the real results."""
    ledger = json.loads(tracker.LEDGER.read_text())
    results = read_csv(tracker.CSV).set_index('DrawDate')
    for entry in ledger:
        assert len(set(entry['picks'])) == 10 and len(set(entry['control'])) == 10
        if entry['status'] == 'verified':
            draw = results.loc[entry['target']]
            assert entry['hits'] == tracker.score(entry['picks'], draw)
            assert entry['control_hits'] == tracker.score(entry['control'], draw)
