"""Weekly check-up email (17 Dec 2026): how each part of Market Hub is doing against NIFTY, Saturday 09:00 IST.

Owner, 17 Dec 2026: "build the weekly check-up email" -- one short email a week that says what is working and what
is not, so nobody has to dig through screens. Reads the files the jobs already publish (no new data, no paid calls):
    docs/data/algo.json              paper trading program (IBKR paper account)
    docs/data/stocks.json            F&O ideas, open (live P&L) and finished
    state/stocks_positions.json      F&O ideas: when each was found and settled
    docs/data/shortlist.json         Shortlist record against NIFTY (track_record)
    docs/data/feed.json              NIFTY closes; the daily NIFTY call's record (close_estimate_record)
The relay sends it (doPost mode=checkup, relay/Alerts.gs), once per week.

    python -m hub.checkup            # build and send (needs RELAY_URL, RELAY_KEY)
    python -m hub.checkup --print    # build and print only
"""
from __future__ import annotations

import json
import os
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from hub import config

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.getenv("CHECKUP_DATA") or ROOT / "docs" / "data")     # overrides: a local test on saved copies
STATE = Path(os.getenv("CHECKUP_STATE") or ROOT / "state")
MIN_SETTLED = 10          # fewer finished trades than this: "too early to judge"


def _load(p: Path) -> dict:
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def day_text(d: date) -> str:
    return f"{d:%a} {d.day} {d:%b} {d.year}"


def rupees(x: float) -> str:
    v = round(float(x))
    n = str(abs(v))   # Indian grouping: 1,23,456
    if len(n) > 3:
        first, last3 = n[:-3], n[-3:]
        groups = []
        while len(first) > 2:
            groups.insert(0, first[-2:])
            first = first[:-2]
        if first:
            groups.insert(0, first)
        n = ",".join(groups) + "," + last3
    return ("+" if v > 0 else "−" if v < 0 else "") + "₹" + n


def pct(x: float) -> str:
    x = round(float(x), 1)
    return ("+" if x > 0 else "−" if x < 0 else "") + f"{abs(x):.1f}%"


def week_bounds(today: date) -> tuple[date, date]:
    """The Mon-Fri week that ended on or before `today` (Saturday's email covers Mon-Fri just gone)."""
    fri = today - timedelta(days=(today.weekday() - 4) % 7)
    return fri - timedelta(days=4), fri


def nifty_week(feed: dict, mon: date, fri: date) -> tuple[float | None, float | None]:
    hist = ((feed.get("indices") or {}).get("NIFTY") or {}).get("history") or []
    before = [h["c"] for h in hist if h["d"] < mon.isoformat()]
    upto = [h["c"] for h in hist if h["d"] <= fri.isoformat()]
    if not before or not upto:
        return None, None
    return (upto[-1] / before[-1] - 1) * 100, upto[-1]


def _found(p: dict) -> date | None:
    t = p.get("recommended_on")
    if not t:
        return None
    t = datetime.fromisoformat(t)
    return (t if t.tzinfo else t.replace(tzinfo=timezone.utc)).astimezone(config.IST).date()


def build(today: date | None = None) -> dict:
    today = today or datetime.now(config.IST).date()
    mon, fri = week_bounds(today)
    in_week = lambda d: d is not None and mon <= d <= fri
    feed, algo = _load(DATA / "feed.json"), _load(DATA / "algo.json")
    stocks, short = _load(DATA / "stocks.json"), _load(DATA / "shortlist.json")
    positions = (_load(STATE / "stocks_positions.json").get("positions") or [])

    sections, verdicts = [], []

    nw, nclose = nifty_week(feed, mon, fri)
    head = f"NIFTY this week: {pct(nw)} (closed at {nclose:,.0f})" if nw is not None else "NIFTY this week: not available"

    # 1. Paper trading program
    if algo.get("totals"):
        t = algo["totals"]
        days = [d for d in algo.get("days") or [] if in_week(date.fromisoformat(d["date"]))]
        wk_pnl, wk_n = sum(d["pnl"] for d in days), sum(d["trades"] for d in days)
        first = (algo.get("days") or [{}])[0].get("date")
        lines = ["Paper trading (NIFTY options, practice account)",
                 f"  This week: {rupees(wk_pnl)} on {wk_n} trade{'s' * (wk_n != 1)}" if wk_n else "  This week: no trades",
                 f"  Since {day_text(date.fromisoformat(first))}: {rupees(t['booked'])} on {t['trades']} trades"
                 f" · {t['wins']} won, {t['losses']} lost" if first else f"  So far: {rupees(t['booked'])}"]
        sections.append(lines)
        if t["trades"] < MIN_SETTLED * 2:
            verdicts.append(f"Paper trading: {rupees(t['booked'])} so far, too few trades to judge")
        else:
            verdicts.append(f"Paper trading: {'making' if t['booked'] > 0 else 'losing'} money ({rupees(t['booked'])})")

    # 2. F&O ideas, as if each were taken
    ideas, fin = stocks.get("ideas") or [], stocks.get("finished") or []
    if ideas or fin or positions:
        rec = [p for p in positions if p.get("recommended")]
        new_wk = sum(1 for p in rec if in_week(_found(p)))
        closed_wk = [p for p in rec if p.get("closed_on") and in_week(date.fromisoformat(p["closed_on"][:10]))]
        won, lost = sum(1 for x in fin if x.get("done") == "WIN"), sum(1 for x in fin if x.get("done") == "LOSS")
        booked = sum(float(x.get("pnl") or 0) for x in fin)
        open_pnl = sum(float(x.get("pnl") or 0) for x in ideas if x.get("pnl") is not None)
        lines = ["F&O ideas (as if each one were taken)",
                 f"  This week: {new_wk} new · {len(closed_wk)} finished"
                 + (f" ({rupees(sum(float(p.get('realized_pnl') or 0) for p in closed_wk))})" if closed_wk else ""),
                 f"  Finished so far: {len(fin)} · {won} won, {lost} lost · {rupees(booked)}",
                 f"  Still open: {len(ideas)} · {rupees(open_pnl)} on the latest prices"]
        sections.append(lines)
        if len(fin) < MIN_SETTLED:
            verdicts.append(f"F&O ideas: too early, {len(fin)} of {MIN_SETTLED} finished"
                            f" ({rupees(booked)} so far, {rupees(open_pnl)} on open ones)")
        else:
            verdicts.append(f"F&O ideas: {'making' if booked > 0 else 'losing'} money ({rupees(booked)}, {won} of {len(fin)} won)")

    # 3. Shortlist against NIFTY (styles still running)
    tr = short.get("track_record") or {}
    for style, v in (tr.get("styles") or {}).items():
        if v.get("removed") or not v.get("closed"):
            continue
        name = style.capitalize()
        exc = float(v.get("avg_excess") or 0)
        wk = [c for c in v.get("closed_detail") or [] if in_week(date.fromisoformat(c["exit"]))]
        since = day_text(date.fromisoformat(tr["first_week"])) if tr.get("first_week") else "the start"
        lines = [f"Shortlist ({name}) against NIFTY, since {since}",
                 f"  Picks that left the list: {v['closed']} · {v.get('beat_nifty', 0)} beat NIFTY"
                 f" · on average {abs(exc):.1f}% {'ahead of' if exc >= 0 else 'behind'} NIFTY a pick",
                 f"  On the list now: {v.get('open', 0)}"]
        if wk:
            lines.insert(1, "  Left the list this week: " + ", ".join(
                f"{c['symbol']} {pct(c['excess'])} vs NIFTY" for c in wk))
        sections.append(lines)
        verdicts.append(f"Shortlist: {'ahead of' if exc >= 0 else 'behind'} NIFTY ({abs(exc):.1f}% a pick on average)")

    # 4. The daily NIFTY call (close estimate)
    ce = (feed.get("close_estimate_record") or {}).get("NIFTY") or {}
    if ce.get("leaned_n"):
        n, hit = int(ce["leaned_n"]), float(ce.get("leaned_hit_pct") or 0)
        sections.append(["Daily NIFTY call (up or down by the close)",
                         f"  Right on {hit:.0f}% of the {n} days it leaned one way (a coin toss is 50%)"])
        verdicts.append(f"Daily NIFTY call: {'too early' if n < 40 else 'better than a coin toss' if hit >= 55 else 'no better than a coin toss'}"
                        f" ({hit:.0f}% right, {n} days)")

    subject = f"Market Hub weekly check-up · week to {day_text(fri)}"
    text = [head, "", "In short:"] + [f"  {v}" for v in verdicts] + [""]
    for s in sections:
        text += s + [""]
    text.append("Details on the dashboard. Next check-up: Sat " + f"{(fri + timedelta(days=8)).day} {(fri + timedelta(days=8)):%b %Y}.")
    return {"week": fri.isoformat(), "subject": subject, "text": "\n".join(text)}


def send(d: dict) -> dict:
    import requests
    url, key = os.getenv("RELAY_URL", ""), os.getenv("RELAY_KEY", "")
    if not url or not key:
        return {"error": "RELAY_URL/RELAY_KEY not set"}
    try:
        return requests.post(url, params={"mode": "checkup", "key": key}, data=json.dumps(d), timeout=60,
                             headers={"Content-Type": "text/plain"}).json()
    except (requests.RequestException, ValueError) as exc:
        return {"error": type(exc).__name__}   # never the URL: it holds the key


if __name__ == "__main__":
    d = build()
    if "--print" in sys.argv:
        print(d["subject"] + "\n\n" + d["text"])
    else:
        r = send(d)
        print(f"[CHECKUP] {d['subject']}: {json.dumps(r)[:200]}")
        if r.get("error"):
            sys.exit(1)
