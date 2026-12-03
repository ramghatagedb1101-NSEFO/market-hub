"""One-off diagnostic (3 Dec 2026): bad-loan and return-on-assets fields in banks' NSE results filings (public data),
and BharatStock annual field NAMES about assets (no figures: licence). Writes nothing."""
import os
import re

from . import nse_results as nr
from . import shareholding as shp
from .multibagger import fetch_annual, _consolidated


def main() -> None:
    s = shp.session()
    for sym in ("HDFCBANK", "SBIN", "BAJFINANCE"):
        try:
            rows = nr.filings(s, sym)
            r = sorted(rows, key=lambda x: (x["quarter"], x["broadcast"]))[-1]
            text = s.get(r["xbrl"], headers=shp.HEADERS, timeout=60).text
            print(f"\n{sym} {r['quarter']} {r['nature']}")
            tags = sorted(set(re.findall(r"<in-capmkt:([A-Za-z]*(?:Npa|NPA|NonPerforming|ReturnOnAssets|CapitalAdequacy|Cet1|Provision)[A-Za-z]*)", text)))
            for t in tags:
                vals = re.findall(r"<in-capmkt:" + t + r'\b[^>]*contextRef="([^"]+)"[^>]*>([^<]*)<', text)
                print("  ", t, vals[:3])
        except Exception as exc:
            print(sym, "ERROR", str(exc)[:150])
    key = os.getenv("BHARATSTOCK_API_KEY")
    a = _consolidated(fetch_annual("HDFCBANK", key))
    print("\nBharatStock annual field names with asset/npa/loan:",
          sorted(k for k in a[0] if any(w in k for w in ("asset", "npa", "loan", "advance", "deposit"))))
    print("filled in latest:", sorted(k for k in a[0] if any(w in k for w in ("asset", "npa", "loan", "advance")) and a[0].get(k) not in (None, "")))


if __name__ == "__main__":
    main()
