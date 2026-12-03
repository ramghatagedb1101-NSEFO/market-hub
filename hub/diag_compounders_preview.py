"""Preview (3 Dec 2026): the Compounders list under the new rules (steadiness, banks, lenders), before it goes live.

Reads the published library, reads annual results again for every company worth Rs 5,000 crore or more (about 800
BharatStock requests, inside the day's budget) and works out the long-term measures with the new code, reads each
bank's bad loans from its NSE filing (free), then builds the list the old way and the new way. Prints symbols, scores
and derived measures only (no BharatStock figures: licence). Momentum is left neutral (no price files here).
Writes nothing.
"""
import os
from datetime import date

from . import library as lib
from . import nse_results as nr
from . import shareholding as shp
from . import shortlist as sl
from .multibagger import fetch_annual

FAMOUS = ("PIDILITIND", "DMART", "HINDUNILVR", "POLYCAB", "PERSISTENT", "TITAN", "ASIANPAINT", "HDFCBANK", "ICICIBANK",
          "SBIN", "KOTAKBANK", "AXISBANK", "BAJFINANCE", "NESTLEIND", "TRENT", "GESHIP", "IOC", "NATIONALUM", "SCI",
          "HEROMOTOCO", "CAPLIPOINT", "GLAXO", "ZENSARTECH", "FSL")


def main() -> None:
    key = os.getenv("BHARATSTOCK_API_KEY")
    payload, _ = lib.fetch_existing()
    stocks = [s for s in payload.get("stocks") or [] if s.get("cells")]
    cls, industries, names = payload.get("cls") or {}, payload.get("industries") or {}, payload.get("names") or {}
    val = lambda s, k: ((s.get("cells") or {}).get(k) or {}).get("value")
    today = date.today()
    big = [s for s in stocks if (val(s, "market_value_bucket") or 0) >= 5000]
    n_req = 0
    for s in big:
        try:
            lt = lib.longterm_values(fetch_annual(s["symbol"], key))
            n_req += 1
        except Exception as exc:
            print("annual", s["symbol"], str(exc)[:80])
            continue
        cells = s["cells"]
        for k in ("rev_cagr_5y", "profit_cagr_5y", "profit_cagr_10y", "eps_cagr_5y", "profitable_share_10y",
                  "cfo_positive_share_10y", "cfo_to_pat_5y", "roe_avg_5y", "roe_min_5y", "profit_up_share_10y",
                  "profit_worst_fall_10y", "roa", "profit_years_10y"):
            cells[k] = {"value": lt.get(k)}
    banks = [s for s in big if len(cls.get(s["symbol"]) or []) > 1 and cls[s["symbol"]][1] == "Banks"]
    sess = shp.session()
    for s in banks:
        try:
            chk = nr.verify(sess, s["symbol"], {})
            s.setdefault("check", {})["bank"] = chk.get("bank")
            b = chk.get("bank") or {}
            print(f"bank {s['symbol']}: gross {b.get('gnpa')} net {b.get('nnpa')} roa {val(s, 'roa') and round(val(s, 'roa'), 2)} "
                  f"roe5 {val(s, 'roe_avg_5y') and round(val(s, 'roe_avg_5y'), 1)} 10y {val(s, 'profitable_share_10y')}")
        except Exception as exc:
            print("bank", s["symbol"], str(exc)[:80])
    print(f"\nannual results read for {n_req} of {len(big)} companies; banks {len(banks)}")
    have = sum(1 for s in big if val(s, "profitable_share_10y") is not None)
    print(f"with a 10-year record now: {have} of {len(big)} (was 525)")
    new = sl.build(stocks, {}, industries, {}, {}, today, names, cls)
    for label, L in (("NEW (momentum neutral)", new),):
        C = L["compounders"]
        print(f"\n{label}: {C['ranked']} pass")
        for x in C["top"] + C["next"] + [a for a in C["all"] if not a.get("rank")][:0]:
            print(f"  #{x['rank']:>2} {x['symbol']:<12} {x['score']:>3}  {(x.get('group') or x['industry'])[:28]:<28} {'; '.join(x['why'][:2])[:110]}"
                  + (f"  [watch: {x['watch'][0][:60]}]" if x['watch'] else ""))
    pos = {x["symbol"]: (x["rank"], x["score"]) for x in new["compounders"]["all"]}
    print("\nNamed companies under the new rules:")
    by = {s["symbol"]: s for s in stocks}
    for sym in FAMOUS:
        s = by.get(sym)
        if not s:
            continue
        v = lambda k, s=s: val(s, k)
        fin = "financial" in (industries.get(sym) or "").lower()
        bank = (s.get("check") or {}).get("bank") or {} if sym in {b["symbol"] for b in banks} else None
        failed = [n for n, r in sl.compounder_rules(v, bank, fin) if not r(v)]
        where = f"rank {pos[sym][0]} score {pos[sym][1]}" if sym in pos and pos[sym][0] else (
            f"passes, held back (industry limit) score {pos[sym][1]}" if sym in pos else "fails: " + "; ".join(failed)[:150])
        print(f"  {sym:<11} years {v('profit_years_10y')} up-years {v('profit_up_share_10y') and round(v('profit_up_share_10y'))}% worst {v('profit_worst_fall_10y') and round(v('profit_worst_fall_10y'))}%  {where}")


if __name__ == "__main__":
    main()
