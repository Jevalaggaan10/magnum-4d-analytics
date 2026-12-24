"""Streamlit explorer for the bundled draw histories.

    streamlit run app.py
"""

import json

import numpy as np
import pandas as pd
import streamlit as st

from fourd import backtest, lenses, payouts, randomness
from fourd.data import OPERATORS, SLOTS, load, normalize, prize_label, read_csv
from fourd.tracker import LEDGER, compare

st.set_page_config(page_title='4D Analytics', layout='wide')


@st.cache_data
def history_for(operator):
    return load(operator), read_csv(OPERATORS[operator])


@st.cache_data
def randomness_table(operator):
    history, _ = history_for(operator)
    return pd.DataFrame([{'Test': r.name, 'p-value': round(r.p_value, 3), 'Detail': r.detail}
                         for r in randomness.run_all(history)])


@st.cache_data(show_spinner='Running the backtest (a few seconds)...')
def backtest_table(operator, start):
    history, _ = history_for(operator)
    scores = backtest.summarize(backtest.run(history, start))
    return pd.DataFrame([{'Method': s.lens, 'Draws': s.draws, 'Draws with a hit': s.hit_draws,
                          'Hit rate': f'{s.hit_rate:.2%}', 'p-value': round(s.p_value, 2)}
                         for s in scores])


operator = st.sidebar.radio('Operator', list(OPERATORS), format_func=lambda o: {
    'damacai': 'Da Ma Cai', 'magnum': 'Magnum'}[o])
history, table = history_for(operator)
st.sidebar.caption(f'{len(history):,} draws, {history.dates[0]:%d %b %Y} to {history.dates[-1]:%d %b %Y}')
if operator == 'magnum':
    st.sidebar.caption('Magnum history is a static file and is not updated automatically.')

st.title('4D Analytics')
st.write('Every number from 0000 to 9999 has the same 1-in-10,000 chance in every prize slot. '
         'These pages show what the history looks like and test whether that holds.')

draws_tab, number_tab, tests_tab, backtest_tab, ledger_tab, odds_tab = st.tabs(
    ['Draws', 'Your number', 'Randomness', 'Backtest', 'Prediction log', 'Odds'])

with draws_tab:
    st.subheader('Latest draws')
    st.dataframe(table.iloc[::-1].head(20)[['DrawDate'] + SLOTS[:3]], hide_index=True)
    st.subheader('How often each digit appears, by position')
    valid = history.codes[history.codes >= 0]
    counts = pd.DataFrame({f'Position {k + 1}': np.bincount((valid // 10 ** (3 - k)) % 10, minlength=10)
                           for k in range(4)})
    st.bar_chart(counts, stack=False)
    st.caption(f'Each bar would be {len(valid) / 10:,.0f} if every digit came up exactly equally often.')

with number_tab:
    number = normalize(st.text_input('Four-digit number', '1234', max_chars=4))
    if number:
        code = int(number)
        rows, cols = np.nonzero(history.codes == code)
        expected = (history.codes >= 0).sum() / 10_000
        c1, c2, c3 = st.columns(3)
        c1.metric('Times drawn', len(rows))
        c2.metric('Expected by chance', f'{expected:.1f}')
        c3.metric('Last drawn', f'{history.dates[rows.max()]:%d %b %Y}' if len(rows) else 'never')
        if len(rows):
            st.dataframe(pd.DataFrame({'Date': history.dates[rows].strftime('%Y-%m-%d'),
                                       'Prize': [prize_label(SLOTS[c]) for c in cols]}).iloc[::-1],
                         hide_index=True)
        st.caption('Past appearances do not change the chance of the next draw: still 1 in 10,000 per slot.')
    else:
        st.warning('Enter up to four digits.')

with tests_tab:
    st.dataframe(randomness_table(operator), hide_index=True, width='stretch')
    st.caption('A small p-value (below about 0.01) would suggest a bias. Large values mean the draws '
               'look like independent, uniform numbers.')

with backtest_tab:
    start = st.selectbox('Score draws from', ['2018-01-01', '2010-01-01', '2022-01-01'])
    st.dataframe(backtest_table(operator, start), hide_index=True, width='stretch')
    st.caption(f'Each method picks ten numbers using only earlier draws. By chance a set of ten '
               f'hits at least one prize in {backtest.P_DRAW:.2%} of draws. '
               + '; '.join(f'{name}: {(f.__doc__ or "").strip()}' for name, f in lenses.LENSES.items()))

with ledger_tab:
    ledger = json.loads(LEDGER.read_text())
    st.dataframe(pd.DataFrame([{
        'Draw': e['target'], 'Method': e['method'], 'Status': e['status'],
        'Picks': ' '.join(e['picks']),
        'Model hits': ', '.join(h['number'] for h in e.get('hits', [])),
        'Control hits': ', '.join(h['number'] for h in e.get('control_hits', [])),
    } for e in reversed(ledger)]), hide_index=True, width='stretch')
    st.caption('Published before each Da Ma Cai draw by the scheduled GitHub Action. See PREDICTION_LOG.md.')
    st.subheader('Predicted vs actual')
    verified = {e['target']: e for e in reversed(ledger) if e['status'] == 'verified'}
    if target := st.selectbox('Draw', list(verified)):
        draw = history_for('damacai')[1].set_index('DrawDate').loc[target]
        st.dataframe(pd.DataFrame(compare(verified[target]['picks'], draw)).rename(columns={
            'pick': 'Pick', 'closest': 'Closest winning number', 'prize': 'Prize',
            'digits': 'Digits in place'}), hide_index=True)
        st.write('All winning numbers: ' + ' '.join(draw[s] for s in SLOTS))

with odds_tab:
    st.metric('Average return on a RM1 Big bet', f'RM{payouts.expected_return():.2f}')
    years = st.slider('Years of betting RM1 on one number, three draws a week', 1, 30, 10)
    paths = payouts.simulate(draws=years * 156, players=500)
    quantiles = pd.DataFrame({f'{q:.0%} of players at or below': np.quantile(paths, q, axis=0)
                              for q in (0.1, 0.5, 0.9)})
    st.line_chart(quantiles)
    st.caption(f'500 simulated players. After {years} years, {np.mean(paths[:, -1] > 0):.0%} are ahead; '
               f'the median player is down RM{-np.median(paths[:, -1]):,.0f} '
               f'of RM{years * 156:,} staked.')
