import numpy as np
import pandas as pd
import pytest

from fourd import backtest, lenses, payouts, randomness
from fourd.data import History, load, normalize


def synthetic(draws: int, seed: int = 0, start: str = '2010-01-01') -> History:
    rng = np.random.default_rng(seed)
    dates = pd.date_range(start, periods=draws, freq='3D')
    return History(dates, rng.integers(0, 10_000, (draws, 23)).astype(np.int16))


@pytest.mark.parametrize('raw, expected', [
    ('0007', '0007'), ('7', '0007'), ('7.0', '0007'), (' 1234 ', '1234'),
    ('', None), (None, None), ('12345', None), ('12a4', None), ('-1', None), (True, None),
])
def test_normalize(raw, expected):
    assert normalize(raw) == expected


def test_bundled_data_keeps_leading_zeros():
    history = load('damacai')
    assert history.codes.shape[1] == 23
    assert history.dates.is_monotonic_increasing and history.dates.is_unique
    assert (history.codes < 10).any()  # numbers like 0007 survive as 7, not dropped


def test_before_excludes_target_day():
    history = synthetic(10)
    cut = history.before(history.dates[4])
    assert len(cut) == 4 and cut.dates[-1] < history.dates[4]


@pytest.mark.parametrize('name', lenses.LENSES)
def test_lenses_give_ten_distinct_valid_numbers(name):
    scores = lenses.LENSES[name](synthetic(200).codes)
    assert scores.shape == (10_000,) and np.isfinite(scores).all()
    picks = lenses.top(scores)
    assert len(set(picks)) == 10 and all(0 <= p < 10_000 for p in picks)


def test_lenses_ignore_missing_prizes():
    codes = synthetic(50).codes.copy()
    codes[:, -1] = -1
    assert lenses.frequency(codes).sum() == 50 * 22


def test_frequency_and_overdue():
    codes = np.array([[5, 5, 9], [5, 1, 2]], dtype=np.int16)
    assert lenses.top(lenses.frequency(codes), 1) == [5]
    gaps = lenses.overdue(codes)
    assert gaps[9] == 2 and gaps[5] == 1 and gaps[0] == 3


def test_ties_are_broken_by_lower_number():
    assert lenses.top(np.zeros(10_000), 3) == [0, 1, 2]


def test_backtest_shows_each_lens_only_earlier_draws():
    history = synthetic(60)
    seen = []

    def repeat_last(past):
        seen.append(past.copy())
        scores = np.zeros(10_000)
        scores[past[-1]] = 1
        return scores

    results = backtest.run(history, '2000-01-01', {'repeat_last': repeat_last})
    assert len(results) == len(seen) == 59
    for target, past in enumerate(seen, start=1):
        np.testing.assert_array_equal(past, history.codes[:target])
        picks = sorted(set(past[-1].tolist()))[:10]  # ten lowest numbers of the previous draw
        expected = np.isin(history.codes[target], picks).sum()
        assert results['repeat_last'].iloc[target - 1] == expected


def test_backtest_hit_rate_matches_chance_on_random_data():
    results = backtest.run(synthetic(1500, seed=3), '2000-01-01')
    for score in backtest.summarize(results):
        assert score.p_value > 0.001


def test_power_calculation_grows_as_lift_shrinks():
    assert backtest.draws_needed(0.1) > backtest.draws_needed(0.5) > backtest.draws_needed(1.0)


def test_randomness_tests_pass_fair_data_and_flag_biased_data():
    fair = synthetic(2000, seed=1)
    assert all(r.p_value > 0.001 for r in randomness.run_all(fair))

    biased = synthetic(2000, seed=2)
    biased.codes[:, :5] = biased.codes[:, :5] // 10 * 10 + 7  # last digit always 7
    by_name = {r.name: r for r in randomness.run_all(biased)}
    assert by_name['Digits uniform in every slot and position'].p_value < 1e-6


def test_expected_return():
    assert payouts.expected_return() == pytest.approx(0.64)
    assert payouts.simulate(draws=100, players=10).shape == (10, 100)
