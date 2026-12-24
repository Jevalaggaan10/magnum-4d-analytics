import numpy as np
import pandas as pd
import pytest

from fourd import backtest, jackpot, lenses, payouts, randomness
from fourd.data import History, load, normalize


def synthetic(draws: int, seed: int = 0, start: str = '2010-01-01') -> History:
    rng = np.random.default_rng(seed)
    dates = pd.date_range(start, periods=draws, freq='3D')
    return History(dates, rng.integers(0, 10_000, (draws, 23)).astype(np.int16))


@pytest.mark.parametrize('raw, expected', [
    ('0007', '0007'), ('7', '0007'), ('7.0', '0007'), (' 1234 ', '1234'),
    ('', None), (None, None), ('12345', None), ('12a4', None), ('-1', None), (True, None), ('²', None), ('١٢٣٤', None),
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


def test_close_matches():
    draw = np.array([1234, 1235, 9999, -1])
    assert backtest.close_matches([1234, 5678], draw) == 2  # 1234 itself and 1235


def test_learning_picker_finds_a_planted_pattern():
    history = synthetic(600, seed=4)
    rng = np.random.default_rng(4)
    for t in range(50, 600):
        history.codes[t, :8] = rng.choice(history.codes[t - 40:t].ravel(), 8)  # numbers keep coming back
    results = backtest.run(history, '2000-01-01')
    close = results.attrs['close']
    assert max(close, key=close.get) in ('recent', 'frequency')
    assert results['learning'].sum() > 3 * results['random'].sum()


def test_power_calculation_grows_as_lift_shrinks():
    assert backtest.draws_needed(0.1) > backtest.draws_needed(0.5) > backtest.draws_needed(1.0)


def test_randomness_tests_pass_fair_data_and_flag_biased_data():
    fair = synthetic(2000, seed=1)
    assert all(r.p_value > 0.001 for r in randomness.run_all(fair))

    biased = synthetic(2000, seed=2)
    biased.codes[:, :5] = biased.codes[:, :5] // 10 * 10 + 7  # last digit always 7
    by_name = {r.name: r for r in randomness.run_all(biased)}
    assert by_name['Digits uniform in every slot and position'].p_value < 1e-6


def test_largest_edge_sees_a_biased_drum():
    fair = synthetic(2000, seed=1)
    biased = synthetic(2000, seed=1)
    biased.codes[:, :5] = biased.codes[:, :5] // 10 * 10 + 7
    assert 1 < randomness.largest_edge(fair) < 1.25 < randomness.largest_edge(biased)


def test_expected_return():
    assert max(payouts.RETURNS.values()) < 1
    assert payouts.expected_return() == pytest.approx(0.64)
    assert payouts.simulate(draws=100, players=10).shape == (10, 100)


def test_hit_chance():
    assert backtest.hit_chance(10) == pytest.approx(0.02275, abs=1e-5)
    assert backtest.hit_chance(0) == 0 and backtest.hit_chance(10_000) == 1


def test_evidence_stays_low_by_chance_and_grows_with_a_real_edge():
    assert backtest.evidence(0, 0) == pytest.approx(1)
    assert backtest.evidence(0, 20) < 1
    assert backtest.evidence(30, 300) > 20  # chance expects 6.9
    # Under chance, few long runs may ever cross 20 even when checked every 10 draws.
    rng = np.random.default_rng(0)
    hits = rng.binomial(10 * backtest.SLOTS, backtest.P_SLOT, (400, 100)).cumsum(1)
    crossed = [any(backtest.evidence(h, 10 * (i + 1)) > 20 for i, h in enumerate(run)) for run in hits]
    assert np.mean(crossed) < 0.05


def jackpot_draw(amount1, won1='0', message1=''):
    return {'1+3DJackpot1': amount1, '1+3DJackpotWinning1': won1, 'oneplusthreedjackpot1msg': message1}


def test_jackpot_return():
    assert jackpot.expected_return(5e6, 1e5, 2.5e6) < jackpot.expected_return(25e6, 1e5, 2.5e6) < 1
    # A crowd adds to the jackpot but splits it further.
    assert jackpot.expected_return(28e6, 1e5, 2.5e6) > jackpot.expected_return(28e6, 1e5, 60e6)


def test_jackpot_carry_over_and_sales():
    message = 'The 1+3D Jackpot 1 amount of RM43,531.20 has been won on HSSB204 in Selangor.'
    before = jackpot_draw('8,836,813.90', '2', message)
    after = jackpot_draw('9,603,675.50')
    assert jackpot.carried(before, 1) == pytest.approx(8_793_282.70)
    assert jackpot.sales(before, after) == pytest.approx(810_392.80 / 0.3025)
    assert jackpot.carried(jackpot_draw('11,472,776.70', '1', message), 1) == 2e6
