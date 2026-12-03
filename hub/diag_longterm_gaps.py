"""One-off diagnostic (3 Dec 2026): why HDFC Bank, ICICI Bank, SBI, Kotak and Nestle have no 10-year record (266 of 791
companies above Rs 5,000 crore lack it), and what NSE's shareholding filing says about Asian Paints' pledge.

Prints only which fields are filled in each annual row (yes / no), the row's period and consolidation type, and
field NAMES -- never BharatStock's figures (licence; this repo's logs are public). Writes nothing.
"""
import os

from .multibagger import fetch_annual, _consolidated

SAMPLE = ["HDFCBANK", "ICICIBANK", "SBIN", "KOTAKBANK", "NESTLEIND", "TRENT", "PIDILITIND"]
WANT = ("net_profit", "revenue", "eps", "cash_flow_operating", "total_equity", "equity_attributable_to_owners")


def main() -> None:
    key = os.getenv("BHARATSTOCK_API_KEY")
    for sym in SAMPLE:
        try:
            rows = fetch_annual(sym, key)
        except Exception as exc:
            print(sym, "ERROR", str(exc)[:120])
            continue
        types = sorted({str(r.get("consolidation_type")) for r in rows})
        used = _consolidated(rows)
        print(f"\n{sym}: {len(rows)} rows, types {types}, used {len(used)}")
        for r in used[:11]:
            print("  ", r.get("period_end_date"), r.get("consolidation_type"),
                  " ".join(f"{k}={'Y' if r.get(k) not in (None, '') else '-'}" for k in WANT))
        if used:
            print("   profit-like fields:", sorted(k for k in used[0] if "profit" in k or "income" in k or "pat" in k))
    # Asian Paints' pledge, from NSE's own filing (public data)
    import re
    from . import shareholding as shp
    for sym in ("ASIANPAINT", "PIDILITIND"):
        try:
            recs = shp.fetch(shp.session(), sym)
            print(f"\n{sym}: latest filing {recs[0]['date']} promoter {recs[0]['promoter_pct']}%")
            text = shp.fetch_xbrl_text(recs[0]["xbrl"])
            for tag in sorted(set(re.findall(r"<in-bse-shp:([A-Za-z]*(?:Encumber|Pledg|NonDisposal|Lien)[A-Za-z]*)", text))):
                for ctx, val in re.findall(r"<in-bse-shp:" + tag + r'[^>]*contextRef="([^"]+)"[^>]*>([^<]*)<', text):
                    if "Promoter" in ctx or ctx in ("MainI",):
                        print("  ", tag, ctx, val)
            print("   parsed:", shp.institutional_from_text(text))
        except Exception as exc:
            print(sym, "shp ERROR", str(exc)[:150])

if __name__ == "__main__":
    main()
