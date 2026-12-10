"""
Insights (16 Oct 2026): the free features from the owner's "borrow from the world's best apps" list, built after
the morning library run (library.yml step) into ONE file, docs/data/insights.json -> the private repo's site/
(hub/site_data.py), read by the dashboard and the phone through the relay after sign-in.

  risk        ASM (long/short term) and GSM surveillance stages, F&O ban list            NSE, free
  pledge      promoter shares pledged, latest disclosure and whether it rose             NSE pledge disclosures
  calendar    board meetings in the next 45 days (results dates)                          NSE
  filings     announcements of the last 3 days                                            NSE
  insider     promoter / director market buys and sells over 180 days, per followed company   BSE insider file (PIT)
  positions   FII, DII, Pro and Client index futures and options positions, last 60 days  NSE participant-wise OI
  spikes      volume 3x its 20-day average with high delivery                             NSE daily price file
  movers      every company's day / week / month / quarter / year change, and its size group  NSE daily price file + library
  indices     broad, sector and other NSE indices: day to year change, P/E, members        NSE daily index file, member lists
  ipos        issues open, coming, just closed, and listed in the last year (issue price, first-day close, now)   NSE
  circuits    companies that hit their upper or lower price band in the last session      NSE price-band hitters
  corp_actions  dividends, splits, bonuses, rights, buybacks: ex-dates 10 days back to 60 ahead   NSE corporate actions
  results_season  the latest quarter's results so far: profit and revenue growth on a year ago, who is still due   library
  heatmap     750 largest companies: industry, size, day / 1-month / from 52-week high   library + price file
  grades      A+ to F per factor within the company's industry                            library (same factors as the dashboard)
  valuation   P/E against its industry's quartiles and its own stored history             library
  superstars  registry investors' holdings by investor                                    library's filing matches
  iv          index option prices (day-before ATM straddle) over 3 years, and today's rank   private expiry history
  alerts      52-week highs/lows, 200-day crossings, results filed, insider buys/sells, saved-screen
              entries and exits, new surveillance flags -- for followed companies; new ones pushed to the phone

Nothing here is a BharatStock call or BharatStock raw data: only NSE/BSE files and figures the library already derived.
"""
import csv
import io
import json
import math
import os
import time
from datetime import date, datetime, timedelta

import requests

from . import bhav, config, holidays, library, market_events, option_ideas
from . import shareholding as shp

OUT_FILE = config.SITE_DIR / "data" / "insights.json"
TODAY_FILE = config.SITE_DIR / "data" / "today.json"   # the day's card for the phone (4 Dec 2026)
STATE_FILE = config.REPO / "state" / "insights_state.json"
MB_FILE = config.SITE_DIR / "data" / "multibagger.json"
SL_FILE = config.SITE_DIR / "data" / "shortlist.json"
PHONE_URL = "https://ramghatagedb1101-nsefo.github.io/market-hub/"
NSE = "https://www.nseindia.com/api/"
ARCH = "https://nsearchives.nseindia.com/content/"
INSIDER_DAYS = 180
POSITION_DAYS = 60
FOLLOW_CAP = 450


def _d(x: date) -> str:
    return x.strftime("%d-%m-%Y")


def _day(s):
    s = str(s or "").strip()
    for fmt, n in (("%d-%b-%Y", 11), ("%d-%m-%Y", 10), ("%Y-%m-%d", 10)):
        try:
            return datetime.strptime(s[:n], fmt).date()
        except ValueError:
            pass
    return None


def _num(x):
    try:
        v = float(str(x).replace(",", ""))
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None


class Nse:
    def __init__(self):
        self.s = shp.session()
        self.calls = 0

    def json(self, url):
        for attempt in range(3):
            try:
                self.calls += 1
                r = self.s.get(url, headers={**shp.HEADERS, "Accept": "application/json"}, timeout=60)
                if r.status_code == 200:
                    return r.json()
                if r.status_code in (401, 403):
                    self.s = shp.session()
            except (requests.RequestException, ValueError):
                pass
            time.sleep(2 * (attempt + 1))
        # 3 Dec 2026: no answer is a failure, not "nothing to show". Returning None made every caller read it as an empty
        # list: IPOs showed "No issues open or announced" (and no listings in a year) after NSE refused the 16:40 run,
        # and the ASM / GSM labels, results calendar and filings could vanish the same way. The step now fails and keeps
        # its last good copy.
        raise RuntimeError("NSE did not answer: " + url.split("/api/")[-1][:60])

    def text(self, url):
        try:
            self.calls += 1
            r = self.s.get(url, headers=shp.HEADERS, timeout=60)
            return r.content.decode("utf-8", "replace") if r.status_code == 200 else None
        except requests.RequestException:
            return None


# ------------------------------------------------------------------ market-wide NSE lists
def risk_lists(n: Nse) -> dict:
    out = {}
    asm = n.json(NSE + "reportASM") or {}
    for term, word in (("longterm", "ASM long-term"), ("shortterm", "ASM short-term")):
        block = asm.get(term) or {}
        rows = block.get("data") if isinstance(block, dict) else block
        for r in rows or []:
            sym = (r.get("symbol") or "").strip()
            if sym:
                stage = (r.get("asmSurvIndicator") or "").strip()
                out.setdefault(sym, []).append(word + (f" ({stage})" if stage else ""))
    for r in n.json(NSE + "reportGSM") or []:
        sym = (r.get("symbol") or "").strip()
        if sym:
            out.setdefault(sym, []).append("GSM stage " + str(r.get("gsmStage") or "").strip())
    ban = n.text(ARCH + "fo/fo_secban.csv") or ""
    for line in ban.splitlines()[1:]:
        parts = [p.strip() for p in line.split(",")]
        if len(parts) >= 2 and parts[1]:
            out.setdefault(parts[1], []).append("F&O ban")
    # 3 Dec 2026: NSE lists a company twice when it is in two series (EQ and BE); show each label once
    return {k: list(dict.fromkeys(v)) for k, v in out.items()}


def _norm(name: str) -> str:
    import re
    s = re.sub(r"[^a-z0-9 ]", " ", str(name).lower())
    s = re.sub(r"\b(limited|ltd|the|india|co|company|corporation|corp)\b", " ", s)
    return " ".join(s.split())


def pledges(n: Nse, today: date, names: dict, prior: dict) -> dict:
    body = n.json(NSE + f"corporate-pledgedata?index=equities&from_date={_d(today - timedelta(days=45))}&to_date={_d(today)}") or {}
    by_name = {_norm(v): k for k, v in (names or {}).items()}
    latest = {}
    for r in body.get("data") or []:
        sym = by_name.get(_norm(r.get("comName") or ""))
        pct = _num(r.get("percPromoterShares"))
        when = _day(r.get("broadcastDt") or r.get("disclosureToDate"))
        if sym and pct is not None and when and (sym not in latest or when > latest[sym][0]):
            latest[sym] = (when, pct)
    out = dict(prior)
    for sym, (when, pct) in latest.items():
        old = prior.get(sym) or {}
        prev = old.get("pct") if old.get("on") and old.get("on") < when.isoformat() else old.get("prev")
        out[sym] = {"pct": round(pct, 2), "on": when.isoformat(), "prev": prev,
                    "rising": prev is not None and pct > prev + 0.99}
    return out


def calendar(n: Nse, today: date) -> list:
    rows = n.json(NSE + f"corporate-board-meetings?index=equities&from_date={_d(today)}&to_date={_d(today + timedelta(days=45))}") or []
    by = {}                                     # one row per company and day: NSE lists the intimation and the results separately
    for r in rows if isinstance(rows, list) else []:
        d = _day(r.get("bm_date"))
        sym = (r.get("bm_symbol") or "").strip()
        p = (r.get("bm_purpose") or "").strip()
        if sym and d:
            ps = by.setdefault((d.isoformat(), sym), [])
            if p and "intimation" not in p.lower() and p not in ps:
                ps.append(p)
    out = [{"s": s, "d": d, "p": (", ".join(ps) or "Board meeting")[:80]} for (d, s), ps in by.items()]
    out.sort(key=lambda x: (x["d"], x["s"]))
    return out


def filings(n: Nse, today: date) -> list:
    rows = n.json(NSE + f"corporate-announcements?index=equities&from_date={_d(today - timedelta(days=3))}&to_date={_d(today)}") or []
    out = []
    for r in rows if isinstance(rows, list) else []:
        sym = (r.get("symbol") or "").strip()
        if not sym:
            continue
        t = str(r.get("an_dt") or r.get("sort_date") or "")
        out.append({"s": sym, "t": t[:20], "h": (r.get("desc") or "").strip()[:90],
                    "x": " ".join(str(r.get("attchmntText") or "").split())[:180], "u": r.get("attchmntFile") or ""})
    return out


BSE_PIT = "https://api.bseindia.com/BseIndiaAPI/api/Corp_Regulation_DownloadCSV_ng/w"


def insider(syms: list, today: date) -> dict:
    """{sym: {buy, sell, promoter_net (rupees, market trades only), rows:[latest 6]}} over INSIDER_DAYS.

    26 Oct 2026: from BSE's insider-trading file (SEBI PIT Regulation 7(2)), one call for the whole window. NSE's
    per-company list (corporates-pit) has had no new rows since 28 Apr 2026; BSE's is current and covers every
    company listed on both exchanges. Companies listed only on NSE get none. Only the person's name and category,
    date, side and value are kept (the file also carries addresses and PANs: never stored)."""
    from . import bse
    want = set(syms)
    sym_of = {code: sym for sym, code in bse.codes().items() if sym in want}
    cut = today - timedelta(days=INSIDER_DAYS)
    r = bse._get(BSE_PIT, params={"scripCode": "", "Regulation": "", "fromDT": cut.strftime("%Y%m%d"),
                                  "ToDate": today.strftime("%Y%m%d"), "Isdefault": "2"})
    lines = list(csv.reader(io.StringIO(r.text)))
    if r.status_code != 200 or len(lines) < 2:
        raise ValueError(f"BSE insider file: status {r.status_code}, {len(lines)} lines")
    head = [" ".join(h.split()).lower() for h in lines[0]]

    def col(prefix):
        return next(i for i, h in enumerate(head) if h.startswith(prefix))
    i_code, i_who, i_cat, i_val, i_day, i_mode = (col("security code"), col("name of person"), col("category of person"),
                                                  col("value of securities"), col("date of acquisition"), col("mode of acquisition"))
    per, seen = {}, set()
    for row in lines[1:]:
        if len(row) < len(head):
            continue
        # 13 Nov 2026: BSE's file repeats one disclosure (the person's and the company's filing, revisions): Coal India's
        # single 2% government sale on 27 May 2026 (Rs 5,549 cr) appeared three times, so "promoters net" read -16,647 cr.
        key = (row[i_code].strip(), row[i_day].strip(), " ".join(row[i_who].split()).lower(), row[i_mode].strip().lower(),
               row[i_val].strip())
        if key in seen:
            continue
        seen.add(key)
        sym = sym_of.get(row[i_code].strip())
        mode = row[i_mode].strip().lower()
        if not sym or not mode.startswith("market"):
            continue                       # pledges, ESOPs, gifts, inter-se transfers, off-market: not a trade
        try:
            d = datetime.strptime(row[i_day].strip(), "%d %b %Y").date()
        except ValueError:
            continue
        if d < cut or d > today + timedelta(days=1):
            continue                       # outside the window, or a typo'd future date
        who = " ".join(row[i_who].split())
        per.setdefault(sym, []).append({"d": d.isoformat(), "who": who[:60], "cat": row[i_cat].strip()[:30],
                                        "k": "Buy" if "purchase" in mode else "Sell", "v": _num(row[i_val]) or 0.0,
                                        "id": "bse" + row[i_code].strip() + d.isoformat() + who[:20]})
    out = {}
    for sym, rows in per.items():
        rows.sort(key=lambda x: x["d"], reverse=True)
        buy = sum(x["v"] for x in rows if x["k"] == "Buy")
        sell = sum(x["v"] for x in rows if x["k"] == "Sell")
        prom = sum((x["v"] if x["k"] == "Buy" else -x["v"]) for x in rows if "promoter" in x["cat"].lower())
        out[sym] = {"buy": round(buy), "sell": round(sell), "promoter_net": round(prom), "n": len(rows), "rows": rows[:6]}
    return out


def _participant(text: str) -> dict | None:
    lines = [l for l in csv.reader(io.StringIO(text)) if l]
    if len(lines) < 3:
        return None
    head = [h.strip().strip('"').strip().lower() for h in lines[1]]

    def col(name):
        return head.index(name) if name in head else None
    want = {"fil": "future index long", "fis": "future index short", "cl": "option index call long",
            "pl": "option index put long", "cs": "option index call short", "ps": "option index put short"}
    out = {}
    for row in lines[2:]:
        who = row[0].strip().strip('"')
        if who.upper() == "TOTAL" or not who:
            continue
        out[who] = {k: _num(row[col(v)]) for k, v in want.items() if col(v) is not None and col(v) < len(row)}
    return out or None


def positions(n: Nse, today: date, prior: dict) -> dict:
    hist = dict(prior)
    d, tried, start = today, 0, n.calls          # its own allowance, apart from the other NSE steps
    # 25 Oct 2026 (owner: "why is the data showing as of Thursday?"): the loop used to stop as soon as 60 days were held,
    # so after the first run filled them (16 Oct) it never fetched a new day and the phone stayed on Thu 15 Oct. Now it
    # always walks back from yesterday to the newest day held, then fills older gaps only while fewer than 60 are held.
    newest = max(hist) if hist else ""
    window = (today - timedelta(days=POSITION_DAYS * 1.6)).isoformat()
    while tried < 90:
        d -= timedelta(days=1)
        tried += 1
        if d.isoformat() <= newest and len([k for k in hist if k >= window]) >= POSITION_DAYS:
            break
        if d.weekday() >= 5 or d.isoformat() in hist:
            continue
        txt = n.text(ARCH + f"nsccl/fao_participant_oi_{d:%d%m%Y}.csv")
        rec = _participant(txt) if txt else None
        if rec:
            hist[d.isoformat()] = rec
        if n.calls - start > 90:
            break
    keep = sorted(hist)[-POSITION_DAYS:]
    return {k: hist[k] for k in keep}


# ------------------------------------------------------------------ figures from the library
FACTORS = [
    ("quality", [("roe", 1), ("roce", 1), ("net_margin", 1), ("operating_margin", 1), ("cfo_to_pat", 1), ("interest_cover", 1),
                 ("debt_to_equity", -1), ("profit_consistency_8q", 1), ("roe_avg_5y", 1), ("roe_min_5y", 1),
                 ("profitable_share_10y", 1), ("cfo_to_pat_5y", 1)], 8),
    ("growth", [("rev_yoy", 1), ("profit_yoy", 1), ("eps_yoy", 1), ("profit_run", 1), ("cfo_growth", 1), ("rev_cagr_5y", 1),
                ("profit_cagr_5y", 1), ("eps_cagr_5y", 1)], 5),
    ("value", [("pe", -1), ("pb", -1), ("ps", -1), ("dividend_yield", 1)], None),
    ("momentum", [("ret_3m", 1), ("ret_12m", 1), ("rel_strength_vs_index", 1), ("from_52w_high", 1)], None),
    ("ownership", [("promoter_change_yoy", 1), ("fii_change_qoq", 1), ("dii_change_qoq", 1), ("mf_schemes_added", 1),
                   ("pledge_pct", -1)], None),
]
POSITIVE_ONLY = {"pe", "pb", "ps"}


def _val(s, k):
    c = (s.get("cells") or {}).get(k)
    v = c.get("value") if isinstance(c, dict) else None
    if isinstance(v, bool):
        return 1.0 if v else 0.0
    return v if isinstance(v, (int, float)) and math.isfinite(v) else None


def _fii_ok(s):
    return (s.get("shp_v") or 0) >= 2


def _midrank(sorted_vals, v):
    import bisect
    lo, hi = bisect.bisect_left(sorted_vals, v), bisect.bisect_right(sorted_vals, v)
    return round((lo + (hi - lo) / 2) / len(sorted_vals) * 100) if sorted_vals else None


def factors(stocks: list) -> dict:
    """The dashboard's factor scores (relay/AdminPage.html computeFactors), same inputs and rules."""
    dist = {}
    for _, inputs, _ in FACTORS:
        for k, _d2 in inputs:
            if k not in dist:
                xs = [_val(s, k) for s in stocks if s.get("cells")]
                xs = [x for x in xs if x is not None and (k not in POSITIVE_ONLY or x > 0)]
                dist[k] = sorted(xs)
    out = {}
    for s in stocks:
        if not s.get("cells"):
            continue
        f = {}
        for key, inputs, base in FACTORS:
            xs = []
            for k, d in inputs:
                v = _val(s, k)
                if v is None or (k == "fii_change_qoq" and not _fii_ok(s)) or (k in POSITIVE_ONLY and v <= 0):
                    continue
                p = _midrank(dist[k], v)
                if p is not None:
                    xs.append(p if d > 0 else 100 - p)
            need = max(2, math.ceil((base or len(inputs)) / 2))
            f[key] = round(sum(xs) / len(xs)) if len(xs) >= need else None
        got = [f[k] for k, _, _ in FACTORS if f[k] is not None]
        f["composite"] = round(sum(got) / len(got)) if len(got) >= 4 else None
        out[s["symbol"]] = f
    return out


def _grade(p):
    for cut, g in ((90, "A+"), (80, "A"), (70, "A-"), (60, "B+"), (50, "B"), (40, "B-"), (30, "C+"), (20, "C"), (10, "D")):
        if p >= cut:
            return g
    return "F"


def grades(fac: dict, industries: dict) -> dict:
    """A+ to F per factor, ranked within the company's industry (5+ scored members), else within all companies."""
    keys = [k for k, _, _ in FACTORS] + ["composite"]
    groups = {}
    for sym in fac:
        groups.setdefault(industries.get(sym) or "", []).append(sym)
    out = {}
    allv = {k: sorted(v[k] for v in fac.values() if v.get(k) is not None) for k in keys}
    for ind, syms in groups.items():
        for k in keys:
            vals = sorted(fac[s][k] for s in syms if fac[s].get(k) is not None)
            pool = vals if ind and len(vals) >= 5 else allv[k]
            for s in syms:
                v = fac[s].get(k)
                if v is not None:
                    out.setdefault(s, {})[k[0] if k != "composite" else "c"] = _grade(_midrank(pool, v))
    return out


def valuation(stocks: list, industries: dict, today: date, hist: dict) -> tuple[dict, dict]:
    pes = {s["symbol"]: _val(s, "pe") for s in stocks}
    pes = {k: v for k, v in pes.items() if v is not None and 0 < v < 400}
    by_ind = {}
    for sym, pe in pes.items():
        by_ind.setdefault(industries.get(sym) or "", []).append(pe)

    def q(xs, f):
        xs = sorted(xs)
        i = (len(xs) - 1) * f
        lo = int(i)
        return round(xs[lo] + (xs[min(lo + 1, len(xs) - 1)] - xs[lo]) * (i - lo), 1)
    out, new_hist = {}, dict(hist)
    for sym, pe in pes.items():
        h = list(new_hist.get(sym) or [])
        if not h or (today - date.fromisoformat(h[-1][0])).days >= 7:
            h.append([today.isoformat(), round(pe, 1)])
        new_hist[sym] = h[-160:]                       # about 3 years of weekly points
        row = {"pe": round(pe, 1)}
        ind = industries.get(sym)
        peers = by_ind.get(ind or "", [])
        if ind and len(peers) >= 5:
            row["ind"] = [q(peers, .25), q(peers, .5), q(peers, .75)]
        own = [p for _, p in h]
        if len(own) >= 8:
            row["own"] = [min(own), q(own, .5), max(own), len(own)]
        out[sym] = row
    return out, new_hist


HEATMAP_N = 750


def _session(prices: dict) -> str | None:
    """The latest trading day in the price series (most companies' last close), as YYYY-MM-DD."""
    from collections import Counter
    last = Counter(str(ser[-1][0])[:10] for ser, *_ in (v for v in prices.values() if v) if ser)
    return max(last, key=lambda d: (last[d], d)) if last else None


def heatmap(stocks: list, industries: dict, prices: dict) -> list:
    out = []
    for s in stocks:
        sym = s["symbol"]
        ind = industries.get(sym)
        mcap = _val(s, "market_value_bucket")
        if not ind or not mcap:
            continue
        ser = (prices.get(sym) or ([], [], []))[0]
        d1 = round((ser[-1][1] / ser[-2][1] - 1) * 100, 2) if len(ser) >= 2 and ser[-2][1] else None
        out.append({"s": sym, "i": ind, "m": round(mcap), "d1": d1, "m1": _val(s, "ret_1m"), "dd": _val(s, "from_52w_high")})
    # 13 Nov 2026: every company now has an industry (BSE's classification); the map stays the 750 largest, the size of
    # the NIFTY Total Market it was drawn from before, so the tiles stay readable.
    return sorted(out, key=lambda x: -x["m"])[:HEATMAP_N]


def spikes(prices: dict, universe: set) -> list:
    out = []
    for sym, (ser, vol, deliv) in prices.items():
        if sym not in universe or len(ser) < 25 or len(vol) < 25:
            continue
        avg = sum(vol[-21:-1]) / 20
        if avg <= 0:
            continue
        x = vol[-1] / avg
        dl = deliv[-1] if deliv else None
        turnover = ser[-1][1] * vol[-1] / 1e7          # rupees crore
        if x >= 3 and (dl or 0) >= 50 and turnover >= 2:
            out.append({"s": sym, "x": round(x, 1), "dl": round(dl, 1), "d1": round((ser[-1][1] / ser[-2][1] - 1) * 100, 2),
                        "cr": round(turnover, 1)})
    out.sort(key=lambda r: -r["x"])
    return out[:40]


# Gainers and losers (2 Dec 2026, owner: "daily, weekly, monthly, qtrly and yearly gainers and losers, filters for
# large/mid/small/micro"). Every library company that traded in the latest session, from NSE's daily price file
# (split/bonus-adjusted). Periods as the library counts them, so a stock's figure agrees with its own page: day = the
# previous session, week = 5 sessions, month = 21, quarter = 63, year = the first close on or after the same date a year
# back. Size by market value rank, as SEBI and NSE's indices group companies: large the top 100, mid 101-250, small
# 251-500, micro the rest (NIFTY 100 / Midcap 150 / Smallcap 250 / Microcap and below).
SIZE_RANKS = (("L", 100), ("M", 250), ("S", 500))


def size_cuts(stocks: list) -> dict:
    """{"L": smallest large-cap market value, "M": ..., "S": ...} in rupees crore."""
    mv = sorted((v for v in (_val(s, "market_value_bucket") for s in stocks) if v), reverse=True)
    return {g: round(mv[n - 1], 2) for g, n in SIZE_RANKS if len(mv) >= n}


def size_of(mv, cuts: dict) -> str | None:
    if not mv:
        return None
    for g, _n in SIZE_RANKS:
        if g in cuts and mv >= cuts[g]:
            return g
    return "U"


# A demerger or rights issue drops the share price without a loss to the holder (NSE does not adjust its prices for
# them): VEDL fell 65% on 30 Apr 2026 when its businesses were demerged. Such rows carry the event, and the page notes
# it when it falls inside the chosen period, so a demerger is not read as a crash.
EVENT_WORDS = (("demerger", "demerger"), ("scheme of arrangement", "demerger"), ("rights", "rights issue"))


JUMP = 0.5


def _events(s: dict, session: str) -> list:
    out = []
    for a in s.get("actions") or []:
        subj, ex = (a.get("subject") or "").lower(), a.get("ex_date") or ""
        if ex and ex <= session:
            w = next((label for key, label in EVENT_WORDS if key in subj), None)
            if w:
                out.append([ex, w])
    return out


def movers(stocks: list, prices: dict, cls: dict | None = None, nifty: dict | None = None,
           fin: dict | None = None) -> dict:
    """Rows: [symbol, size, day %, week %, month %, quarter %, year %, close, traded a day (₹ crore, 20-session
    average), volume vs normal (last session / the 20 before), 52-week mark (1 high, -1 low, 0), sector index, events
    or null, traded in the last session (₹ crore), market value (₹ crore), revenue and profit of the last four
    quarters (₹ crore)].
    4 Dec 2026 (owner: "weekly, daily, yearly or monthly moves along with company name, sector, market cap, annual
    revenue, annual profit"): the last three come from the library's valuation basis (`fin`, symbol -> its "val"),
    the same figures its P/E and P/S are worked out from, so the list and the company page agree.
    3 Dec 2026 (owner: "see how other websites show this and try to make a better version"): the price, traded value,
    heavy-volume and 52-week marks tell a real move from a thin micro-cap's, and NIFTY's move over the same period sits
    beside them; Groww, Trendlyne and NSE's own page show none of these together."""
    session = _session(prices)
    cuts = size_cuts(stocks)
    cls = cls or {}
    sectors = sorted({v[0] for v in cls.values() if v and v[0]})
    sec_ix = {x: i for i, x in enumerate(sectors)}
    rows, idle = [], 0
    from collections import Counter
    cal = sorted(d for d, n in Counter(str(d)[:10] for v in prices.values() if v for d, _c in v[0]).items() if n >= 100)
    cal = [d for d in cal if d <= (session or "")]
    since = {k: cal[-n - 1] for k, n in (("d1", 1), ("w1", 5), ("m1", 21), ("m3", 63)) if len(cal) > n}
    if session:
        since["y1"] = (date.fromisoformat(session) - timedelta(days=365)).isoformat()
    nif = {}
    if nifty and session in nifty:
        nd = sorted(nifty)
        for k, d0 in since.items():
            base = next((nifty[d] for d in nd if d >= d0), None) if k == "y1" else nifty.get(d0)
            if base:
                nif[k] = round((nifty[session] / base - 1) * 100, 2)
    for s in stocks:
        sym = s["symbol"]
        ser, vol, _dl = prices.get(sym) or ([], [], [])
        if not ser:
            continue
        if str(ser[-1][0])[:10] != session:           # did not trade in the latest session: no fresh move to show
            idle += 1
            continue
        closes = [c for _, c in ser]
        last = closes[-1]

        def ret(n):
            return round((last / closes[-n - 1] - 1) * 100, 2) if len(closes) > n and closes[-n - 1] else None
        y1 = None
        year_ago = ser[-1][0] - timedelta(days=365)
        if ser[0][0] <= year_ago:
            base = next((c for d, c in ser if d >= year_ago), None)
            y1 = round((last / base - 1) * 100, 2) if base else None
        tv = vx = None
        if vol and len(vol) == len(closes) and len(vol) >= 2:
            tv = round(sum(v * c for v, c in zip(vol[-20:], closes[-20:])) / min(20, len(vol)) / 1e7, 2)
            prior = vol[-21:-1]
            avg = sum(prior) / len(prior) if prior else 0
            vx = round(vol[-1] / avg, 1) if avg > 0 else None
        hl = 0
        if len(closes) >= 200:
            yr = closes[-252:]
            hl = 1 if last >= max(yr) else -1 if last <= min(yr) else 0
        c_ = cls.get(sym) or []
        row = [sym, size_of(_val(s, "market_value_bucket"), cuts), ret(1), ret(5), ret(21), ret(63), y1, round(last, 2),
               tv, vx, hl, sec_ix.get(c_[0], -1) if c_ else -1]
        ev = _events(s, session)
        # Safety net: a one-day move of more than 50% with no recorded event (a split NSE's list missed, a relisting)
        # is noted as a price jump, so it is never read as an ordinary gain or loss.
        known = [date.fromisoformat(e[0]) for e in ev]
        for (d0, c0), (d1, c1) in zip(ser, ser[1:]):
            if c0 and abs(c1 / c0 - 1) > JUMP and not any(abs((d1 - k).days) <= 3 for k in known):
                ev.append([d1.isoformat(), "price jump"])
        ev.sort()
        # 3 Dec 2026: the last session's traded value (₹ crore) for "Most active", after the events (kept at index 12,
        # empty as null, so pages built before it read the same row unchanged)
        row += [ev or None, round(vol[-1] * last / 1e7, 2) if vol and len(vol) == len(closes) else None]
        mc = _val(s, "market_value_bucket")
        vb = (fin or {}).get(sym) or {}
        rv = vb.get("ttm_rev")                         # a negative revenue (ADVIKCA, 4 Dec 2026) is a filing slip
        row += [round(mc) if mc else None, _crore(rv) if isinstance(rv, (int, float)) and rv > 0 else None,
                _crore(vb.get("ttm_profit"))]
        rows.append(row)
    return {"session": session, "since": since, "nifty": nif, "cuts": cuts, "idle": idle, "sectors": sectors,
            "cols": ["s", "g", "d1", "w1", "m1", "m3", "y1", "px", "tv", "vx", "hl", "sec", "ev", "td", "mc", "rv", "pf"],
            "rows": rows}


def _crore(rupees):
    """₹ to ₹ crore, whole crores (one decimal below ₹100 crore); None when missing."""
    if not isinstance(rupees, (int, float)) or not math.isfinite(rupees):
        return None
    c = rupees / 1e7
    return round(c) if abs(c) >= 100 else round(c, 1)


def library_fin() -> dict:
    """symbol -> the library's valuation basis (shares, last four quarters' revenue / profit / EPS), from
    state/library_state.json (pulled with the rest of state/ before this job)."""
    try:
        comp = json.loads((config.REPO / "state" / "library_state.json").read_text(encoding="utf-8")).get("companies") or {}
    except (OSError, ValueError):
        return {}
    return {k: (v.get("basis") or {}).get("val") or {} for k, v in comp.items() if isinstance(v, dict)}



# ------------------------------------------------------------------ market screens (3 Dec 2026)
# The owner's pick from the "what every market app has that we don't" list: sector and index performance with each
# index's companies, IPOs, upper / lower circuits, a market-wide corporate actions calendar and the results season
# scoreboard. NSE's own free files only (hub/diag_market_sources.py checked each on 3 Dec 2026).
INDEX_DAYS = 400                     # calendar days of index closes kept (a year plus holidays)
INDEX_FETCH_CAP = 300                # daily index files fetched per run: the first run fills the year, later runs one
# Broad market first, then sectors; every other index NSE prints is listed under "other".
INDEX_GROUPS = (
    ("broad", ("Nifty 50", "Nifty Next 50", "Nifty 100", "Nifty 200", "Nifty 500", "Nifty Midcap 150",
               "Nifty Smallcap 250", "Nifty Microcap 250", "Nifty Total Market")),
    ("sector", ("Nifty Bank", "Nifty Private Bank", "Nifty PSU Bank", "Nifty Financial Services", "Nifty IT",
                "Nifty Pharma", "Nifty Healthcare Index", "Nifty FMCG", "Nifty Auto", "Nifty Metal", "Nifty Realty",
                "Nifty Energy", "Nifty Oil & Gas", "Nifty Media", "Nifty Consumer Durables", "Nifty Chemicals",
                "Nifty Capital Markets", "Nifty Infrastructure", "Nifty India Defence", "Nifty Commodities",
                "Nifty India Consumption", "Nifty CPSE", "Nifty PSE")),
)
# Index -> NSE's member list (nsearchives content/indices/<file>.csv).
INDEX_FILES = {
    "Nifty 50": "ind_nifty50list", "Nifty Next 50": "ind_niftynext50list", "Nifty 100": "ind_nifty100list",
    "Nifty 200": "ind_nifty200list", "Nifty 500": "ind_nifty500list", "Nifty Midcap 150": "ind_niftymidcap150list",
    "Nifty Smallcap 250": "ind_niftysmallcap250list", "Nifty Microcap 250": "ind_niftymicrocap250_list",
    "Nifty Bank": "ind_niftybanklist", "Nifty Private Bank": "ind_nifty_privatebanklist",
    "Nifty PSU Bank": "ind_niftypsubanklist", "Nifty Financial Services": "ind_niftyfinancelist",
    "Nifty IT": "ind_niftyitlist", "Nifty Pharma": "ind_niftypharmalist",
    "Nifty Healthcare Index": "ind_niftyhealthcarelist", "Nifty FMCG": "ind_niftyfmcglist",
    "Nifty Auto": "ind_niftyautolist", "Nifty Metal": "ind_niftymetallist", "Nifty Realty": "ind_niftyrealtylist",
    "Nifty Energy": "ind_niftyenergylist", "Nifty Oil & Gas": "ind_niftyoilgaslist", "Nifty Media": "ind_niftymedialist",
    "Nifty Consumer Durables": "ind_niftyconsumerdurableslist", "Nifty Chemicals": "ind_niftychemicals_list",
    "Nifty Capital Markets": "ind_niftycapitalmarkets_list", "Nifty Infrastructure": "ind_niftyinfralist",
    "Nifty India Defence": "ind_niftyindiadefence_list", "Nifty Commodities": "ind_niftycommoditieslist",
    "Nifty India Consumption": "ind_niftyconsumptionlist", "Nifty CPSE": "ind_niftycpselist", "Nifty PSE": "ind_niftypselist",
}


def _norm_ix(name: str) -> str:
    return " ".join(str(name or "").lower().replace("index", "").split())


def index_closes(n: Nse, days: list, store: dict) -> tuple[dict, dict]:
    """store: {"c": {date: {index name: [close, P/E, P/B, dividend yield]}}, "none": [dates NSE has no file for]}.
    Fetches NSE's daily index file for each trading day (the equity price files' calendar) not yet stored, newest
    first, up to INDEX_FETCH_CAP a run. Returns (store, {"fetched": n, "missing": n})."""
    closes = dict(store.get("c") or {})
    none = set(store.get("none") or [])
    want = [d for d in sorted(days, reverse=True) if d not in closes and d not in none][:INDEX_FETCH_CAP]
    got = 0
    for d in want:
        txt = n.text(ARCH + f"indices/ind_close_all_{date.fromisoformat(d).strftime('%d%m%Y')}.csv")
        if not txt or not txt.lstrip("﻿").startswith("Index Name"):
            none.add(d)
            continue
        day = {}
        for r in csv.DictReader(io.StringIO(txt.lstrip("﻿"))):
            c = _num(r.get("Closing Index Value"))
            if r.get("Index Name") and c:
                day[r["Index Name"].strip()] = [c, _num(r.get("P/E")), _num(r.get("P/B")), _num(r.get("Div Yield"))]
        if day:
            closes[d] = day
            got += 1
        time.sleep(0.15)
    cut = (date.today() - timedelta(days=INDEX_DAYS)).isoformat()
    closes = {d: v for d, v in closes.items() if d >= cut}
    return {"c": closes, "none": sorted(x for x in none if x >= cut)}, {"fetched": got, "missing": len(want) - got}


def index_members(n: Nse, prior: dict, today: date) -> dict:
    """{"m": {index name: [symbols]}, "on": date} from NSE's member lists, refreshed on Mondays (NSE changes them twice
    a year) or when one is missing; a list NSE does not serve keeps its last copy."""
    out = dict(prior.get("m") or {})
    if out and today.weekday() != 0 and all(k in out for k in INDEX_FILES):
        return {"m": out, "on": prior.get("on")}
    for name, f in INDEX_FILES.items():
        txt = n.text(ARCH + f"indices/{f}.csv")
        if txt and "Symbol" in txt[:300]:
            syms = [r["Symbol"].strip() for r in csv.DictReader(io.StringIO(txt.lstrip("﻿"))) if r.get("Symbol")]
            if syms:
                out[name] = syms
        time.sleep(0.15)
    return {"m": out, "on": today.isoformat()}


def indices(store: dict, members: dict, since: dict, session: str | None) -> dict:
    """Rows [name, group, close, day %, week %, month %, quarter %, year %, P/E, P/B, dividend yield %] for the broad
    and sector indices (group "broad" / "sector") and every other index NSE prints ("other"), measured from the equity
    session's dates (movers' "since"), so an index's week is the same five sessions as a company's."""
    closes = store.get("c") or {}
    if not closes:
        return {}
    last = session if session in closes else max(closes)
    dates = sorted(closes)
    group = {_norm_ix(x): g for g, names in INDEX_GROUPS for x in names}
    order = {_norm_ix(x): i for i, x in enumerate(x for _g, names in INDEX_GROUPS for x in names)}
    rows = []
    for name, (c, pe, pb, dy) in closes[last].items():
        def chg(d0):
            base = (closes.get(d0) or {}).get(name) if d0 else None
            return round((c / base[0] - 1) * 100, 2) if base and base[0] else None
        y1 = None
        if since.get("y1") and dates[0] <= since["y1"]:
            y1 = chg(next((d for d in dates if d >= since["y1"]), None))
        rows.append([name, group.get(_norm_ix(name), "other"), c, chg(since.get("d1")), chg(since.get("w1")),
                     chg(since.get("m1")), chg(since.get("m3")), y1, pe, pb, dy])
    rows.sort(key=lambda r: (order.get(_norm_ix(r[0]), 999), r[0]))
    mem = {}
    for name, syms in (members.get("m") or {}).items():
        hit = next((r[0] for r in rows if _norm_ix(r[0]) == _norm_ix(name)), None)
        if hit:
            mem[hit] = syms
    return {"session": last, "days": len(closes), "cols": ["n", "g", "c", "d1", "w1", "m1", "m3", "y1", "pe", "pb", "dy"],
            "rows": rows, "members": mem}


def _issue_price(r: dict):
    """The issue price: NSE's final price when it prints one, else the top of the price band (where most issues are
    priced); None when neither is a number."""
    import re
    for k in ("issuePrice", "priceRange"):
        nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", str(r.get(k) or "").replace(",", ""))]
        if nums:
            return max(nums)
    return None


def ipos(n: Nse, prices: dict, today: date) -> dict:
    """Rows {s, n, seg ("main" / "sme"), st ("open" / "upcoming" / "closed" / "listed"), o, c (bidding dates), band
    (text), x (times subscribed, open issues), l (listing date), ip (issue price), fc (first-day close), px (latest
    close), on (its date)}: issues open, coming, closed in the last 30 days, and listed in the last 12 months."""
    def seg(r):
        t = " ".join(str(r.get(k) or "") for k in ("segment", "series", "securityType")).upper()
        return "sme" if "SME" in t or str(r.get("series") or "").upper() in ("SM", "ST") else "main"

    def debt(r):
        return any(w in " ".join(str(r.get(k) or "") for k in ("segment", "series", "securityType")).upper()
                   for w in ("DEBT", "NCD", "BOND", "REIT", "INVIT"))

    def band(x):
        return " ".join(str(x or "").replace("Rs.", "₹").split())
    out = {}
    for r in n.json(NSE + "ipo-current-issue") or []:
        sym = (r.get("symbol") or "").strip()
        if not sym or debt(r) or (sym in out and r.get("category") not in (None, "Total")):
            continue
        out[sym] = {"s": sym, "n": (r.get("companyName") or "").strip(), "seg": seg(r), "st": "open",
                    "o": str(_day(r.get("issueStartDate")) or ""), "c": str(_day(r.get("issueEndDate")) or ""),
                    "band": band(r.get("issuePrice")), "x": _num(r.get("noOfTime"))}
    for r in n.json(NSE + "all-upcoming-issues?category=ipo") or []:
        sym = (r.get("symbol") or "").strip()
        if sym and sym not in out and not debt(r):
            out[sym] = {"s": sym, "n": (r.get("companyName") or "").strip(), "seg": seg(r), "st": "upcoming",
                        "o": str(_day(r.get("issueStartDate")) or ""), "c": str(_day(r.get("issueEndDate")) or ""),
                        "band": band(r.get("issuePrice"))}
    year_ago, month_ago = today - timedelta(days=365), today - timedelta(days=30)
    for r in n.json(NSE + "public-past-issues") or []:
        sym = (r.get("symbol") or "").strip()
        end, listed = _day(r.get("ipoEndDate")), _day(r.get("listingDate"))
        if not sym or sym in out or not end or end < year_ago:
            continue
        if str(r.get("securityType") or "").strip().upper() not in ("EQUITY", "SME"):
            continue                                  # bond (DEBT), REIT and InvIT issues are not company IPOs
        row = {"s": sym, "n": (r.get("companyName") or r.get("company") or "").strip(), "seg": seg(r),
               "o": str(_day(r.get("ipoStartDate")) or ""), "c": end.isoformat(), "band": band(r.get("priceRange")),
               "ip": _issue_price(r)}
        ser = (prices.get(sym) or ([],))[0]
        if not listed and ser and ser[0][0] > end:
            listed = ser[0][0]                        # NSE's list leaves the date blank for a while after listing
        if listed and listed >= year_ago:
            row.update({"st": "listed", "l": listed.isoformat()})
            if ser:
                first = next((c for d, c in ser if d >= listed), None)
                row.update({"fc": round(first, 2) if first else None, "px": round(ser[-1][1], 2),
                            "on": str(ser[-1][0])[:10]})
            out[sym] = row
        elif not listed and end >= month_ago:
            row["st"] = "closed"
            out[sym] = row
    order = {"open": 0, "upcoming": 1, "closed": 2}
    live = sorted((r for r in out.values() if r["st"] != "listed"), key=lambda r: (order[r["st"]], r.get("c") or ""))
    listed = sorted((r for r in out.values() if r["st"] == "listed"), key=lambda r: r["l"], reverse=True)
    if not listed:
        raise ValueError("NSE's past-issues list came back empty")   # a year with no listings is not real
    return {"rows": live + listed, "at": datetime.now(config.IST).strftime("%Y-%m-%dT%H:%M")}


def circuits(n: Nse) -> dict:
    """NSE's price-band hitters for the last session: {"up": rows, "down": rows, "at"}, rows [symbol, series, last
    price, day %, band %, closed at the limit (1) or only touched it (0)]. Read at 08:05, before the market opens."""
    j = n.json(NSE + "live-analysis-price-band-hitter") or {}
    if not isinstance(j, dict) or not j.get("upper"):
        raise ValueError("NSE gave no price-band list")
    out = {"at": datetime.now(config.IST).strftime("%Y-%m-%d %H:%M")}
    for side, key in (("up", "upper"), ("down", "lower")):
        rows = []
        for r in ((j.get(key) or {}).get("AllSec") or {}).get("data") or []:
            ltp, hi, lo = _num(r.get("ltp")), _num(r.get("highPrice")), _num(r.get("lowPrice"))
            if not r.get("symbol") or ltp is None:
                continue
            closed = 1 if (side == "up" and hi and ltp >= hi) or (side == "down" and lo and ltp <= lo) else 0
            rows.append([r["symbol"].strip(), (r.get("series") or "").strip(), ltp, _num(r.get("pChange")),
                         _num(r.get("priceBand")), closed])
        out[side] = rows
    return out


CA_KINDS = (("dividend", "dividend"), ("split", "split"), ("sub-division", "split"), ("bonus", "bonus"),
            ("rights", "rights"), ("buy back", "buyback"), ("buyback", "buyback"), ("demerger", "demerger"),
            ("scheme of arrangement", "demerger"), ("consolidation", "consolidation"))


def corp_actions(n: Nse, today: date) -> list:
    """Every company's corporate actions with an ex-date from 10 days ago to 60 days ahead (NSE's one bulk list):
    rows {s, ex, rec (record date), k (dividend / split / bonus / rights / buyback / demerger / consolidation / other),
    t (NSE's wording)}."""
    from . import corporate_actions as ca
    n.calls += 1
    rows = ca.fetch_bulk(n.s, today - timedelta(days=10), today + timedelta(days=60))
    out = []
    for sym, recs in rows.items():
        for r in recs:
            ex = _day(r.get("exDate"))
            if not ex or str(r.get("series") or "EQ").strip().upper() not in ("EQ", "BE", "BZ", "SM", "ST"):
                continue                              # government bonds and other non-share lines
            t = " ".join(str(r.get("subject") or "").split())
            k = next((label for w, label in CA_KINDS if w in t.lower()), "other")
            rec = _day(r.get("recDate"))
            out.append({"s": sym, "ex": ex.isoformat(), "rec": rec.isoformat() if rec else None, "k": k, "t": t[:120]})
    out.sort(key=lambda r: (r["ex"], r["s"]))
    return out


def _qe(d: str) -> bool:
    return d[5:] in ("03-31", "06-30", "09-30", "12-31")


def results_season(stocks: list, cuts: dict, cls: dict, sectors: list, calendar_rows: list) -> dict:
    """The latest results season: the newest quarter end that at least 5% of companies have reported. Rows [symbol,
    size, profit growth % on a year ago, revenue growth %, sector index] for those reported; "due" lists the regular
    reporters (last reported the quarter before) still to report, with their board meeting date when NSE has one.
    Growth on a year ago is the yardstick: there are no official estimates to "beat"."""
    from collections import Counter
    per = Counter(str(s.get("latest_period") or "")[:10] for s in stocks)
    qs = sorted((q for q in per if _qe(q)), reverse=True)
    season = next((q for q in qs if per[q] >= 0.05 * len(stocks)), None)
    if not season:
        return {}
    prev = (date.fromisoformat(season) - timedelta(days=100)).isoformat()      # the quarter before: regular reporters
    sec_ix = {x: i for i, x in enumerate(sectors)}
    meet = {}
    for r in calendar_rows or []:
        if "result" in (r.get("p") or "").lower():
            meet.setdefault(r["s"], r["d"])
    rows, due = [], []
    for s in stocks:
        lp = str(s.get("latest_period") or "")[:10]
        size = size_of(_val(s, "market_value_bucket"), cuts)
        if lp == season:
            c_ = cls.get(s["symbol"]) or []
            rows.append([s["symbol"], size, _val(s, "profit_yoy"), _val(s, "rev_yoy"), sec_ix.get(c_[0], -1) if c_ else -1])
        elif lp and prev <= lp < season:
            due.append([s["symbol"], size, meet.get(s["symbol"])])
    due.sort(key=lambda r: (r[2] or "9999", r[0]))
    return {"q": season, "cols": ["s", "g", "py", "ry", "sec"], "rows": rows, "due": due}


def superstars(lib: dict) -> list:
    by = {}
    for sym, ms in (lib.get("investor_matches") or {}).items():
        for m in ms if isinstance(ms, list) else []:
            inv = m.get("investor") or m.get("name")
            if inv:
                by.setdefault(inv, []).append({"s": sym, "pct": m.get("pct") or m.get("holding_pct"), "as": m.get("holder_name") or m.get("alias_matched"),
                                               "q": m.get("quarter")})
    status = {}
    try:
        status = {i["name"]: i.get("status") for i in json.loads(library.REGISTRY_FILE.read_text(encoding="utf-8")).get("investors", [])}
    except (OSError, ValueError):
        pass
    return sorted(({"name": k, "status": status.get(k, "unconfirmed"), "holdings": sorted(v, key=lambda x: -(x["pct"] or 0))}
                   for k, v in by.items()), key=lambda x: -len(x["holdings"]))


def iv_history() -> dict:
    """Day-before ATM straddle as % of the forward per index expiry (3 years, private expiry history) and the rank of the latest."""
    url = f"https://api.github.com/repos/{library.PRIVATE_REPO}/contents/state/expiry_history/records.json"
    try:
        r = requests.get(url, headers={**library._private_headers(), "Accept": "application/vnd.github.raw"}, timeout=60)
        recs = r.json() if r.status_code == 200 else {}
    except (requests.RequestException, ValueError):
        recs = {}
    out = {}
    for r in recs.values():
        if r.get("straddle") and r.get("forward"):
            out.setdefault(r["symbol"], []).append([r["expiry"], round(r["straddle"] / r["forward"] * 100, 3)])
    res = {}
    for idx, rows in out.items():
        rows.sort()
        vals = sorted(v for _, v in rows)
        last = rows[-1][1]
        res[idx] = {"rows": rows[-160:], "last": rows[-1], "rank": _midrank(vals, last)}
    return res


# ------------------------------------------------------------------ alerts
def _field(sym, k, s, fac, mb):
    if k == "composite" or k in [f for f, _, _ in FACTORS]:
        return (fac.get(sym) or {}).get(k)
    if k == "mb_score":
        r = mb.get(sym)
        return r.get("score") if r else None
    if k == "fii_change_qoq" and not _fii_ok(s):
        return None
    return _val(s, k)


def screen_members(screen: dict, stocks: list, fac: dict, mb: dict) -> set:
    conds = [c for c in screen.get("conditions") or [] if c.get("field") and c.get("op") in (">", "<", ">=", "<=") and _num(c.get("value")) is not None]
    if not conds:
        return set()
    ops = {">": lambda a, b: a > b, "<": lambda a, b: a < b, ">=": lambda a, b: a >= b, "<=": lambda a, b: a <= b}
    out = set()
    for s in stocks:
        if not s.get("cells"):
            continue
        ok = True
        for c in conds:
            v = _field(s["symbol"], c["field"], s, fac, mb)
            if v is None or not ops[c["op"]](v, _num(c["value"])):
                ok = False
                break
        if ok:
            out.add(s["symbol"])
    return out


def price_events(prices: dict, syms: set) -> list:
    ev = []
    for sym in syms:
        ser = (prices.get(sym) or ([], [], []))[0]
        if len(ser) < 210:
            continue
        closes = [c for _, c in ser]
        last, prev = closes[-1], closes[-2]
        yr = closes[-253:-1]
        if last > max(yr):
            ev.append((sym, "high", "new 52-week high"))
        elif last < min(yr):
            ev.append((sym, "low", "new 52-week low"))
        sma_now, sma_prev = sum(closes[-200:]) / 200, sum(closes[-201:-1]) / 200
        if prev <= sma_prev and last > sma_now:
            ev.append((sym, "dma_up", "crossed above its 200-day average"))
        elif prev >= sma_prev and last < sma_now:
            ev.append((sym, "dma_down", "fell below its 200-day average"))
    return ev


def relay_context() -> dict:
    url, key = os.getenv("RELAY_URL", ""), os.getenv("RELAY_KEY", "")
    if not url or not key:
        return {}
    try:
        r = requests.get(url, params={"mode": "batch_context", "key": key}, timeout=60)
        body = r.json()
        return body if isinstance(body, dict) and not body.get("error") else {}
    except (requests.RequestException, ValueError):
        return {}


def send_push(alerts: list) -> dict:
    """One notification for the new alerts (hub/push.py's keys and subscriptions)."""
    from . import push as P
    url, key = os.getenv("RELAY_URL", ""), os.getenv("RELAY_KEY", "")
    if not alerts or not url or not key:
        return {"sent": 0}
    st = P.push_state(url, key)
    if "error" in st:
        return {"sent": 0, "reason": "push_state"}
    P._mask(st.get("vapid_private_key") or "")
    priv, _keys, st = P.resolve_keys(url, key, st)
    P._mask(priv)
    subs = st.get("subscriptions") or []
    if not priv or not subs:
        return {"sent": 0, "reason": "no key or no device"}
    body = "; ".join(f"{a['s']} {a['t']}" for a in alerts[:3]) + (f"; +{len(alerts) - 3} more" if len(alerts) > 3 else "")
    payload = {"title": f"Market Hub: {len(alerts)} alert" + ("s" if len(alerts) > 1 else ""), "body": body[:180], "url": PHONE_URL + "#alerts"}
    sent, gone = 0, []
    for sub in subs:
        res = P.send_to(sub, payload, priv)
        sent += res == "sent"
        if res == "gone":
            gone.append(sub["endpoint"])
    P.drop_endpoints(url, key, gone)
    return {"sent": sent, "devices": len(subs)}


# ------------------------------------------------------------------ main
def main() -> dict:
    t0 = time.time()
    today = datetime.now(config.IST).date()
    lib, _sha = library.fetch_existing()
    stocks = [s for s in lib.get("stocks", []) if isinstance(s, dict) and s.get("symbol")]
    by_sym = {s["symbol"]: s for s in stocks}
    industries = dict(lib.get("industries") or {})
    names = dict(lib.get("names") or {})
    try:
        st = json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        st = {}
    try:
        mb = {r["symbol"]: r for r in json.loads(MB_FILE.read_text(encoding="utf-8")).get("ranked", []) if r.get("symbol")}
    except (OSError, ValueError):
        mb = {}
    try:
        sl = json.loads(SL_FILE.read_text(encoding="utf-8"))
        shortlist = {x["symbol"] for L in (sl.get("lists") or {}).values() for x in (L.get("top") or []) + (L.get("next") or [])}
    except (OSError, ValueError, KeyError, TypeError):
        shortlist = set()
    ctx = relay_context()
    watch = set(ctx.get("watchlist") or [])
    holdings = {h.get("s") for h in ctx.get("holdings") or [] if h.get("s")}
    screens = ctx.get("screens") or []
    registry_syms = set((lib.get("investor_matches") or {}).keys())
    mb4 = {s for s, r in mb.items() if r.get("score") == 4}
    big = {s["symbol"] for s in sorted(stocks, key=lambda s: -(_val(s, "market_value_bucket") or 0))[:150]}
    followed = list(dict.fromkeys(sorted(holdings) + sorted(watch) + sorted(shortlist) + sorted(mb4) + sorted(registry_syms) + sorted(big)))
    followed = [s for s in followed if s in by_sym][:FOLLOW_CAP]
    personal = holdings | watch | shortlist

    n = Nse()
    log = {}
    # 3 Dec 2026: the last published copy, so a list NSE does not answer for keeps its last good rows (with their date)
    try:
        prev = json.loads(OUT_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        prev = {}

    def step(name, fn, default):
        try:
            v = fn()
            log[name] = "ok"
            return v
        except Exception as e:                       # one source failing never stops the others
            log[name] = "failed: " + str(e)[:100] + (" (kept the last good copy)" if default else "")
            return default
    risk = step("risk", lambda: risk_lists(n), st.get("risk") or {})
    pledge = step("pledge", lambda: pledges(n, today, names, st.get("pledge") or {}), st.get("pledge") or {})
    cal = step("calendar", lambda: calendar(n, today), prev.get("calendar") or [])
    fil = step("filings", lambda: filings(n, today), prev.get("filings") or [])
    ins = step("insider", lambda: insider(followed, today), st.get("insider") or {})
    pos = step("positions", lambda: positions(n, today, st.get("positions") or {}), st.get("positions") or {})

    factors_ = {}
    prices = {}
    try:
        pf = json.loads((config.REPO / "state" / "library_state.json").read_text(encoding="utf-8")).get("price_factors") or {}
        prices = bhav.load({s: [(date.fromisoformat(e), f) for e, f in ev] for s, ev in pf.items()}, today)
        log["prices"] = f"{len(prices)} companies"
    except Exception as e:
        log["prices"] = "failed: " + str(e)[:100]
    fac = step("factors", lambda: factors(stocks), {})
    grd = step("grades", lambda: grades(fac, industries), {})
    val, pe_hist = step("valuation", lambda: valuation(stocks, industries, today, st.get("pe_hist") or {}), ({}, st.get("pe_hist") or {}))
    heat = step("heatmap", lambda: heatmap(stocks, industries, prices), [])
    spk = step("spikes", lambda: spikes(prices, set(by_sym)), [])
    mov = step("movers", lambda: movers(stocks, prices, lib.get("cls"), library.load_nifty_series(), library_fin()), {})
    # 3 Dec 2026: the market screens (sector and index performance, IPOs, circuits, corporate actions, results season)
    ix_store, ix_members = st.get("index_closes") or {}, st.get("index_members") or {}
    cal_days = sorted({str(d)[:10] for v in prices.values() if v for d, _c in v[0]})
    first_day = (today - timedelta(days=INDEX_DAYS)).isoformat()
    ix_store = step("index_closes", lambda: index_closes(n, [d for d in cal_days if d >= first_day], ix_store)[0], ix_store)
    ix_members = step("index_members", lambda: index_members(n, ix_members, today), ix_members)
    idx = step("indices", lambda: indices(ix_store, ix_members, (mov or {}).get("since") or {}, (mov or {}).get("session")), {})
    ipo = step("ipos", lambda: ipos(n, prices, today), prev.get("ipos") or {})
    circ = step("circuits", lambda: circuits(n), prev.get("circuits") or {})
    cact = step("corp_actions", lambda: corp_actions(n, today), prev.get("corp_actions") or [])
    season = step("results_season", lambda: results_season(stocks, size_cuts(stocks), lib.get("cls") or {},
                                                           (mov or {}).get("sectors") or [], cal), {})
    stars = step("superstars", lambda: superstars(lib), [])
    iv = step("iv", iv_history, {})

    # Alerts for followed companies. Each has a stable key, so it is pushed once.
    alerts = []

    def add(sym, kind, text, key=None):
        alerts.append({"s": sym, "k": kind, "t": text, "id": key or f"{today.isoformat()}:{sym}:{kind}", "mine": sym in personal})
    for sym, kind, text in price_events(prices, set(followed)):
        add(sym, kind, text)
    results_words = ("financial result", "outcome of board meeting")
    for f in fil:
        if f["s"] in personal and any(w in f["h"].lower() for w in results_words):
            add(f["s"], "results", "filed: " + f["h"][:60], f"res:{f['s']}:{f['t'][:10]}")
    # 16 Nov 2026: one alert per person, side and day (several small trades by one person were several alerts with
    # the same id), and none for amounts that round to ₹0.00 cr
    for sym, r in ins.items():
        per = {}
        for row in r.get("rows") or []:
            if "promoter" in row["cat"].lower() and row["d"] >= (today - timedelta(days=7)).isoformat():
                k = ("ins:" + row["id"], row["k"])
                per[k] = per.get(k, 0.0) + (row.get("v") or 0)
        for (key, side), v in per.items():
            if v >= 5e4:
                add(sym, "insider_" + side.lower(), f"promoter {'bought' if side == 'Buy' else 'sold'} ₹{v / 1e7:.2f} cr", key)
    prior_risk = st.get("risk") or {}
    for sym in followed:
        new = [x for x in risk.get(sym) or [] if x not in (prior_risk.get(sym) or [])]
        if new and prior_risk:
            add(sym, "risk", "now under " + ", ".join(new))
        p = pledge.get(sym) or {}
        if p.get("rising"):
            add(sym, "pledge", f"promoter pledge up to {p['pct']}%", f"pledge:{sym}:{p.get('on')}")
    members = {}
    prior_members = st.get("screens") or {}
    for sc in screens:
        name = str(sc.get("name") or "")[:60]
        cur = screen_members(sc, stocks, fac, mb)
        members[name] = sorted(cur)
        if name in prior_members:
            was = set(prior_members[name])
            for sym in sorted(cur - was)[:10]:
                add(sym, "screen_in", f"entered your screen \"{name}\"")
            for sym in sorted(was - cur)[:10]:
                add(sym, "screen_out", f"left your screen \"{name}\"")
    seen = set(st.get("alerted") or [])
    fresh = [a for a in alerts if a["id"] not in seen]
    push_result = step("push", lambda: send_push([a for a in fresh if a["mine"] or a["k"].startswith("screen")]), {"sent": 0})

    # 4 Dec 2026 (owner: "daily give alerts something or the other will be there"): the day's card -- scheduled
    # market events, expiries, a holiday tomorrow, results and board meetings, IPOs, ex-dates of the owner's companies.
    # In insights.json for the dashboard and as the small site/today.json the phone reads when it opens.
    def _card(day=today):
        mc = {}
        try:
            ci = mov["cols"].index("mc")
            mc = {r[0]: r[ci] for r in mov["rows"]}
        except (KeyError, ValueError, TypeError):
            pass
        return option_ideas.with_ideas(market_events.card(day, calendar=cal, ipos=ipo, corp=cact, personal=personal, names=names,
                                                          holidays=holidays.load(), expiring=market_events.expiring(day), size=mc))
    day_card = step("today", _card, market_events.card(today))
    # 7 Dec 2026 (owner: "its not open"): this run is at 08:05, so before it the phone had no card for the day (Monday
    # opened with Saturday's). The next session's card rides along as "ahead", so the card is there from midnight.
    nxt = today + timedelta(days=1)
    while not holidays.is_session(nxt):
        nxt += timedelta(days=1)
    day_card["ahead"] = step("today_ahead", lambda: _card(nxt), market_events.card(nxt))
    TODAY_FILE.parent.mkdir(parents=True, exist_ok=True)
    TODAY_FILE.write_text(json.dumps(day_card, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    payload = {
        "generated": datetime.now(config.IST).isoformat(timespec="minutes"),
        # 16 Nov 2026: the trading day the day's moves (heatmap, industries, spikes) come from; the screens labelled them
        # "today" at 08:06 on Monday while they were Friday's
        "session": _session(prices),
        "risk": risk, "pledge": {k: v for k, v in pledge.items() if v.get("pct", 0) > 0},
        "calendar": cal, "filings": fil, "insider": ins, "positions": pos,
        "spikes": spk, "movers": mov, "indices": idx, "ipos": ipo, "circuits": circ, "corp_actions": cact,
        # 4 Dec 2026 (owner): RBI policy, Budget and election result days: a full-screen alert on the day
        "events": market_events.upcoming(today), "today": day_card,
        "results_season": season, "heatmap": heat, "grades": grd, "valuation": val, "superstars": stars, "iv": iv,
        "factors": {k: v for k, v in fac.items() if v.get("composite") is not None},
        "alerts": alerts, "screens": {k: len(v) for k, v in members.items()},
        "industries": {s: i for s, i in industries.items() if s in by_sym},
        "followed": len(followed),
        "log": log,
    }
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    st.update({"index_closes": ix_store, "index_members": ix_members, "risk": risk, "pledge": pledge, "insider": ins, "positions": pos, "pe_hist": pe_hist, "screens": members,
               "alerted": sorted(seen | {a["id"] for a in alerts})[-3000:]})
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(st, separators=(",", ":")), encoding="utf-8")
    return {"seconds": round(time.time() - t0), "nse_calls": n.calls, "followed": len(followed), "alerts": len(alerts),
            "new_alerts": len(fresh), "push": push_result, "log": log, "bytes": OUT_FILE.stat().st_size}


if __name__ == "__main__":
    print(json.dumps(main(), indent=1, default=str))
