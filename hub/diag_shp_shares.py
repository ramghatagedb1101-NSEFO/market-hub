"""One-off diagnostic (3 Dec 2026): the total share count in NSE shareholding XBRL filings (public data), to give a
market value to companies the paid source has no results for; and why Abbott India's newest record read 2018. Writes nothing."""
from . import shareholding as shp


def main() -> None:
    s = shp.session()
    for sym in ("ABBOTINDIA", "RELIANCE", "BAJAJHLDNG", "GODIGIT", "HDFCBANK", "BAYERCROP", "CANHLIFE"):
        try:
            recs = shp.fetch(s, sym)
            print(f"\n{sym}: {len(recs)} quarter records, newest {[str(r['date']) for r in recs[:3]]}")
            if recs:
                inst = shp.institutional_from_text(shp.fetch_xbrl_text(recs[0]["xbrl"]))
                print("   total shares:", inst.get("_total_shares"), "fii", inst.get("fii_holding"))
        except Exception as exc:
            print(sym, "ERROR", str(exc)[:200])
    r = s.get(shp.API.format(sym="ABBOTINDIA"), headers=shp.HEADERS, timeout=20)
    rows = r.json() if r.status_code == 200 else []
    print("\nABBOTINDIA raw rows:", len(rows))
    for row in sorted(rows, key=lambda x: str(x.get("broadcastDate")), reverse=True)[:6]:
        print("  ", {k: row.get(k) for k in ("date", "pr_and_prgrp", "public_val", "broadcastDate", "submissionDate")})


if __name__ == "__main__":
    main()
