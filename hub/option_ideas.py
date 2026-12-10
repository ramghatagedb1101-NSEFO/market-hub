"""
The stock option ideas as the owner sees them (10 Dec 2026, owner: "no F&O opportunities from last 1 month").

The screen (hub/stocks.py, rg/) found 11 ideas between 12 and 25 Nov 2026, but each was on screen only until the next run,
which dropped it as "already open" and showed "No trade passes". Now every idea stays in site/stocks.json ("ideas") until
its options expire, with the day it was found and what it would make or lose if closed now; finished ones keep their
result ("finished"). A new idea is emailed at once (relay Alerts.gs, sendIdeas_) and goes on the day's card.

Hypothetical throughout: nothing here knows which ideas were traded. P&L is at mid prices, before charges.
"""
from __future__ import annotations

import json
import os
from datetime import date, datetime, time as dtime, timedelta, timezone

from . import config, holidays

STOCKS_FILE = config.SITE_DIR / "data" / "stocks.json"
TODAY_FILE = config.SITE_DIR / "data" / "today.json"
CLOSE = dtime(15, 30)
MAIL_DAYS = 3          # a new idea whose email failed is tried again on later runs, for this long


def _k(x) -> str:
    """A strike as people read it: 4,200 or 287.5."""
    s = f"{float(x):,.2f}"
    return s.rstrip("0").rstrip(".")


def day_text(d: date) -> str:
    return f"{d:%a} {d.day} {d:%b} {d.year}"


def found_at(p: dict) -> datetime:
    """recommended_on is the runner's clock (UTC, no zone written)."""
    t = datetime.fromisoformat(p["recommended_on"])
    return (t if t.tzinfo else t.replace(tzinfo=timezone.utc)).astimezone(config.IST)


def view_text(p: dict) -> str:
    if p["strategy"] == "IRON_CONDOR":
        return f"Pays if it stays between {_k(p['put_short'])} and {_k(p['call_short'])}"
    return f"Pays if it stays {'above' if p['strategy'] == 'BULL_PUT_SPREAD' else 'below'} {_k(p['short_strike'])}"


def legs_text(p: dict) -> str:
    if p["strategy"] == "IRON_CONDOR":
        return (f"Sell {_k(p['put_short'])} put, buy {_k(p['put_long'])} put, "
                f"sell {_k(p['call_short'])} call, buy {_k(p['call_long'])} call")
    o = "put" if p["strategy"] == "BULL_PUT_SPREAD" else "call"
    return f"Sell {_k(p['short_strike'])} {o}, buy {_k(p['long_strike'])} {o}"


def row(p: dict, mark: dict | None = None, same: list | None = None) -> dict:
    at, size = found_at(p), p["lot_size"] * p["lots"]
    out = {"id": p["id"], "s": p["symbol"], "view": view_text(p), "legs": legs_text(p), "lots": p["lots"], "lot": p["lot_size"],
           "exp": str(p["expiry"])[:10], "at": at.isoformat(timespec="minutes"), "spot0": p.get("spot_at_entry"),
           "get": round(p["net_credit"] * size), "risk": round(p.get("max_loss_total") or p["max_loss"] * size),
           "margin": round(p["capital_at_risk"]) if p.get("margin_source") == "span" else None,
           "credit": p["net_credit"], "stop": p.get("stop_loss_debit"), "target": p.get("profit_target_debit"),
           "pop": p.get("pop_pct"), "limit": bool(p.get("fill_risk")), "res_est": p.get("earnings_basis") == "estimated",
           "same": same or []}
    if p.get("status") in ("WIN", "LOSS"):
        out.update(done=p["status"], pnl=round(p["realized_pnl"]), spot=p.get("settlement_spot"))
    elif mark and mark.get("ok"):
        out.update(pnl=round(mark["unrealised_total"]), cost=mark.get("debit_per_share"), spot=mark.get("mark_spot"),
                   model=mark.get("basis") != "market")
        c = mark.get("debit_per_share")
        if c is not None and out["stop"] is not None and c >= out["stop"]:
            out["state"] = "stop"
        elif c is not None and out["target"] is not None and c <= out["target"]:
            out["state"] = "target"
    return out


def build(positions: list, mark_fn, sector_of) -> dict:
    """{"ideas": open ones, newest first; "finished": settled ones, newest first}. `same`: earlier open ideas of its sector."""
    live = sorted((p for p in positions if p.get("status") == "OPEN"), key=lambda p: p["recommended_on"])
    ideas = []
    for i, p in enumerate(live):
        sec = sector_of(p["symbol"])
        same = sorted({q["symbol"] for q in live[:i] if sec != "OTHER" and sector_of(q["symbol"]) == sec} - {p["symbol"]})
        try:
            mark = mark_fn(p)
        except Exception as exc:       # one unquotable idea must not hide the others
            print(f"  [IDEAS] {p['symbol']}: no price ({type(exc).__name__})")
            mark = None
        ideas.append(row(p, mark, same))
    done = sorted((p for p in positions if p.get("status") in ("WIN", "LOSS")),
                  key=lambda p: (str(p["expiry"]), p["recommended_on"]), reverse=True)
    return {"ideas": ideas[::-1], "finished": [row(p) for p in done]}


# ------------------------------------------------------------------ the day's card
def _prev_close(day: date) -> datetime:
    d = day - timedelta(days=1)
    while not holidays.is_session(d):
        d -= timedelta(days=1)
    return datetime.combine(d, CLOSE, config.IST)


def card_items(day: date, ideas: list | None = None) -> list[dict]:
    """New ideas for `day`'s card: found after the previous session's close and by that day's close (one found at 18:05 is
    for the next session)."""
    if ideas is None:
        try:
            ideas = json.loads(STOCKS_FILE.read_text(encoding="utf-8")).get("ideas") or []
        except (OSError, ValueError):
            ideas = []
    lo, hi = _prev_close(day), datetime.combine(day, CLOSE, config.IST)
    return [{"k": "idea", "i": x["id"], "t": f"New option idea: {x['s']}", "s": [x["s"]],
             "w": f"{x['view']} · expires {day_text(date.fromisoformat(x['exp']))}"}
            for x in ideas if lo < datetime.fromisoformat(x["at"]) <= hi]


def with_ideas(card: dict, ideas: list | None = None) -> dict:
    """The card with its idea rows brought up to date: after the big events, before everything else."""
    items = [x for x in card.get("items") or [] if x.get("k") != "idea"]
    n = sum(1 for x in items if x.get("major"))
    return dict(card, items=items[:n] + card_items(date.fromisoformat(card["d"]), ideas) + items[n:])


def update_card(ideas: list) -> None:
    """Puts new ideas on today's (or the next session's) card between the 08:05 runs."""
    try:
        card = json.loads(TODAY_FILE.read_text(encoding="utf-8"))
        card = with_ideas(card, ideas)
        if card.get("ahead"):
            card["ahead"] = with_ideas(card["ahead"], ideas)
    except (OSError, ValueError, KeyError) as exc:
        print(f"  [IDEAS] day's card not updated ({type(exc).__name__})")
        return
    TODAY_FILE.write_text(json.dumps(card, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


# ------------------------------------------------------------------ the email
def mail(positions: list, rows: list, now: datetime | None = None) -> int:
    """One email for the ideas still marked "due"; the mark changes on the position only when the relay confirms."""
    import requests
    now = now or datetime.now(config.IST)
    due = [p for p in positions if p.get("mail") == "due" and p.get("status") == "OPEN" and now - found_at(p) < timedelta(days=MAIL_DAYS)]
    url, key = os.getenv("RELAY_URL", ""), os.getenv("RELAY_KEY", "")
    if not due or not url or not key:
        return 0
    ids = {p["id"] for p in due}
    body = {"ideas": [dict(x, exp_t=day_text(date.fromisoformat(x["exp"])),
                           at_t=f"{datetime.fromisoformat(x['at']):%H:%M} IST · {day_text(datetime.fromisoformat(x['at']).date())}")
                      for x in rows if x["id"] in ids]}
    try:
        r = requests.post(url, params={"mode": "ideas", "key": key}, data=json.dumps(body), timeout=60,
                          headers={"Content-Type": "text/plain"}).json()
    except (requests.RequestException, ValueError) as exc:
        print(f"  [IDEAS] email not sent ({type(exc).__name__}); tried again next run")   # never the URL: it holds the key
        return 0
    if not r.get("ok"):
        print(f"  [IDEAS] email refused: {str(r.get('error'))[:80]}")
        return 0
    for p in due:
        p["mail"] = "sent" if r.get("sent") else "off"
    return len(due) if r.get("sent") else 0
