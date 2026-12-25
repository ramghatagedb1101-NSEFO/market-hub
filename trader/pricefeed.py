"""
NSE prices from IBKR to the phone and dashboard (23 Dec 2026; owner: no daily Kite login, then "i need all prices").

Runs on the trading machine as pricefeed.service. On market days from 09:08 to 15:40 IST, in a loop:
  - the live strip (about every 10 s while someone has a page open, 30 s otherwise; the relay says which): the prices the
    relay asks for -- NIFTY 50, NIFTY BANK, India VIX, the watchlist and price-alert companies, and on an expiry day the
    NIFTY / BANK NIFTY options near the price, today's and the next expiry's -- posted to the relay (?mode=ibsnap). The
    relay serves them whenever Kite has no login (relay/Market.gs ibSnap_).
  - every NSE company in the stock library (about 2,600): last price and previous close, read a slice each cycle, the
    full table posted about every 5 minutes (?mode=ibprices) for company pages, the paper portfolio and new stars.
  - a company's intraday chart (1D / 5D / 1M) when a page asked for it without a Kite login (?mode=ibchart).
Read-only IBKR connection, own client id (43), paper accounts only (hub/sources/ibkite.py). IBKR streams at most about
100 prices at a time for the account (the trading program uses a few), so prices are read in rounds of 40; every price is
read, the limit only sets how many at once. Needs RELAY_URL, RELAY_KEY, PRIVATE_REPO_TOKEN (/opt/trader/secrets/bt.env).
"""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))
CLIENT_ID = 43
BASE = ["NSE:NIFTY 50", "NSE:NIFTY BANK", "NSE:INDIA VIX"]
SLICE = 80                    # companies read per cycle for the full table
TABLE_EVERY = 300             # seconds between full-table posts
START, STOP = "09:08", "15:40"
CHART = {"1D": ("2 D", "5 mins", 1), "5D": ("7 D", "15 mins", 5), "1M": ("1 M", "1 hour", 0)}   # as relay/Research.gs
LIB_URL = "https://api.github.com/repos/ramghatagedb1101-NSEFO/market-hub-private/contents/library_compact.json"


def log(*a) -> None:
    print(datetime.now(IST).strftime("%H:%M:%S"), *a, flush=True)


def active(now: datetime) -> bool:
    from hub.holidays import is_session
    return is_session(now.date()) and START <= now.strftime("%H:%M") <= STOP


def post(mode: str, body: dict, timeout: int = 40) -> dict:
    url = os.environ["RELAY_URL"]
    q = urllib.parse.urlencode({"mode": mode, "key": os.environ["RELAY_KEY"]})
    req = urllib.request.Request(url + ("&" if "?" in url else "?") + q,
                                 data=json.dumps(body, separators=(",", ":")).encode("utf-8"), method="POST",
                                 headers={"User-Agent": "market-hub-pricefeed", "Content-Type": "text/plain"})
    with urllib.request.urlopen(req, timeout=timeout) as r:    # Apps Script answers through a redirect; urllib follows it
        return json.loads(r.read().decode("utf-8", "replace"))


def companies() -> list[str]:
    """Every company in the stock library (the app's universe), from the private repo; [] if it cannot be read."""
    tok = os.environ.get("PRIVATE_REPO_TOKEN", "")
    req = urllib.request.Request(LIB_URL, headers={"Authorization": f"Bearer {tok}", "User-Agent": "market-hub-pricefeed",
                                                   "Accept": "application/vnd.github.raw"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            names = json.loads(r.read().decode("utf-8")).get("names") or {}
        return sorted(names)
    except Exception as e:  # noqa: BLE001
        log(f"company list not read ({type(e).__name__}); the strip still runs")
        return []


def slim(q: dict) -> dict:
    """The relay's shape: name -> [last, previous close, open interest] (as relay/Market.gs keeps Kite's)."""
    out = {}
    for k, v in q.items():
        last, prev = v.get("last_price") or 0, (v.get("ohlc") or {}).get("close") or 0
        if last or prev:
            out[k] = [round(last, 2), round(prev, 2) if prev else None, v.get("oi") or 0]
    return out


class Feed:
    def __init__(self):
        self.k = None
        self.want = list(BASE)
        self.every = 15
        self.syms: list[str] = []
        self.syms_day = None
        self.pos = 0
        self.table: dict = {}
        self.building: dict = {}
        self.table_due = 0.0
        self.fails = 0
        self.nifty: dict = {}

    def connect(self) -> bool:
        if self.k is not None:
            if self.k.ib.isConnected():
                return True
            self.k.close()
            self.k = None
        from hub.sources.ibkite import IBKite
        try:
            self.k = IBKite(client_id=CLIENT_ID)
            log("IBKR connected")
            return True
        except Exception as e:  # noqa: BLE001
            log(f"IBKR not reachable ({type(e).__name__}: {str(e)[:80]})")
            self.k = None
            return False

    def disconnect(self) -> None:
        if self.k is not None:
            self.k.close()
            self.k = None

    def bars(self, contract, rng: str) -> list:
        """IBKR candles for a chart range, as the relay's Kite charts give them: [IST seconds, o, h, l, c, volume]."""
        dur, size, keep = CHART[rng]
        bs = self.k.ib.reqHistoricalData(contract, endDateTime="", durationStr=dur, barSizeSetting=size,
                                         whatToShow="TRADES", useRTH=True, formatDate=2, timeout=20) or []
        rows = [[int(b.date.timestamp()) + 19800, b.open, b.high, b.low, b.close, int(b.volume or 0)]
                for b in bs if hasattr(b.date, "timestamp")]
        if keep:
            days = sorted({datetime.fromtimestamp(r[0] - 19800, IST).date() for r in rows})[-keep:]
            rows = [r for r in rows if datetime.fromtimestamp(r[0] - 19800, IST).date() in days]
        return rows

    def chart(self, sym: str, rng: str, now: datetime) -> None:
        """A company's intraday chart the relay asked for (no Kite login), with NIFTY's line, posted to ?mode=ibchart."""
        if rng not in CHART:
            return
        try:
            c = self.k.stock(sym)
            candles = self.bars(c, rng) if c is not None else []
            nkey = ("nifty", rng)
            if self.nifty.get(nkey, (0, None))[0] < time.time() - 60:
                n = self.k.contract("NSE:NIFTY 50")
                self.nifty[nkey] = (time.time(), [[r[0], r[4]] for r in self.bars(n, rng)] if n is not None else [])
            r = post("ibchart", {"sym": sym, "range": rng, "at": now.strftime("%Y-%m-%dT%H:%M:%S"), "candles": candles,
                                 "nifty": self.nifty[nkey][1]})
            log(f"chart {sym} {rng}: {len(candles)} candles; {r.get('error') or 'ok'}")
        except Exception as e:  # noqa: BLE001
            log(f"chart {sym} {rng} not sent ({type(e).__name__}: {str(e)[:80]})")

    def cycle(self, now: datetime) -> None:
        t0 = time.time()
        q = slim(self.k.quote(self.want))
        try:
            r = post("ibsnap", {"ts": int(time.time() * 1000), "hm": now.strftime("%H:%M"), "date": now.date().isoformat(),
                                "q": q})
            self.fails = 0
            if r.get("want"):
                self.want = list(dict.fromkeys(BASE + list(r["want"])))
            self.every = max(5, min(int(r.get("every") or 15), 60))
            if r.get("error"):
                log(f"relay: {r['error']}")
            for sym, rng in (r.get("charts") or [])[:3]:
                self.chart(str(sym), str(rng), now)
        except Exception as e:  # noqa: BLE001
            self.fails += 1
            if self.fails in (1, 10) or self.fails % 60 == 0:
                log(f"strip not sent ({type(e).__name__}: {str(e)[:80]})")
        # a slice of the full company table
        if self.syms_day != now.date():
            self.syms, self.syms_day, self.pos = companies(), now.date(), 0
            self.building = {}
        if self.syms:
            part = self.syms[self.pos:self.pos + SLICE]
            self.pos += SLICE
            for k, v in slim(self.k.quote([f"NSE:{s}" for s in part])).items():
                self.building[k[4:]] = v[:2]
            if self.pos >= len(self.syms):
                self.pos = 0
                # 25 Dec 2026: each pass starts empty; before, a company IBKR stopped pricing kept its old price as current
                self.table, self.building = self.building, {}
                if time.time() >= self.table_due:
                    try:
                        r = post("ibprices", {"ts": int(time.time() * 1000), "hm": now.strftime("%H:%M"),
                                              "date": now.date().isoformat(), "p": self.table}, timeout=60)
                        log(f"company table sent: {len(self.table)} of {len(self.syms)} priced; {r.get('error') or 'ok'}")
                    except Exception as e:  # noqa: BLE001
                        log(f"company table not sent ({type(e).__name__}: {str(e)[:80]})")
                    self.table_due = time.time() + TABLE_EVERY - 60
        spent = time.time() - t0
        self.k.ib.sleep(max(0.5, self.every - spent))


def main() -> int:
    import logging
    logging.getLogger("ib_async").setLevel(logging.CRITICAL)    # IBKR's "unknown symbol" notes for odd listings
    f = Feed()
    log("price feed started")
    while True:
        now = datetime.now(IST)
        if not active(now):
            f.disconnect()
            time.sleep(60)
            continue
        if not f.connect():
            time.sleep(30)
            continue
        try:
            f.cycle(now)
        except Exception as e:  # noqa: BLE001 -- a dropped connection is retried next cycle
            log(f"cycle failed ({type(e).__name__}: {str(e)[:100]})")
            f.disconnect()
            time.sleep(10)


if __name__ == "__main__":
    raise SystemExit(main())
