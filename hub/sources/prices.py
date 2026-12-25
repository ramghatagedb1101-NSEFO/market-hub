"""
Incremental daily-close store. Keeps state/prices.json growing by new sessions only.

Per index, in order:
  1. NSE's official index bhavcopy, if the index has an nse_csv mapping (NIFTY, BANKNIFTY).
     This is the exchange's own closing value. A day is only taken once NSE has published it,
     so a session still in progress is never stored.
  2. Kite daily candles, if KITE_ACCESS_TOKEN is set and the index has a Kite mapping (SENSEX).
     Kite's candle for today can be a mid-session value, so the daily job runs after the close.
  3. Otherwise the index is left empty and the caller fails loudly.
"""
import json
import os
from datetime import date, datetime, timedelta
from pathlib import Path

from .. import config
from kiteconnect.exceptions import TokenException

from . import kite, nse


def _load(path: Path) -> dict:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {}


def _save(path: Path, raw: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(raw, separators=(",", ":"), sort_keys=True), encoding="utf-8")
    os.replace(tmp, path)


def refresh(path: Path = config.PRICES_FILE) -> dict:
    raw = _load(path)
    today = datetime.now(config.IST).date()
    k = kite.client() if os.getenv("KITE_ACCESS_TOKEN") else None

    for idx, spec in config.INDEX_SOURCES.items():
        have = raw.setdefault(idx, {})
        # Today is never final until re-fetched: NSE's bhavcopy 404s harmlessly until published,
        # but Kite's "day" candle for today is a running total that changes until the close -- if the
        # daily job is triggered mid-session (e.g. the owner logging into Kite before 15:30 IST), the
        # old logic would store that partial value under today's date and then never look at today
        # again, because `start` had already moved past it. Dropping today first forces a fresh read
        # every run, so the stored value only becomes final once a run actually happens after the close.
        have.pop(today.isoformat(), None)
        start = (date.fromisoformat(max(have)) + timedelta(days=1)) if have \
            else today - timedelta(days=config.HISTORY_DAYS)
        if start > today:
            continue
        if "nse_csv" in spec:
            have.update(nse.fetch_range(start, today, spec["nse_csv"]))
        elif k is not None and "kite" in spec:
            # 26 Oct 2026: dropping today was not enough. The Kite login starts this job at about 09:30, and that run
            # settled yesterday's forecast and made the next one from a mid-session SENSEX (7, 8, 12, 13 and 23 Oct
            # 2026, up to 660 points off). Before 15:35 IST today's candle is not read at all.
            now = datetime.now(config.IST)
            end = today if (now.hour, now.minute) >= (15, 35) else today - timedelta(days=1)
            if start > end:
                continue
            exchange, symbol = spec["kite"]
            try:
                token = kite.instrument_token(k, exchange, symbol)
                have.update(kite.daily_closes(k, token, start, end))
            except TokenException as exc:
                # 25 Dec 2026: a login Kite no longer accepts (Thu 24 Dec, 20:30 run) is the same as no login: this index
                # waits for the next run with one; before, it stopped the NIFTY forecasts too.
                print(f"::warning title=Kite login not accepted::{idx} close not updated ({exc})")

    _save(path, raw)
    return raw
