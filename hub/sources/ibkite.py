"""
NSE prices from the IBKR paper account, in Kite's shapes (23 Dec 2026; owner: "What is needed to remove the dependency
for me to login everyday", then "go ahead" to option A: every NSE price from IBKR, Kite only for what IBKR lacks).

IBKR's gateway runs on the trading machine (market-hub-trader) and stays signed in by itself, so nothing here needs the
owner's daily Kite login. A GitHub job reaches it through an SSH tunnel (infra/ib_tunnel.sh: 127.0.0.1:4002 on the
runner -> the gateway's own 127.0.0.1:4002). Read-only connection, own client id (41), paper accounts (DU...) only.

IBKite answers the calls rg/market_data.py and hub/ make on Kite, with Kite's field names, so the screen's logic does
not change with the source:
  instruments(exch)  Kite's public instrument list (api.kite.trade/instruments/<exch>: no login needed), cached a day
  quote / ltp / ohlc {"NSE:RELIANCE": {"last_price", "ohlc": {...}, "depth": {"buy": [{price}], "sell": [...]}, "oi",
                     "volume", "instrument_token"}}; NSE shares, NSE indices (NIFTY 50, NIFTY BANK, INDIA VIX) and NFO
                     options / futures. Not BSE, MCX or currency: IBKR has none of those for this account.
  historical_data    daily candles of an NSE share or index
  basket_order_margins  not offered (IBKR has no Kite-style margin call): callers fall back to their own estimate.

IBKR streams at most about 100 prices at a time for the whole account (the trading program uses some), so quotes are
read in rounds of IB_BATCH (40): ask, wait until each has its prices (at most IB_WAIT seconds), let go, next round. Every
price asked for is read; the limit only sets how many at once.
"""
from __future__ import annotations

import csv
import io
import math
import os
import pickle
import time
from datetime import date, datetime, timedelta, timezone

import requests

from .. import config

HOST = os.getenv("IB_HOST", "127.0.0.1")
PORT = int(os.getenv("IB_PORT", "4002"))
CLIENT_ID = int(os.getenv("IB_CLIENT_ID", "41"))   # 9 ibcheck, 11 trading program, 19 ordertest, 23 recorder, 31 ibopt_check
BATCH = int(os.getenv("IB_BATCH", "40"))
WAIT = float(os.getenv("IB_WAIT", "4"))
LIST_URL = "https://api.kite.trade/instruments/{}"
CACHE_DIR = config.REPO / ".cache" / "kite_instruments"
IST = timezone(timedelta(hours=5, minutes=30))
INDEX = {"NIFTY 50": "NIFTY50", "NIFTY BANK": "BANKNIFTY", "INDIA VIX": "INDIAVIX", "NIFTY FIN SERVICE": "FINNIFTY",
         "NIFTY MID SELECT": "MIDCPNIFT"}
OPT_INDEX = {"NIFTY": "NIFTY50", "BANKNIFTY": "BANKNIFTY", "FINNIFTY": "FINNIFTY", "MIDCPNIFTY": "MIDCPNIFT"}
stats = {"quote_keys": 0, "priced": 0, "rounds": 0, "unknown": 0, "retried": 0, "seconds": 0.0}


def _ok(x) -> bool:
    return x is not None and not (isinstance(x, float) and math.isnan(x)) and x > 0


def _num(x, default=0):
    return x if _ok(x) else default


def ib_names(sym: str) -> list[str]:
    """IBKR's spellings to try for an NSE symbol (18 Dec 2026 test: M&M is MM, BAJFINANCE is BAJFINANC, SHRIRAMFIN is
    SHRIRAMFI -- no '&', at most 9 letters)."""
    base = sym.replace("&", "")
    return list(dict.fromkeys([base[:9], sym[:9], base.replace("-", "")[:9], sym.replace("&", "_")[:9], sym]))


def instruments(exchange: str) -> list[dict]:
    """Kite's instrument list for an exchange (NSE, NFO, BSE...), from its public file. Same row shape as
    KiteConnect.instruments(): expiry a date, strike a float, lot_size and instrument_token ints."""
    day = datetime.now(IST).date()
    path = CACHE_DIR / f"{exchange}_{day.isoformat()}.pkl"
    try:
        return pickle.loads(path.read_bytes())
    except (OSError, pickle.PickleError, EOFError):
        pass
    r = requests.get(LIST_URL.format(exchange), timeout=60)
    r.raise_for_status()
    rows = []
    for x in csv.DictReader(io.StringIO(r.text)):
        exp = x.get("expiry") or ""
        rows.append({"instrument_token": int(x["instrument_token"]), "exchange_token": x.get("exchange_token"),
                     "tradingsymbol": x["tradingsymbol"], "name": (x.get("name") or "").strip('"'),
                     "last_price": float(x.get("last_price") or 0),
                     "expiry": date.fromisoformat(exp) if exp else "",
                     "strike": float(x.get("strike") or 0), "tick_size": float(x.get("tick_size") or 0),
                     "lot_size": int(float(x.get("lot_size") or 0)), "instrument_type": x.get("instrument_type"),
                     "segment": x.get("segment"), "exchange": x.get("exchange")})
    if rows:
        try:
            CACHE_DIR.mkdir(parents=True, exist_ok=True)
            path.write_bytes(pickle.dumps(rows))
            for old in CACHE_DIR.glob(f"{exchange}_*.pkl"):
                if old != path:
                    old.unlink(missing_ok=True)
        except OSError:
            pass
    return rows


class IBKite:
    """Kite-shaped, read-only price client over the IBKR gateway. See the module note."""

    def __init__(self, host: str = HOST, port: int = PORT, client_id: int = CLIENT_ID, timeout: float = 20):
        from ib_async import IB
        self.ib = IB()
        self.ib.connect(host, port, clientId=client_id, timeout=timeout, readonly=True)
        acc = self.ib.managedAccounts()
        if not acc or not all(a.startswith("DU") for a in acc):
            self.ib.disconnect()
            raise RuntimeError("IBKR: not a paper account")
        self.ib.reqMarketDataType(1)       # live; IBKR falls back to frozen after hours by itself
        self._errors: dict[int, int] = {}
        self.ib.errorEvent += self._on_error
        self._stock: dict[str, object] = {}
        self._chain: dict[tuple, dict] = {}
        self._rows: dict[str, dict] = {}
        self._by_token: dict[int, dict] = {}

    # ---- plumbing --------------------------------------------------------------------------------------------
    def _on_error(self, req_id, code, msg, contract=None):
        if contract is not None and getattr(contract, "conId", 0):
            self._errors[contract.conId] = code

    def close(self) -> None:
        try:
            self.ib.disconnect()
        except Exception:      # noqa: BLE001
            pass

    def _row(self, exchange: str, tradingsymbol: str) -> dict | None:
        if not self._rows.get(exchange):
            rows = instruments(exchange)
            self._rows[exchange] = {r["tradingsymbol"]: r for r in rows}
            for r in rows:
                self._by_token[r["instrument_token"]] = r
        return self._rows[exchange].get(tradingsymbol)

    def stock(self, sym: str):
        """The qualified IBKR share contract for an NSE symbol, or None."""
        if sym in self._stock:
            return self._stock[sym]
        from ib_async import Stock
        found = None
        for cand in ib_names(sym):
            q = [c for c in self.ib.qualifyContracts(Stock(cand, "NSE", "INR")) if c and c.conId]
            if q:
                found = q[0]
                break
        self._stock[sym] = found
        return found

    def _index(self, name: str):
        from ib_async import Index
        key = "IDX:" + name
        if key not in self._stock:
            sym = INDEX.get(name)
            q = [c for c in self.ib.qualifyContracts(Index(sym, "NSE", "INR")) if c and c.conId] if sym else []
            self._stock[key] = q[0] if q else None
        return self._stock[key]

    def _derivs(self, name: str, expiry: date, kind: str) -> dict:
        """{(strike, right) or 'FUT': contract} for one underlying and expiry: one IBKR request for the whole chain."""
        key = (name, expiry, kind)
        if key in self._chain:
            return self._chain[key]
        from ib_async import Future, Option
        out = {}
        if name in OPT_INDEX:
            syms = [OPT_INDEX[name]]
        else:
            stk = self.stock(name)
            syms = [stk.symbol] if stk else []
        for sym in syms:
            ask = (Option(sym, expiry.strftime("%Y%m%d"), exchange="NSE", currency="INR") if kind == "OPT"
                   else Future(sym, expiry.strftime("%Y%m%d"), exchange="NSE", currency="INR"))
            try:
                details = self.ib.reqContractDetails(ask)
            except Exception:  # noqa: BLE001
                details = []
            for d in details or []:
                c = d.contract
                out["FUT" if kind == "FUT" else (float(c.strike), "CE" if c.right == "C" else "PE")] = c
            if out:
                break
        self._chain[key] = out
        return out

    def contract(self, key):
        """IBKR contract for a Kite key ("NSE:RELIANCE", "NSE:NIFTY 50", "NFO:RELIANCE26DEC1210CE", or a Kite token)."""
        if isinstance(key, int) or (isinstance(key, str) and key.isdigit()):
            self._row("NSE", "")
            self._row("NFO", "")
            r = self._by_token.get(int(key))
            if not r:
                return None
            key = f"{r['exchange']}:{r['tradingsymbol']}"
        exch, _, ts = str(key).partition(":")
        if exch == "NSE":
            if ts in INDEX:
                return self._index(ts)
            return self.stock(ts)
        if exch == "NFO":
            r = self._row("NFO", ts)
            if not r or not r.get("expiry"):
                return None
            if r["instrument_type"] == "FUT":
                return self._derivs(r["name"], r["expiry"], "FUT").get("FUT")
            return self._derivs(r["name"], r["expiry"], "OPT").get((float(r["strike"]), r["instrument_type"]))
        return None                       # BSE, MCX, CDS: not on this IBKR account

    # ---- Kite-shaped calls -----------------------------------------------------------------------------------
    def instruments(self, exchange=None):
        return instruments(exchange or "NSE")

    def quote(self, *instruments_):
        keys = []
        for i in instruments_:
            keys.extend(i if isinstance(i, (list, tuple, set)) else [i])
        t0 = time.time()
        stats["quote_keys"] += len(keys)
        want = []
        for k in dict.fromkeys(keys):
            c = self.contract(k)
            if c is None:
                stats["unknown"] += 1
            else:
                want.append((k, c))
        out: dict = {}
        batch = BATCH
        while want:
            part, want = want[:batch], want[batch:]
            stats["rounds"] += 1
            tks = [(k, c, self.ib.reqMktData(c, "101" if c.secType == "OPT" else "", False, False)) for k, c in part]
            end = time.time() + WAIT
            while time.time() < end:
                self.ib.sleep(0.25)
                if all(_ready(t) for _, _, t in tks):
                    break
            self.ib.sleep(0.25)                   # late ticks (open interest arrives last)
            again = []
            for k, c, t in tks:
                self.ib.cancelMktData(c)
                if self._errors.pop(c.conId, None) == 101 and not _ready(t):   # 101: too many prices at once
                    again.append((k, c))
                    continue
                out[k] = _kite_row(k, t, self._token_of(k))
                if _ok(out[k]["last_price"]):
                    stats["priced"] += 1
            if again:
                stats["retried"] += len(again)
                batch = max(5, batch // 2)
                want = again + want
        stats["seconds"] += time.time() - t0
        return out

    def ltp(self, *instruments_):
        return {k: {"instrument_token": v["instrument_token"], "last_price": v["last_price"]}
                for k, v in self.quote(*instruments_).items()}

    def ohlc(self, *instruments_):
        return {k: {"instrument_token": v["instrument_token"], "last_price": v["last_price"], "ohlc": v["ohlc"]}
                for k, v in self.quote(*instruments_).items()}

    def _token_of(self, key) -> int:
        exch, _, ts = str(key).partition(":")
        r = self._row(exch, ts) if exch in ("NSE", "NFO") else None
        return r["instrument_token"] if r else 0

    def historical_data(self, instrument_token, from_date, to_date, interval="day", **_):
        """Daily candles of an NSE share or index, Kite's row shape. Only "day" is offered."""
        if interval != "day":
            raise ValueError("IBKite.historical_data: only daily candles")
        self._row("NSE", "")
        r = self._by_token.get(int(instrument_token))
        if not r:
            return []
        c = self.contract(f"NSE:{r['tradingsymbol']}")
        if c is None:
            return []
        start = from_date.date() if isinstance(from_date, datetime) else from_date
        end = to_date.date() if isinstance(to_date, datetime) else to_date
        days = max((date.today() - start).days + 1, 2)
        dur = f"{days} D" if days <= 365 else f"{math.ceil(days / 365)} Y"
        bars = self.ib.reqHistoricalData(c, endDateTime="", durationStr=dur, barSizeSetting="1 day",
                                         whatToShow="TRADES", useRTH=True, formatDate=1) or []
        out = []
        for b in bars:
            d = b.date if isinstance(b.date, date) else b.date.date()
            if start <= d <= end:
                out.append({"date": datetime(d.year, d.month, d.day, tzinfo=IST), "open": b.open, "high": b.high,
                            "low": b.low, "close": b.close, "volume": int(b.volume or 0)})
        return out

    def basket_order_margins(self, *_a, **_k):
        raise NotImplementedError("IBKR has no Kite-style margin call")


def _ready(t) -> bool:
    c = t.contract
    have_px = (_ok(t.bid) and _ok(t.ask)) or _ok(t.last)
    if c.secType == "OPT":
        return have_px and _ok(_oi(t))
    return have_px and _ok(t.close)


def _oi(t):
    for v in (getattr(t, "callOpenInterest", None), getattr(t, "putOpenInterest", None),
              getattr(t, "futuresOpenInterest", None)):
        if _ok(v):
            return v
    return 0


def _kite_row(key, t, token: int) -> dict:
    last = t.last if _ok(t.last) else (t.close if _ok(t.close) else 0)
    return {"instrument_token": token, "last_price": last,
            "ohlc": {"open": _num(t.open), "high": _num(t.high), "low": _num(t.low), "close": _num(t.close)},
            "depth": {"buy": [{"price": _num(t.bid), "quantity": int(_num(t.bidSize))}],
                      "sell": [{"price": _num(t.ask), "quantity": int(_num(t.askSize))}]},
            "oi": int(_oi(t)), "volume": int(_num(t.volume)), "source": "ibkr", "data_type": t.marketDataType}


_CLIENT = None


def connect() -> IBKite | None:
    """The job's one IBKR price client, or None when the gateway cannot be reached (no tunnel, gateway restarting)."""
    global _CLIENT
    if _CLIENT is None:
        try:
            _CLIENT = IBKite()
        except Exception as e:  # noqa: BLE001
            print(f"[IBKR] prices not available ({type(e).__name__}: {str(e)[:100]})")
            _CLIENT = False
    return _CLIENT or None


def quote_client():
    """The price client a job should use (23 Dec 2026): IBKR in market hours and whenever there is no Kite login (when the
    tunnel is up: IB_PORT set by infra/ib_tunnel.sh), else Kite; PRICE_SOURCE=ibkr / kite forces one. Raises when neither
    is available, as kite.client() did without a login."""
    src = os.getenv("PRICE_SOURCE", "auto").lower()
    has_kite = bool(os.getenv("KITE_ACCESS_TOKEN")) and src != "ibkr"
    if src == "ibkr" or (src == "auto" and os.getenv("IB_PORT") and (in_session() or not has_kite)):
        ib = connect()
        if ib is not None:
            print("  [PRICES] from IBKR")
            return ib
    if not has_kite:
        raise RuntimeError("no prices: no IBKR connection and no Kite login today")
    from .kite import PacedKite
    k = PacedKite(api_key=os.getenv("KITE_API_KEY", ""))
    k.set_access_token(os.environ["KITE_ACCESS_TOKEN"])
    return k


def in_session(now: datetime | None = None) -> bool:
    from .. import holidays
    now = now or datetime.now(IST)
    return holidays.is_session(now.date()) and (9, 15) <= (now.hour, now.minute) < (15, 31)


def probe(symbols: list[str]) -> int:
    """Live check of the whole route for a few stocks (diag: python -m hub.sources.ibkite RELIANCE TCS ...)."""
    k = connect()
    if k is None:
        return 1
    t0 = time.time()
    for term in ("INDIA VIX", "INDIAVIX", "VIX"):
        hits = [f"{d.contract.symbol}/{d.contract.secType}/{d.contract.primaryExchange or d.contract.exchange}"
                for d in (k.ib.reqMatchingSymbols(term) or [])]
        print(f"search {term!r}: {hits[:8]}")
    q = k.quote(["NSE:NIFTY 50", "NSE:NIFTY BANK", "NSE:INDIA VIX"] + [f"NSE:{s}" for s in symbols])
    for key, v in q.items():
        print(f"{key:18s} last {v['last_price']:>10,.2f}  prev close {v['ohlc']['close']:>10,.2f}  type {v['data_type']}")
    nfo = instruments("NFO")
    today = date.today()
    for s in symbols:
        opts = [r for r in nfo if r["name"] == s and r["instrument_type"] in ("CE", "PE") and r["expiry"]
                and r["expiry"] >= today]
        if not opts:
            print(f"{s}: no options in Kite's list")
            continue
        exp = min(r["expiry"] for r in opts)
        legs = [f"NFO:{r['tradingsymbol']}" for r in opts if r["expiry"] == exp]
        t1 = time.time()
        lq = k.quote(legs)
        rows = list(lq.values())
        two = sum(1 for v in rows if v["depth"]["buy"][0]["price"] > 0 and v["depth"]["sell"][0]["price"] > 0)
        oi = sum(1 for v in rows if v["oi"] > 0)
        top = max(lq.items(), key=lambda kv: kv[1]["oi"], default=(None, None))
        print(f"{s}: expiry {exp}, {len(legs)} options, {len(rows)} answered, {two} with bid+ask, {oi} with open interest"
              f" (largest {top[0]} {top[1]['oi'] if top[1] else 0:,}), lot {opts[0]['lot_size']}, {time.time() - t1:.1f}s")
    print(f"stats {stats}; total {time.time() - t0:.0f}s")
    k.close()
    return 0


if __name__ == "__main__":
    import sys
    raise SystemExit(probe(sys.argv[1:] or ["RELIANCE", "SBIN", "BEL"]))
