"""
Can IBKR replace Kite for the stock option screen? (18 Dec 2026; owner: "What is needed to remove the dependency for me
to login everyday" -- then "yes" to this test). Read-only, places nothing, prints no account number, own client id (31),
so the trading program (client id 11) is not touched.

For a sample of NIFTY 50 stocks (busy and thin ones): finds the stock on NSE, its option expiries and strikes, then
reads live prices for a few calls and puts near the current price on the nearest monthly expiry and reports, per stock:
whether IBKR knows the stock, the spot price, how many option prices came back with a bid and an ask, the typical
gap between bid and ask, whether IBKR gives an implied volatility, and how long it took. Run in market hours.
    /opt/trader/venv/bin/python -m trader.ibopt_check     (bt-worker-setup.yml opt_check)
"""
import math
import statistics
import time
from datetime import date

from ib_async import IB, Option, Stock

SAMPLE = ["RELIANCE", "HDFCBANK", "INFY", "TCS", "SBIN", "M&M", "BAJFINANCE", "SHRIRAMFIN", "TRENT", "JIOFIN",
          "HINDALCO", "BEL"]
STRIKES_EACH_SIDE = 3
SEARCH = {"M&M": "MAHINDRA", "BAJFINANCE": "BAJAJ FINANCE", "SHRIRAMFIN": "SHRIRAM FINANCE"}


def _ok(x) -> bool:
    return x is not None and not (isinstance(x, float) and math.isnan(x)) and x > 0


def one(ib: IB, sym: str) -> str:
    t0 = time.time()
    # IBKR spells some NSE symbols differently (18 Dec 2026: M&M, BAJFINANCE, SHRIRAMFIN unknown as typed): try the
    # usual variants, then IBKR's own search, and report which spelling worked
    stk = None
    for cand in dict.fromkeys([sym, sym[:9], sym.replace("&", "_"), sym.replace("&", "")]):
        q = [c for c in ib.qualifyContracts(Stock(cand, "NSE", "INR")) if c and c.conId]
        if q:
            stk = q[0]
            break
    if stk is None:
        for term in (sym, SEARCH.get(sym, "")):
            found = [d.contract for d in (ib.reqMatchingSymbols(term) or []) if term
                     and d.contract.secType == "STK" and d.contract.primaryExchange == "NSE"]
            if found:
                stk = found[0]
                ib.qualifyContracts(stk)
                break
    if stk is None or not stk.conId:
        return f"{sym:11s} IBKR does not know this stock on NSE (tried {sym}, {sym[:9]}, search)"
    tk = ib.reqMktData(stk, "", False, False)
    ib.sleep(2)
    spot = tk.last if _ok(tk.last) else tk.close
    ib.cancelMktData(stk)
    params = [p for p in ib.reqSecDefOptParams(stk.symbol, "", "STK", stk.conId) if p.exchange == "NSE"]
    if not params:
        return f"{sym:11s} ({stk.symbol}) spot {spot}: no NSE options found"
    p = params[0]
    today = date.today().strftime("%Y%m%d")
    exps = sorted(e for e in p.expirations if e >= today)
    if not exps or not _ok(spot):
        return f"{sym:11s} ({stk.symbol}) spot {spot}: expiries {exps[:3]} (no usable spot)"
    exp = exps[0]
    strikes = sorted(p.strikes, key=lambda k: abs(k - spot))[: STRIKES_EACH_SIDE * 2]
    opts = [Option(stk.symbol, exp, k, r, "NSE", tradingClass=p.tradingClass, multiplier=p.multiplier, currency="INR")
            for k in sorted(strikes) for r in ("C", "P")]
    opts = [o for o in ib.qualifyContracts(*opts) if o.conId]
    tks = [ib.reqMktData(o, "106", False, False) for o in opts]    # 106: option implied volatility
    ib.sleep(4)
    quoted = [t for t in tks if _ok(t.bid) and _ok(t.ask)]
    spreads = [(t.ask - t.bid) / ((t.ask + t.bid) / 2) * 100 for t in quoted]
    ivs = [t for t in tks if t.modelGreeks and _ok(t.modelGreeks.impliedVol)]
    last = [t for t in tks if _ok(t.last) or _ok(t.close)]
    kinds = sorted({t.marketDataType for t in tks})
    for o in opts:
        ib.cancelMktData(o)
    ex = quoted[0] if quoted else None
    return (f"{sym:11s} ({stk.symbol}) spot {spot:,.2f} · expiry {exp} ({len(exps)} expiries, {len(p.strikes)} strikes) · "
            f"{len(quoted)}/{len(opts)} with bid+ask, {len(last)}/{len(opts)} with a last/close, {len(ivs)} with IV · "
            f"median spread {statistics.median(spreads):.1f}%" if spreads else
            f"{sym:11s} ({stk.symbol}) spot {spot:,.2f} · expiry {exp} · 0/{len(opts)} with bid+ask, "
            f"{len(last)} with a last/close") + \
           (f" · e.g. {ex.contract.right}{ex.contract.strike:g} {ex.bid}/{ex.ask}" if ex else "") + \
           f" · data type {kinds} · {time.time() - t0:.1f}s"


def main() -> int:
    ib = IB()
    try:
        ib.connect("127.0.0.1", 4002, clientId=31, timeout=20, readonly=True)   # 9 ibcheck, 11 trading program, 19 ordertest, 23 recorder
    except Exception as e:                                       # noqa: BLE001
        print(f"IBKR: gateway not reachable ({type(e).__name__})")
        return 1
    acc = ib.managedAccounts()
    if not acc or not all(a.startswith("DU") for a in acc):
        print("IBKR: not a paper account; stopping")
        ib.disconnect()
        return 1
    ib.reqMarketDataType(1)       # live; IBKR falls back to frozen (2) / delayed (3) and says so in marketDataType
    print(f"IBKR option test, {time.strftime('%a %d %b %Y %H:%M')} IST (data type 1 live, 2 frozen, 3 delayed)")
    t0 = time.time()
    for s in SAMPLE:
        try:
            print(one(ib, s), flush=True)
        except Exception as e:                                   # noqa: BLE001
            print(f"{s:11s} error {type(e).__name__}: {str(e)[:120]}", flush=True)
    print(f"total {time.time() - t0:.0f}s for {len(SAMPLE)} stocks")
    ib.disconnect()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
