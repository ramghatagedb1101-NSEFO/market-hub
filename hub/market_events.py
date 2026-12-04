"""What is on in the market each day (4 Dec 2026).

Owner, Fri 4 Dec 2026 (an RBI policy day the app never mentioned): "Where was it highlighted on the app, in the
alerts, anywhere that today was the date? Ideally, a full screen size alert should have come ... So that it can't be
missed." Then: "add fed decisions also, anything that impacts markets for sure" and "daily give alerts something or
the other will be there."

Two parts:
  1. Scheduled market-wide events (official calendars only):
       EVENTS  RBI policy decisions (RBI's yearly MPC schedule; FY27 press release of 23 Mar 2026), Union Budgets
               (Finance Ministry), election results (Election Commission). The expiry back-tests
               (hub/expiry_history.py) and the trading program's "event day" condition (trader/market.py) read this.
       US      US Fed rate decisions (federalreserve.gov FOMC calendar, read 4 Dec 2026, "Last Update: November 18,
               2026"), US inflation (CPI) and US jobs (Employment Situation) releases (bls.gov release schedules, read
               4 Dec 2026). Alerts only: the back-tests and the trading program do not use these.
  2. day_items(): everything on a given day -- those events plus F&O expiries, a market holiday tomorrow, company
     results and board meetings, IPOs opening / closing / listing, and ex-dates of the owner's own companies. Written
     each morning by hub/insights.py (dashboard: insights.json "today"; phone: site/today.json) and by hub/digest.py
     for the morning email. The phone and dashboard show it once a day as a full-screen card.

Times: RBI 10:00 IST, Budget 11:00 IST, election counting 08:00 IST; the Fed's statement 14:00 New York time and the
BLS releases 08:30 New York time, turned into IST with the US daylight-saving rule (second Sunday of March to the
first Sunday of November).

Lists to extend each year (the feed run warns when one is out of date): RBI (late March), Budget (autumn), Fed and
BLS (published the year before).
"""
from __future__ import annotations

from datetime import date, datetime, timedelta

EVENTS = {
    "rbi": ["2023-10-06", "2023-12-08", "2024-02-08", "2024-04-05", "2024-06-07", "2024-08-08", "2024-10-09", "2024-12-06",
            "2025-02-07", "2025-04-09", "2025-06-06", "2025-08-06", "2025-10-01", "2025-12-05", "2026-02-06", "2026-04-08",
            "2026-06-05", "2026-08-05", "2026-10-07", "2026-12-04", "2027-02-05"],   # FY27: RBI press release 23 Mar 2026
    "budget": ["2024-02-01", "2024-07-23", "2025-02-01", "2026-02-01", "2027-02-01"],
    "election": ["2024-06-04"],
}
# US dates (New York calendar day of the announcement)
US = {
    "fed": ["2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17", "2026-07-29", "2026-09-16", "2026-10-28", "2026-12-09",
            "2027-01-27", "2027-03-17", "2027-04-28", "2027-06-09", "2027-07-28", "2027-09-15", "2027-10-27", "2027-11-17",
            "2028-01-26"],
    "us_cpi": ["2026-11-10", "2026-12-10", "2027-01-13", "2027-02-11", "2027-03-10", "2027-04-13", "2027-05-12",
               "2027-06-10", "2027-07-14", "2027-08-11", "2027-09-14", "2027-10-14", "2027-11-10", "2027-12-10"],
    "us_jobs": ["2026-11-06", "2026-12-04", "2027-01-08", "2027-02-05", "2027-03-05", "2027-04-02", "2027-05-07",
                "2027-06-04", "2027-07-02", "2027-08-06", "2027-09-03", "2027-10-08", "2027-11-05", "2027-12-03"],
}
US_TIME = {"fed": (14, 0), "us_cpi": (8, 30), "us_jobs": (8, 30)}       # New York time
# title, time (IST, for the Indian events), one short hint, major (the card's big tiles)
INFO = {
    "rbi": ("RBI policy decision", "10:00 IST", "Repo rate decision. Banks and NIFTY often move sharply around it.", True),
    "budget": ("Union Budget", "11:00 IST", "Markets often swing through the speech.", True),
    "election": ("Election results", "From 08:00 IST", "Markets often swing sharply as counting goes on.", True),
    "fed_open": ("Markets react to the US Fed decision", "", "Indian markets react at today's open.", True),
    "fed": ("US Fed rate decision tonight", "", "Indian markets react tomorrow morning.", False),
    "us_cpi": ("US inflation figures", "", "Moves world markets; India reacts tomorrow.", False),
    "us_jobs": ("US jobs report", "", "Moves world markets; India reacts on the next trading day.", False),
}
INDEX_NAME = {"NIFTY": "NIFTY", "BANKNIFTY": "BANK NIFTY", "SENSEX": "SENSEX"}
# a warning on the feed run when a list needs next year's dates: days after the last known date (RBI, Budget), or
# days before it (the US lists, published well ahead)
OVERDUE = {"rbi": 45, "budget": 300}
AHEAD = {"fed": 60, "us_cpi": 45, "us_jobs": 45}


def _us_dst(d: date) -> bool:
    """US daylight time: second Sunday of March to the first Sunday of November."""
    mar = date(d.year, 3, 8) + timedelta(days=(6 - date(d.year, 3, 8).weekday()) % 7)
    nov = date(d.year, 11, 1) + timedelta(days=(6 - date(d.year, 11, 1).weekday()) % 7)
    return mar <= d < nov


def us_ist(day: str, hm: tuple) -> datetime:
    """New York time on that day -> IST (naive datetime)."""
    d = date.fromisoformat(day)
    return datetime(d.year, d.month, d.day, *hm) + timedelta(hours=9, minutes=30 if _us_dst(d) else 30) + \
        (timedelta(0) if _us_dst(d) else timedelta(hours=1))


def _hm(t: datetime) -> str:
    return f"{t:%H:%M} IST"


def _item(k, t, w="", hint="", major=False, mine=False, syms=None) -> dict:
    x = {"k": k, "t": t}
    if w:
        x["w"] = w
    if hint:
        x["hint"] = hint
    if major:
        x["major"] = True
    if mine:
        x["mine"] = True
    if syms:
        x["s"] = syms
    return x


def macro_items(day: date) -> list[dict]:
    """The scheduled market-wide events falling on an Indian calendar day."""
    out, iso = [], day.isoformat()
    for k, ds in EVENTS.items():
        if iso in ds:
            t, w, hint, major = INFO[k]
            out.append(_item(k, t, w, hint, major))
    for k, ds in US.items():
        for us in ds:
            at = us_ist(us, US_TIME[k])
            if k == "fed":
                # the decision lands in the Indian night: tonight's line on the US day, the big tile on the morning after
                if at.date() == day and at.hour >= 12:
                    out.append(_item("fed", INFO["fed"][0], _hm(at), INFO["fed"][2]))
                elif us == iso and at.date() > day:
                    out.append(_item("fed", INFO["fed"][0], _hm(at) + " (after midnight)", INFO["fed"][2]))
                if (at.date() + timedelta(days=1) if at.hour >= 12 else at.date()) == day:
                    out.append(_item("fed_open", INFO["fed_open"][0], "Announced " + _hm(at) + (" last night" if at.hour >= 12 else ""),
                                     INFO["fed_open"][2], True))
            elif at.date() == day:
                t, _, hint, major = INFO[k]
                out.append(_item(k, t, _hm(at), hint, major))
    return out


def upcoming(today: date, days: int = 14) -> list[dict]:
    """Market-wide events from today to `days` ahead (for the feed: the line before the day, the phone's fallback)."""
    out = []
    for i in range(days + 1):
        d = today + timedelta(days=i)
        out += [dict(x, d=d.isoformat()) for x in macro_items(d)]
    return out


def day_items(day: date, *, calendar=(), ipos=None, corp=(), personal=(), names=None, holidays=(),
              expiring=(), size=None) -> list[dict]:
    """Everything on `day`, the big ones first, then the owner's own companies, then the rest.
    calendar / ipos / corp: insights.json's "calendar", "ipos", "corp_actions"; personal: holdings, watchlist and
    Shortlist; names: symbol -> company name; holidays: NSE trading holidays (ISO dates); expiring: index keys whose
    options expire that day; size: symbol -> market value (to name the biggest companies first)."""
    iso, names, size, personal = day.isoformat(), names or {}, size or {}, set(personal)
    nm = lambda s: names.get(s) or s
    big = lambda ss: sorted(ss, key=lambda s: -(size.get(s) or 0))
    out = macro_items(day)
    nxt = day + timedelta(days=1)
    while nxt.weekday() >= 5:
        nxt += timedelta(days=1)
    if nxt.isoformat() in set(holidays):
        out.append(_item("holiday", "Market closed " + ("tomorrow" if nxt == day + timedelta(days=1) else f"{nxt:%a} {nxt.day} {nxt:%b}"),
                         "", "NSE trading holiday."))
    if expiring:
        out.append(_item("expiry", " and ".join(INDEX_NAME.get(i, i) for i in expiring) + " options expire today", "15:30 IST",
                         "Option prices can swing sharply near the close."))
    res, meet = {}, {}
    for r in calendar or []:
        if r.get("d") != iso or not r.get("s"):
            continue
        (res if "result" in (r.get("p") or "").lower() else meet)[r["s"]] = r.get("p") or "Board meeting"
    mine_res = [s for s in big(res) if s in personal]
    for s in mine_res:
        out.append(_item("result", f"{nm(s)}: results today", "", "", False, True, [s]))
    for s in big(meet):
        if s in personal:
            out.append(_item("meeting", f"{nm(s)}: board meeting ({meet[s].lower()})", "", "", False, True, [s]))
    others = [s for s in big(res) if s not in personal]
    if others:
        head = ", ".join(nm(s) for s in others[:3])
        out.append(_item("results", "Results today: " + head + (f" and {len(others) - 3} more" if len(others) > 3 else ""),
                         "", "", False, False, others))
    for a in corp or []:
        if a.get("ex") == iso and a.get("s") in personal:
            out.append(_item("exdate", f"{nm(a['s'])}: ex-date today ({a.get('t') or a.get('k')})", "",
                             "Shares bought from today do not get it.", False, True, [a["s"]]))
    for r in (ipos or {}).get("rows") or []:
        if r.get("seg") != "main":
            continue
        n = r.get("n") or r.get("s")
        if r.get("o") == iso:
            out.append(_item("ipo", f"IPO opens: {n}", r.get("band") or ""))
        if r.get("c") == iso:
            out.append(_item("ipo", f"IPO last day: {n}", (f"{r['x']:.1f}× bid so far" if r.get("x") else "")))
        if r.get("l") == iso:
            out.append(_item("ipo", f"Listing today: {n}", ""))
    rank = lambda x: (0 if x.get("major") else 1 if x.get("mine") else 2)
    return sorted(out, key=rank)


def expiring(day: date) -> list[str]:
    """Indices whose options expire on `day` (Kite's contract lists, by rule when they cannot be read)."""
    from . import expiries
    out = []
    for ix in INDEX_NAME:
        try:
            if expiries.next_expiry(ix, day - timedelta(days=1)) == day:
                out.append(ix)
        except Exception:
            pass
    return out


def card(day: date, **kw) -> dict:
    """The day's card: everything on `day` (day_items) and the big events of the next three days (the line on Home)."""
    nxt = [e for e in upcoming(day + timedelta(days=1), 3) if e.get("major")]
    return {"d": day.isoformat(), "items": day_items(day, **kw), "next": nxt}


def stale(today: date) -> list[str]:
    """Lists whose next dates should be added now (next year's official calendar)."""
    late = [k for k, n in OVERDUE.items() if date.fromisoformat(max(EVENTS[k])) + timedelta(days=n) <= today]
    return late + [k for k, n in AHEAD.items() if date.fromisoformat(max(US[k])) <= today + timedelta(days=n)]


def warn(today: date) -> None:
    for k in stale(today):
        last = max(EVENTS.get(k) or US.get(k))
        print(f"::warning title=market event dates::{INFO[k][0]}: no date known after {last}; "
              f"add next year's official dates to hub/market_events.py")


if __name__ == "__main__":
    t = date.today()
    for i in range(10):
        d = t + timedelta(days=i)
        print(d, macro_items(d))
    print("needs next year's dates:", stale(t) or "none")
