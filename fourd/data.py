"""Load and store draw histories.

A history is kept in two forms: the CSV/DataFrame with zero-padded strings,
and an integer matrix (draws x 23 slots, -1 for a missing prize) that the
analysis code works on.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / 'data'

TOP3 = ['1stPrizeNo', '2ndPrizeNo', '3rdPrizeNo']
SPECIAL = [f'SpecialNo{i}' for i in range(1, 11)]
CONSOLATION = [f'ConsolationNo{i}' for i in range(1, 11)]
SLOTS = TOP3 + SPECIAL + CONSOLATION
COLUMNS = ['DrawDate'] + SLOTS

OPERATORS = {
    'damacai': DATA_DIR / 'damacai.csv',
    'magnum': DATA_DIR / 'magnum.csv',
}


def prize_label(slot: str) -> str:
    if slot in TOP3:
        return ['1st', '2nd', '3rd'][TOP3.index(slot)]
    return 'Special' if slot in SPECIAL else 'Consolation'


def normalize(value) -> str | None:
    """Return a four-digit string, or None for a missing or invalid cell.

    Accepts '7', '0007' and '7.0' (left over from spreadsheet round trips).
    A missing cell never becomes '0000'.
    """
    if value is None or isinstance(value, bool):
        return None
    text = str(value).strip()
    if not re.fullmatch(r'[0-9]{1,4}(\.0+)?', text):
        return None
    return text.split('.')[0].zfill(4)


@dataclass
class History:
    dates: pd.DatetimeIndex
    codes: np.ndarray  # shape (draws, 23), int16, -1 = missing

    def __len__(self) -> int:
        return len(self.dates)

    def before(self, date) -> History:
        """Draws strictly before `date`."""
        n = int(self.dates.searchsorted(pd.Timestamp(date), side='left'))
        return History(self.dates[:n], self.codes[:n])


def read_csv(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    df = df[[c for c in COLUMNS if c in df.columns]].copy()
    for col in SLOTS:
        df[col] = [normalize(v) or '' for v in df[col]]
    return df.sort_values('DrawDate').reset_index(drop=True)


def write_csv(df: pd.DataFrame, path: Path) -> None:
    df = df[COLUMNS].drop_duplicates('DrawDate', keep='last').sort_values('DrawDate')
    df.to_csv(path, index=False, lineterminator='\n')


def to_history(df: pd.DataFrame) -> History:
    dates = pd.DatetimeIndex(pd.to_datetime(df['DrawDate'], format='%Y%m%d'))
    codes = np.array([[int(v) if v else -1 for v in df[col]] for col in SLOTS],
                     dtype=np.int16).T.reshape(len(df), len(SLOTS))
    return History(dates, codes)


def load(operator: str = 'damacai') -> History:
    if operator not in OPERATORS:
        raise ValueError(f'unknown operator {operator!r}; choose from {sorted(OPERATORS)}')
    return to_history(read_csv(OPERATORS[operator]))
