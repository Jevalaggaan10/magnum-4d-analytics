"""Client for Da Ma Cai's public past-results endpoint.

The site lists every draw date at /ListPastResult. Each date's result sits
behind a short-lived signed link returned by /callpassresult. Requests are
spaced one second apart.
"""

from __future__ import annotations

import time
from datetime import datetime

import requests
from requests.adapters import HTTPAdapter
from urllib3.util import Retry

from .data import SLOTS, normalize

BASE = 'https://www.damacai.com.my'


class IncompleteDraw(ValueError):
    pass


class Damacai:
    def __init__(self, delay: float = 1.0, timeout: float = 15.0):
        self.delay = delay
        self.timeout = timeout
        self.session = requests.Session()
        retry = Retry(total=3, backoff_factor=2, status_forcelist=(429, 500, 502, 503, 504))
        self.session.mount('https://', HTTPAdapter(max_retries=retry))
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (compatible; 4d-analytics)',
            'Accept': 'application/json,text/plain,*/*',
        })

    def _get(self, url: str, **kwargs) -> dict:
        time.sleep(self.delay)
        response = self.session.get(url, timeout=self.timeout, **kwargs)
        response.raise_for_status()
        return response.json() or {}

    def draw_dates(self) -> list[str]:
        """All published draw dates, oldest first, as YYYYMMDD strings."""
        raw = self._get(f'{BASE}/ListPastResult').get('drawdate') or ''
        return sorted({d.strip() for d in str(raw).split() if d.strip()})

    def raw(self, date: str) -> dict:
        """The published result for `date`, including jackpot amounts."""
        link = self._get(f'{BASE}/callpassresult', params={'pastdate': date},
                         headers={'cookiesession': '363'}).get('link')
        if not link:
            raise IncompleteDraw(f'{date}: no result link')
        return self._get(link)

    def draw(self, date: str) -> dict[str, str]:
        """The 23 prize numbers for `date`, keyed by slot column name."""
        return parse_result(self.raw(date), date)


def _field(data: dict, *names):
    lowered = {k.lower(): v for k, v in data.items()}
    for name in names:
        if lowered.get(name.lower()) is not None:
            return lowered[name.lower()]
    return None


def _as_list(value) -> list:
    if isinstance(value, dict):
        return [value[k] for k in sorted(value, key=lambda k: (len(k), k))]  # '2' before '10'
    return list(value or [])


def _parse_date(text: str) -> str | None:
    for fmt in ('%d/%m/%Y', '%Y%m%d', '%Y-%m-%d'):
        try:
            return datetime.strptime(text.strip(), fmt).strftime('%Y%m%d')
        except ValueError:
            continue
    return None


def parse_result(data: dict, date: str) -> dict[str, str]:
    reported = _field(data, 'drawDate')
    if reported is not None and _parse_date(str(reported)) != date:
        raise IncompleteDraw(f'{date}: endpoint returned draw {reported}')

    numbers = ([_field(data, 'p1'), _field(data, 'p2'), _field(data, 'p3')]
               + _as_list(_field(data, 'starterList', 'special'))
               + _as_list(_field(data, 'consolidateList', 'consolation')))
    draw = {slot: normalize(v) for slot, v in zip(SLOTS, numbers)}
    if len(numbers) != len(SLOTS) or None in draw.values():
        raise IncompleteDraw(f'{date}: expected 23 prize numbers, got {numbers}')
    return draw
