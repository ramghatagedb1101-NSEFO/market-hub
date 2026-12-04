"""Scheduled days that move the whole market (4 Dec 2026).

Owner, Fri 4 Dec 2026 (an RBI policy day): "Where was it highlighted on the app, in the alerts, anywhere that today was
the date? Ideally, a full screen size alert should have come ... for anything that is so important. So that it can't
be missed." The dates already existed, but only inside the expiry back-tests (hub/expiry_history.py) and the trading
program's "event day" condition (trader/market.py); nothing ever showed them to the owner. This is now the one list:
  - the expiry back-tests and the trading program read EVENTS from here;
  - hub/feed.py (phone, at app start) and hub/insights.py (dashboard) publish upcoming() as "events": on the day a
    full-screen alert, the day before a line on the home screen;
  - hub/digest.py hands today's and tomorrow's events to the relay, whose morning email leads with them.

Sources (official only): RBI MPC decision days from the RBI's yearly schedule (FY27: press release of 23 Mar 2026;
FY28's comes out about late March 2027 -- add it then; the feed run warns once the list is out of date);
Union Budget days from the Finance Ministry; election result days from the Election Commission.
"""
from __future__ import annotations

from datetime import date, timedelta

EVENTS = {
    "rbi": ["2023-10-06", "2023-12-08", "2024-02-08", "2024-04-05", "2024-06-07", "2024-08-08", "2024-10-09", "2024-12-06",
            "2025-02-07", "2025-04-09", "2025-06-06", "2025-08-06", "2025-10-01", "2025-12-05", "2026-02-06", "2026-04-08",
            "2026-06-05", "2026-08-05", "2026-10-07", "2026-12-04", "2027-02-05"],   # FY27: RBI press release 23 Mar 2026
    "budget": ["2024-02-01", "2024-07-23", "2025-02-01", "2026-02-01", "2027-02-01"],
    "election": ["2024-06-04"],
}
# what the phone, dashboard and email say: title, time (IST) and one short hint
INFO = {
    "rbi": ("RBI policy decision", "10:00", "Repo rate decision. Banks and NIFTY often move sharply around it."),
    "budget": ("Union Budget", "11:00", "Markets often swing through the speech."),
    "election": ("Election results", "08:00", "Counting starts at 08:00 IST. Markets often swing sharply."),
}
# lists that must be extended each year: a warning on the feed run once this many days have passed since the last known
# date (RBI publishes the next year's schedule in late March, about 45 days after the February meeting; the Budget is
# yearly, announced in the autumn)
OVERDUE = {"rbi": 45, "budget": 300}


def upcoming(today: date, days: int = 14) -> list[dict]:
    """Events from today to `days` ahead, oldest first: {d, k, t, at, hint}."""
    end = (today + timedelta(days=days)).isoformat()
    out = [{"d": d, "k": k, "t": INFO[k][0], "at": INFO[k][1], "hint": INFO[k][2]}
           for k, ds in EVENTS.items() for d in ds if today.isoformat() <= d <= end]
    return sorted(out, key=lambda e: (e["d"], e["k"]))


def stale(today: date) -> list[str]:
    """Kinds whose next date should be known by now (the list needs next year's official calendar)."""
    return [k for k, n in OVERDUE.items() if (date.fromisoformat(max(EVENTS[k])) + timedelta(days=n)) <= today]


def warn(today: date) -> None:
    for k in stale(today):
        print(f"::warning title=market event dates::{INFO[k][0]}: no date known after {max(EVENTS[k])}; "
              f"add next year's official dates to hub/market_events.py")


if __name__ == "__main__":
    t = date.today()
    for e in upcoming(t, 120):
        print(e)
    print("needs next year's dates:", stale(t) or "none")
