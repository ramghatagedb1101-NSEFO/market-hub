"""Probe (3 Dec 2026): the free NSE sources for the market screens the owner chose (52-week lists, price alerts, corporate
actions calendar, sector and index performance, IPOs, circuits, results season): file shapes and a few rows each, so the
code is written against what NSE really serves (diag.yml; NSE blocks the laptop). Prints shapes and counts only."""
import csv
import io
import json
from datetime import date, timedelta

from . import corporate_actions as ca
from . import shareholding as shp

UA = dict(shp.HEADERS)


def head_csv(s, url, n=4):
    try:
        r = s.get(url, headers=UA, timeout=40)
        out = {"status": r.status_code, "bytes": len(r.content)}
        if r.status_code == 200:
            rows = list(csv.reader(io.StringIO(r.text)))
            out.update({"rows": len(rows), "head": rows[:n]})
        return out
    except Exception as e:                               # noqa: BLE001
        return {"error": str(e)[:150]}


def api(s, path):
    try:
        r = s.get("https://www.nseindia.com/api/" + path, headers={**UA, "Accept": "application/json"}, timeout=40)
        out = {"status": r.status_code}
        if r.status_code == 200:
            j = r.json()
            if isinstance(j, list):
                out.update({"len": len(j), "first": j[:2]})
            elif isinstance(j, dict):
                out.update({"keys": list(j)[:15], "sample": {k: (v[:2] if isinstance(v, list) else v) for k, v in list(j.items())[:4]}})
        return out
    except Exception as e:                               # noqa: BLE001
        return {"error": str(e)[:150]}


if __name__ == "__main__":
    s = shp.session()
    out = {}
    try:
        r = s.get("https://www.nseindia.com/api/corporates-financial-results?index=equities&period=Quarterly",
                  headers={**UA, "Accept": "application/json"}, timeout=40)
        j = r.json() if r.status_code == 200 else None
        out["results_list"] = {"status": r.status_code, "len": len(j) if isinstance(j, list) else None,
                               "first": j[:2] if isinstance(j, list) else str(j)[:300]}
    except Exception as e:                               # noqa: BLE001
        out["results_list"] = {"error": str(e)[:150]}
    for back in range(0, 6):
        d = date.today() - timedelta(days=back)
        k = d.strftime("%d%m%Y")
        r = head_csv(s, f"https://nsearchives.nseindia.com/content/indices/ind_close_all_{k}.csv", 3)
        if r.get("status") == 200:
            out["index_close"] = dict(r, day=k)
            break
    for back in range(0, 6):
        k = (date.today() - timedelta(days=back)).strftime("%d%m%Y")
        r = head_csv(s, f"https://nsearchives.nseindia.com/content/equities/sec_list_{k}.csv", 4)
        if r.get("status") == 200:
            out["price_band"] = dict(r, day=k)
            break
    for back in range(0, 6):
        k = (date.today() - timedelta(days=back)).strftime("%d%m%Y")
        r = head_csv(s, f"https://nsearchives.nseindia.com/products/content/sec_bhavdata_full_{k}.csv", 2)
        if r.get("status") == 200:
            out["bhav_full_head"] = r["head"][:1]
            break
    for name in ("ind_nifty50list", "ind_niftyitlist", "ind_niftybanklist", "ind_niftypharmalist"):
        out["const_nsearchives_" + name] = head_csv(s, f"https://nsearchives.nseindia.com/content/indices/{name}.csv", 2)
        out["const_niftyindices_" + name] = head_csv(s, f"https://www.niftyindices.com/IndexConstituent/{name}.csv", 2)
    for p in ("ipo-current-issue", "all-upcoming-issues?category=ipo", "public-past-issues",
              "live-analysis-price-band-hitter", "live-analysis-variations?index=gainers", "event-calendar"):
        out["api_" + p] = api(s, p)
    try:
        rows = ca.fetch_bulk(s, date.today(), date.today() + timedelta(days=45))
        subj = [r.get("subject") for v in rows.values() for r in v]
        out["ca_ahead"] = {"companies": len(rows), "actions": len(subj), "sample": subj[:12],
                           "keys": list(next(iter(rows.values()))[0].keys()) if rows else []}
    except Exception as e:                               # noqa: BLE001
        out["ca_ahead"] = {"error": str(e)[:150]}
    for k, v in out.items():                             # one line per source, each kept short
        print(k, json.dumps(v, default=str)[:2500])
