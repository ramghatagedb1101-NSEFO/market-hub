"""On-time starts for the GitHub jobs (14 Nov 2026).

Since Fri 6 Nov 2026 GitHub has started this repo's scheduled runs 6-9 hours late (close-estimate's 09:20 run at
17:06 IST, market-loop's 08:45 run at 16:26, the 06:15 stock library at ~12:40, live quotes twice a day). GitHub does
not delay a run started by hand (`workflow_dispatch`): those start within seconds. This runs once a minute on the
always-on trading machine (`kicker.timer`) and, at each job's time, asks the relay (`?mode=kick`) to start it; the relay
holds the GitHub key (GH_PAT) that already starts daily.yml and algo-sync.yml. Nothing GitHub-side is stored here.

Every 10 minutes it also calls the relay with no job, so the relay knows the clock is alive. The jobs' own GitHub
schedules stay as backups: a scheduled run asks the relay first (`?mode=kick_seen`) and stops when this clock is alive
and started that job without error.

Live profit (16 Nov 2026, owner: "update the PnL fields in autotrading ... live instead of 10 min"): in market hours it
also sends the trading program's latest summary (status, today, month, totals, open positions, working orders; built
from the journals by trader/summary.py, the same code as the 10-minute site/algo.json) to the relay (?mode=algo_live),
which keeps it in its cache; the dashboard and phone read it with algo.json and refresh every 30 seconds. The program
itself is not touched: a failure here never reaches trading.

The times are the workflows' own cron lines in IST (keep them in step: `python -m trader.selftest` checks it).
"""

from __future__ import annotations

import datetime as dt
import json
import os
import sys
import urllib.parse
import urllib.request

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))

WEEKDAYS = (0, 1, 2, 3, 4)          # Mon-Fri (datetime.weekday())
MON_SAT = (0, 1, 2, 3, 4, 5)
EVERY_DAY = (0, 1, 2, 3, 4, 5, 6)


def _every(step: int, start: str, end: str) -> list[str]:
    """Every `step` minutes from start to end inclusive, as HH:MM."""
    h, m = map(int, start.split(":"))
    eh, em = map(int, end.split(":"))
    out, t, last = [], h * 60 + m, eh * 60 + em
    while t <= last:
        out.append(f"{t // 60:02d}:{t % 60:02d}")
        t += step
    return out


# workflow file -> list of (days, times in IST). Same as each workflow's cron, except daily.yml at 18:05 (the time
# market-loop.yml used to start it: NSE's day files are in by then).
SCHEDULE: dict[str, list[tuple[tuple[int, ...], list[str]]]] = {
    "library.yml": [(EVERY_DAY, ["06:15"])],
    "expiry-history.yml": [((5,), ["07:30"])],
    "kite-reminder.yml": [(WEEKDAYS, ["07:36", "08:33", "09:05", "09:50", "13:50"])],
    "insights.yml": [(MON_SAT, ["08:05"])],
    "summaries.yml": [(EVERY_DAY, ["09:00"])],
    "source-health.yml": [(MON_SAT, ["09:10"])],
    "live.yml": [(WEEKDAYS, _every(5, "08:30", "17:25"))],
    "market-loop.yml": [(WEEKDAYS, ["08:45", "11:45"])],
    "expiry-tape.yml": [(WEEKDAYS, ["09:08", "12:33"])],
    "close-estimate.yml": [(WEEKDAYS, ["09:20", "11:00", "13:00", "14:45"])],
    "option-ideas.yml": [(WEEKDAYS, ["10:07", "14:07"])],
    "expiry-theta.yml": [((0, 1), ["10:00", "12:30", "14:45"])],
    "algo-sync.yml": [(WEEKDAYS, _every(10, "08:30", "15:20") + ["15:35", "16:10"])],
    # breeze.yml: no longer started (27 Nov 2026): the ICICI history download finished; manual runs only.
    "daily.yml": [(WEEKDAYS, ["18:05", "20:30"])],
    "checkup.yml": [((5,), ["09:00"])],
}

HEARTBEAT_EVERY_MIN = 10


def due(now: dt.datetime) -> list[str]:
    """Workflows to start in this IST minute."""
    now = now.astimezone(IST)
    hm, wd = now.strftime("%H:%M"), now.weekday()
    return sorted(wf for wf, rules in SCHEDULE.items() if any(wd in days and hm in times for days, times in rules))


def call_relay(wfs: list[str], timeout: int = 90) -> dict:
    url = os.environ["RELAY_URL"]
    q = urllib.parse.urlencode({"mode": "kick", "key": os.environ["RELAY_KEY"], "wf": ",".join(wfs)})
    req = urllib.request.Request(url + ("&" if "?" in url else "?") + q, headers={"User-Agent": "market-hub-kicker"})
    with urllib.request.urlopen(req, timeout=timeout) as r:   # Apps Script answers through a redirect; urllib follows it
        return json.loads(r.read().decode("utf-8", "replace"))


JOURNALS = "/opt/trader/journal"
LIVE_KEYS = ("asof", "account", "status", "today", "month", "totals", "open", "pending", "pending_at", "suggest")


def live_due(now: dt.datetime) -> bool:
    now = now.astimezone(IST)
    return now.weekday() in WEEKDAYS and "09:14" <= now.strftime("%H:%M") <= "15:50"


def live_summary(journals: str = JOURNALS) -> dict:
    from . import summary
    s = summary.build(summary.read(journals))
    return {k: s.get(k) for k in LIVE_KEYS}


def push_live(timeout: int = 30) -> str:
    body = json.dumps(live_summary(), separators=(",", ":")).encode("utf-8")
    url = os.environ["RELAY_URL"]
    q = urllib.parse.urlencode({"mode": "algo_live", "key": os.environ["RELAY_KEY"]})
    req = urllib.request.Request(url + ("&" if "?" in url else "?") + q, data=body, method="POST",
                                 headers={"User-Agent": "market-hub-kicker", "Content-Type": "text/plain"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        res = json.loads(r.read().decode("utf-8", "replace"))
    if res.get("ok"):
        apply_kill(res.get("kill"))
    return "" if res.get("ok") else str(res.get("error") or res)[:120]


KILL_FILE = "/opt/trader/KILL"


def apply_kill(kill, path: str = KILL_FILE) -> None:
    """The dashboard's emergency stop (17 Nov 2026), from the relay's answer each minute: the file is there while the stop
    is on; the trading program closes everything and opens nothing while it is."""
    if kill:
        if not os.path.exists(path):
            with open(path, "w", encoding="utf-8") as f:
                f.write(str(kill))
    elif os.path.exists(path):
        os.remove(path)


def main() -> int:
    now = dt.datetime.now(IST)
    if live_due(now):
        try:
            err = push_live()
            if err:
                print(f"{now:%H:%M} live profit refused by the relay: {err}")
        except Exception as e:  # noqa: BLE001 -- the next minute sends again; the 10-minute algo.json is the backup
            print(f"{now:%H:%M} live profit not sent ({type(e).__name__}: {str(e)[:120]})")
    wfs = due(now)
    if not wfs and now.minute % HEARTBEAT_EVERY_MIN:
        return 0
    stamp = now.strftime("%a %d %b %Y %H:%M IST")
    try:
        res = call_relay(wfs)
    except Exception as e:  # noqa: BLE001 -- logged; the next minute tries again, GitHub's own schedule is the backup
        print(f"{stamp} relay not reached ({type(e).__name__}: {str(e)[:120]}); wanted: {', '.join(wfs) or 'heartbeat'}")
        return 1
    if res.get("error"):
        print(f"{stamp} relay refused: {res['error']}")
        return 1
    started = res.get("started") or {}
    bad = {k: v for k, v in started.items() if v not in (204, "already")}
    if wfs:
        print(f"{stamp} " + ", ".join(f"{k} {v}" for k, v in started.items()))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
