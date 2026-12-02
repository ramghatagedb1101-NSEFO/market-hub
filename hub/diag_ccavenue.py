"""Probe (3 Dec 2026): NSE's corporate-action records around AvenuesAI (CCAVENUE, formerly INFIBEAM), whose price went
from 13.83 (12 Oct 2026) to 130.05 (19 Oct 2026) with no split or consolidation on record; and every consolidation or
split NSE lists for Sep-Nov 2026, to see the wording and which symbol it is filed under (diag.yml; NSE blocks the laptop)."""
import json
from datetime import date

from . import corporate_actions as ca
from . import shareholding as shp

if __name__ == "__main__":
    s = shp.session()
    rows = ca.fetch_bulk(s, date(2026, 9, 1), date(2026, 11, 30))
    out = {"companies": len(rows), "avenues": {}, "splits": []}
    for sym, recs in rows.items():
        for r in recs:
            subj = r.get("subject") or ""
            if sym in ("CCAVENUE", "INFIBEAM") or "avenue" in (r.get("comp") or "").lower():
                out["avenues"].setdefault(sym, []).append({k: r.get(k) for k in ("comp", "subject", "exDate", "series")})
            if any(w in subj.lower() for w in ("split", "consolidat", "sub-division", "subdivision", "face value")):
                out["splits"].append({"sym": sym, "subject": subj, "exDate": r.get("exDate"),
                                      "factor": [f for _, f in ca.price_factors([r])]})
    for sym in ("CCAVENUE", "INFIBEAM"):
        try:
            out["one_" + sym] = [{k: r.get(k) for k in ("subject", "exDate")} for r in ca.fetch(s, sym)][:15]
        except Exception as e:                      # noqa: BLE001
            out["one_" + sym] = str(e)[:120]
    print(json.dumps(out, indent=1))
