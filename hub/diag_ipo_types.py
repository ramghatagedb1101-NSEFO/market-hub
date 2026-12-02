"""Probe (3 Dec 2026): the kinds of issue in NSE's past-issues list (securityType), so bond and fund issues stay out of
the IPO list."""
import collections
import json

from . import shareholding as shp

if __name__ == "__main__":
    s = shp.session()
    r = s.get("https://www.nseindia.com/api/public-past-issues", headers={**shp.HEADERS, "Accept": "application/json"}, timeout=60)
    rows = r.json()
    print(collections.Counter(str(x.get("securityType")) for x in rows))
    for x in rows:
        if x.get("symbol") in ("PFC2026", "MAHACOAL", "AIRPRO") or "2026" in str(x.get("symbol")):
            print(json.dumps(x))
    print(json.dumps([x for x in rows if str(x.get("securityType")) not in ("Equity", "SME")][:8]))
