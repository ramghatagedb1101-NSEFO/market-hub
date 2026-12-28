"""
Tests for the trading program on made-up minute prices (no network, no broker). Run from the repo root:
    python -m trader.selftest
"""
import json
import sys

from .journal import Journal
from .model import Contract, OrderRequest, Settings
from .replay import run

R = []
EXP, PREV = "2026-11-03", "2026-11-02"


def ok(name, cond, detail=""):
    R.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name + (f"  ({detail})" if detail and not cond else ""))


def candles(path: list[tuple[int, int, float]]) -> list:
    """[(day, minute, price)] -> one-minute candles with that price as open, high, low and close."""
    return [[d, m, p, p, p, p, 100, 1000] for d, m, p in path]


def walk(day: int, start: int, prices: list[float]) -> list:
    return candles([(day, start + i, p) for i, p in enumerate(prices)])


class Script:
    """Sends the given requests at the given (day, minute)."""

    def __init__(self, plan: dict, contracts: set):
        self.plan, self.c, self.sent = plan, contracts, set()

    def wants(self, view):
        return self.c

    def step(self, view):
        key = (0 if view.now.strftime("%Y-%m-%d") == PREV else 1, view.now.hour * 60 + view.now.minute - 555)
        if key in self.plan and key not in self.sent:
            self.sent.add(key)
            return self.plan[key]
        return []


def entry(call: dict, put: dict | None = None) -> dict:
    return {"prev_day": PREV, "expiry": EXP, "call": call, "put": put or {}}


def go(e, plan, contracts, s=None, close=None):
    s = s or Settings(strategy="script", stale_seconds=300)
    j = Journal()
    eng = run("NIFTY", e, close, Script(plan, contracts), s, j)
    return eng, j


C = Contract("NIFTY", EXP, 25000.0, "C")
P = Contract("NIFTY", EXP, 25000.0, "P")
buy = lambda c=C, lots=1, **k: OrderRequest(c, "BUY", lots, None, "test", **k)


def test_stop_hit():
    # buy at minute 30 near 100; price slides to 70 -> the 25% stop (about 76.5 on a 102 fill) fires
    e = entry({"25000": walk(0, 30, [100, 98, 95, 90, 85, 80, 75, 70, 65])})
    eng, j = go(e, {(0, 30): [buy()]}, {C})
    fills = [r for r in j.lines if r["kind"] == "fill"]
    ok("stop: buy then stop sell", [f["side"] for f in fills] == ["BUY", "SELL"], fills)
    ok("stop: tagged as the stop", fills[-1]["tag"] == "stop")
    ok("stop: sold near the stop, not at the low", 70 <= fills[-1]["price"] <= 80, fills[-1]["price"])
    ok("stop: order carried its stop price", any(r["kind"] == "order" and r["stop"] for r in j.lines))
    ok("stop: flat afterwards", eng.book.open_legs() == 0)
    loss = -eng.book.pnl()
    ok("stop: loss about a quarter of the premium plus costs", 0.22 * 102 * 65 < loss < 0.35 * 102 * 65, round(loss))


def test_trail():
    # up 30% -> trailing stop replaces the fixed stop; peak 150; fall to 130 -> trail (10% under 150 = 135) fires
    e = entry({"25000": walk(0, 30, [100, 105, 112, 120, 128, 135, 142, 150, 146, 140, 133, 125])})
    eng, j = go(e, {(0, 30): [buy()]}, {C})
    kinds = [r["kind"] for r in j.lines]
    ok("trail: switched on", "trail-on" in kinds)
    on = next(r for r in j.lines if r["kind"] == "trail-on")
    ok("trail: switched on only after the 20% gain", on["price"] >= 1.2 * 102, on["price"])
    fills = [r for r in j.lines if r["kind"] == "fill"]
    ok("trail: exit tagged trail", fills[-1]["tag"] == "trail", fills[-1])
    ok("trail: exit near 10% under the peak", 128 <= fills[-1]["price"] <= 136, fills[-1]["price"])
    ok("trail: profit kept", eng.book.pnl() > 20 * 65, round(eng.book.pnl()))
    ok("trail: one sell only", sum(1 for f in fills if f["side"] == "SELL") == 1)


def test_no_trail_without_gain():
    e = entry({"25000": walk(0, 30, [100, 104, 108, 110, 109, 108])})
    eng, j = go(e, {(0, 30): [buy()]}, {C})
    ok("no trail below the 20% gain", "trail-on" not in [r["kind"] for r in j.lines])
    ok("stop still protecting at the day's end", eng.book.open_legs() == 1)


def test_hedge_has_no_stop():
    e = entry({"25000": walk(0, 30, [100, 90, 80, 70, 60, 50])})
    eng, j = go(e, {(0, 30): [buy(hedge=True)]}, {C})
    order = next(r for r in j.lines if r["kind"] == "order")
    ok("hedge: no stop attached", order["stop"] is None)
    ok("hedge: still held after a fall", eng.book.open_legs() == 1)


def test_kill_switch_no_double_sell():
    # 3 lots would breach the per-order limit; use a small loss limit so one lot trips it before the stop
    s = Settings(strategy="script", stale_seconds=300, max_daily_loss=500, stop_loss=0.5)
    e = entry({"25000": walk(0, 30, [100, 95, 90, 85, 80, 78, 76, 74])})
    eng, j = go(e, {(0, 30): [buy()]}, {C}, s=s)
    kinds = [r["kind"] for r in j.lines]
    ok("kill: tripped by the loss limit", "kill" in kinds)
    ok("kill: stop cancelled before closing", "stop-cancelled" in kinds)
    sells = [r for r in j.lines if r["kind"] == "fill" and r["side"] == "SELL"]
    ok("kill: exactly one sell", len(sells) == 1, sells)
    ok("kill: never short", all(q >= 0 for q in eng.book.qty.values()) and eng.book.open_legs() == 0)


def test_refusals():
    e = entry({"25000": walk(0, 0, [100] * 376)}, {"25000": walk(0, 0, [90] * 376)})
    plan = {(0, 1): [buy()],                                    # 09:16: before 09:20
            (0, 30): [buy(lots=3)],                             # above the per-order limit
            (0, 31): [buy()],                                   # allowed
            (0, 32): [buy()],                                   # already holding
            (0, 33): [OrderRequest(P, "SELL", 1, None, "x", closing=True)]}   # closing nothing
    eng, j = go(e, plan, {C, P})
    why = [r["reason"] for r in j.lines if r["kind"] == "refused"]
    ok("refused: before the entry window", any("outside" in w for w in why), why)
    ok("refused: too many lots", any("above the limit" in w for w in why), why)
    ok("refused: already holding", any("already holding" in w for w in why), why)
    ok("refused: fake closing order", any("does not reduce" in w for w in why), why)
    ok("one order went through", j.count("order") == 1, j.count("order"))


def test_stale_price():
    e = entry({"25000": walk(0, 30, [100])})                    # last trade 09:45, order at 10:15
    eng, j = go(e, {(0, 60): [buy()]}, {C}, s=Settings(strategy="script", stale_seconds=10))
    why = [r["reason"] for r in j.lines if r["kind"] == "refused"]
    ok("refused: old price", any("seconds old" in w for w in why), why)


def test_settlement():
    e = entry({"25000": walk(0, 30, [100, 101, 102])})
    eng, j = go(e, {(0, 30): [buy(hedge=True)]}, {C}, close=25150.0)
    ok("settled at the index close", eng.book.open_legs() == 0 and any(r["kind"] == "settle" for r in j.lines))
    ok("settlement value counted", eng.book.cash > 0, round(eng.book.cash))


def test_condor():
    from .strategies.expiry_condor import ExpiryCondor
    strikes = range(24000, 26050, 50)
    call = {str(k): walk(0, 360, [max(25000 - k, 0) + 60 * 2.718 ** (-abs(k - 25000) / 300)] * 16) for k in strikes}
    put = {str(k): walk(0, 360, [max(k - 25000, 0) + 60 * 2.718 ** (-abs(k - 25000) / 300)] * 16) for k in strikes}
    s = Settings(strategy="expiry_condor", stale_seconds=300)
    j = Journal()
    eng = run("NIFTY", entry(call, put), 25020.0, ExpiryCondor({"m": 1.0, "w": 1.0}), s, j)
    orders = [r for r in j.lines if r["kind"] == "order"]
    ok("condor: four orders at 15:25", len(orders) == 4 and all(r["t"].endswith("15:25:00") for r in orders),
       [(r["t"], r["contract"]) for r in orders])
    ok("condor: wings carry no stop", all(r["stop"] is None for r in orders))
    ok("condor: two sold, two bought", sorted(r["side"] for r in orders) == ["BUY", "BUY", "SELL", "SELL"])
    ok("condor: settled flat", eng.book.open_legs() == 0)


def test_summary():
    from datetime import datetime as dt
    from .summary import build
    # trailing-stop trade: one long round trip, closed by the trailing stop, profit equals the engine's
    e = entry({"25000": walk(0, 30, [100, 105, 112, 120, 128, 135, 142, 150, 146, 140, 133, 125])})
    eng, j = go(e, {(0, 30): [buy()]}, {C})
    s = build(j.lines, now=dt(2026, 11, 2, 16, 0))
    t = s["trades"]
    ok("summary: one trade, closed by the trailing stop", len(t) == 1 and t[0]["why"] == "Trailing stop", t)
    ok("summary: trade profit matches the engine", abs(t[0]["pnl"] - eng.book.pnl()) < 0.01, (t[0]["pnl"], eng.book.pnl()))
    ok("summary: day and month rows", s["days"][0]["date"] == PREV and s["months"][0]["month"] == "2026-11"
       and s["today"]["booked"] == t[0]["pnl"])
    ok("summary: nothing left open", s["open"] == [])
    # stop still working at the day's end: shows as open with its stop
    e = entry({"25000": walk(0, 30, [100, 104, 108, 110, 109, 108])})
    eng, j = go(e, {(0, 30): [buy()]}, {C})
    s = build(j.lines, now=dt(2026, 11, 2, 16, 0))
    o = s["open"]
    ok("summary: open position with its stop-loss", len(o) == 1 and o[0]["protection"].startswith("Stop-loss at"), o)
    ok("summary: open profit valued at the last price", o[0]["mark"] == 108 and o[0]["pnl"] is not None, o)
    pend = s["pending"]
    ok("summary: pending shows the working stop-loss", len(pend) == 1 and pend[0]["type"] == "Stop-loss"
       and pend[0]["side"] == "SELL" and pend[0]["qty"] == 65, pend)
    # a limit buy below the market never fills: pending until the day's end
    e = entry({"25000": walk(0, 30, [100] * 20)})
    eng, j = go(e, {(0, 30): [OrderRequest(C, "BUY", 1, 90.0, "test")]}, {C})
    mid = [r for r in j.lines if r["kind"] == "mark" and r["t"].startswith(PREV + "T10:")]
    ok("summary: unfilled limit order shown as pending during the day",
       any(o["type"] == "Limit" and o["price"] == 90.0 for o in mid[-1]["orders"]), mid[-1]["orders"] if mid else None)
    # condor settled at expiry: four trades, booked total equals the engine's
    from .strategies.expiry_condor import ExpiryCondor
    strikes = range(24000, 26050, 50)
    call = {str(k): walk(0, 360, [max(25000 - k, 0) + 60 * 2.718 ** (-abs(k - 25000) / 300)] * 16) for k in strikes}
    put = {str(k): walk(0, 360, [max(k - 25000, 0) + 60 * 2.718 ** (-abs(k - 25000) / 300)] * 16) for k in strikes}
    st = Settings(strategy="expiry_condor", stale_seconds=300)
    j = Journal()
    eng = run("NIFTY", entry(call, put), 25020.0, ExpiryCondor({}), st, j)
    s = build(j.lines, now=dt(2026, 11, 3, 16, 0))
    ok("summary: condor gives four trades at expiry", len(s["trades"]) == 4 and all(x["why"] == "Expiry" for x in s["trades"]),
       [(x["contract"], x["why"]) for x in s["trades"]])
    ok("summary: condor total matches the engine", abs(s["totals"]["booked"] - eng.book.pnl()) < 0.05,
       (s["totals"]["booked"], eng.book.pnl()))


def test_indicators():
    from datetime import datetime as dt, timedelta as td
    from .indicators import check, completed, ema, resample, rsi, sma
    ok("ind: sma", sma([1, 2, 3, 4], 2) == [None, 1.5, 2.5, 3.5])
    e = ema([1, 2, 3, 4, 5], 3)
    ok("ind: ema seeded with the average", e[2] == 2 and abs(e[3] - 3) < 1e-9 and abs(e[4] - 4) < 1e-9, e)
    r = rsi([float(i) for i in range(30)], 14)
    ok("ind: rsi of a straight rise is 100", r[-1] == 100.0, r[-1])
    r = rsi([100 + (i % 2) for i in range(40)], 14)
    ok("ind: rsi of a flat zigzag is near 50", 40 < r[-1] < 60, r[-1])
    t0 = dt(2026, 11, 2, 9, 15)
    bars = [(t0 + td(minutes=i), 100 + i, 101 + i, 99 + i, 100.5 + i) for i in range(10)]
    rs = resample(bars, 5)
    ok("ind: 5-minute bars", len(rs) == 2 and rs[0][1] == 100 and rs[0][2] == 105 and rs[0][4] == 104.5, rs)
    ok("ind: unfinished minute left out", len(completed(bars, t0 + td(minutes=9, seconds=30))) == 9)
    day = [(t0 + td(minutes=i), 100, 101, 99, 100) for i in range(15)] + [(t0 + td(minutes=15), 100, 103, 100, 102.5)]
    ok("ind: opening range breakout up", check({"type": "orb", "minutes": 15, "dir": "up"}, day, t0 + td(minutes=16), None, None)[0])
    ok("ind: no breakdown at the same time", not check({"type": "orb", "minutes": 15, "dir": "down"}, day, t0 + td(minutes=16), None, None)[0])
    ok("ind: change from yesterday", check({"type": "change", "from": "prev_close", "op": "above", "pct": 2}, day, t0, 100.0, None)[0])
    ok("ind: days to expiry", check({"type": "dte", "op": "<=", "days": 1}, [], t0, None, "2026-11-03")[0])


def _rules_case(strategy, call=None, put=None, index_path=None):
    from .journal import Journal
    from .strategies.rules import Rules
    warm = {"2026-10-30": [[m, 25000, 25001, 24999, 25000, 0] for m in range(376)]}
    path = index_path or [25000] * 15 + [25000 + 3 * i for i in range(1, 361)]
    warm[PREV] = [[m, p, p + 1, p - 1, p, 0] for m, p in enumerate(path)]
    warm[EXP] = [[m, path[-1], path[-1] + 1, path[-1] - 1, path[-1], 0] for m in range(376)]
    e = entry(call or {}, put or {})
    s = Settings(strategy="rules", stale_seconds=300, max_lots_per_order=5)
    j = Journal()
    eng = run("NIFTY", e, None, Rules(strategy), s, j, index_days=warm)
    return eng, j


def test_rules():
    base = {"id": "t1", "name": "ORB call", "index": "NIFTY", "side": "BUY", "right": "C",
            "strike": {"mode": "atm", "steps": 0}, "expiry": "nearest", "lots": 1,
            "window": {"from": "09:30", "until": "14:30"}, "match": "all",
            "signals": [{"type": "orb", "minutes": 15, "dir": "up"}],
            "exits": {"sl": 25, "target": 30, "trail": 0}, "style": "intraday", "max_trades_day": 1}
    strikes = range(24800, 25300, 50)
    rising = {str(k): walk(0, 0, [max(100 + (i - 15) * 2, 100) if k == 25000 else 50 for i in range(376)]) for k in strikes}
    eng, j = _rules_case(base, call=rising)
    orders = [r for r in j.lines if r["kind"] == "order"]
    ok("rules: one entry, at 09:30 or later", len(orders) >= 1 and orders[0]["t"][11:16] >= "09:30", orders[:1])
    ok("rules: bought the at-the-money call", orders and orders[0]["contract"].endswith(" 25000C") and orders[0]["side"] == "BUY")
    ok("rules: stop attached, day-only", orders and orders[0]["stop"] and orders[0]["validity"] == "DAY", orders[:1])
    fills = [r for r in j.lines if r["kind"] == "fill"]
    ok("rules: closed at the target", len(fills) == 2 and fills[1]["tag"] == "target" and fills[1]["side"] == "SELL", fills)
    ok("rules: target near +30%", fills and 1.25 * fills[0]["price"] <= fills[-1]["price"] <= 1.45 * fills[0]["price"],
       [f["price"] for f in fills])
    ok("rules: only one trade that day", len(orders) == 2)        # entry + target close
    # no signal, no trade
    flat = dict(base, signals=[{"type": "orb", "minutes": 15, "dir": "down"}])
    eng, j = _rules_case(flat, call=rising)
    ok("rules: no trade without its signal", j.count("order") == 0)
    # a sold put with its own stop: the put rises, the buy-stop above fires
    short = dict(base, id="t2", side="SELL", right="P", exits={"sl": 20, "target": 0, "trail": 0}, style="carry")
    up_put = {str(k): walk(0, 0, [100 + max(i - 15, 0) for i in range(376)] if k == 25000 else [50] * 376) for k in strikes}
    eng, j = _rules_case(short, put=up_put)
    fills = [r for r in j.lines if r["kind"] == "fill"]
    o = next(r for r in j.lines if r["kind"] == "order")
    ok("rules: sold put gets a buy-stop above, good till cancelled", o["stop"] > 100 and o["validity"] == "GTC", o)
    ok("rules: buy-stop closes the short", len(fills) == 2 and fills[1]["side"] == "BUY" and fills[1]["tag"] == "stop", fills)
    ok("rules: short closed near +20%", fills and 1.15 * fills[0]["price"] <= fills[-1]["price"] <= 1.35 * fills[0]["price"],
       [f["price"] for f in fills])
    ok("rules: flat after the stop", eng.book.open_legs() == 0)
    # exit-by time: no target, no stop hit; closed at 15:15
    timed = dict(base, id="t3", exits={"sl": 90, "target": 0, "trail": 0, "exit_by": "11:00"})
    eng, j = _rules_case(timed, call=rising)
    fills = [r for r in j.lines if r["kind"] == "fill"]
    ok("rules: closed at the exit-by time", len(fills) == 2 and fills[1]["tag"] == "time-exit"
       and fills[1]["t"][11:16] <= "11:02", [(f["t"], f["tag"]) for f in fills])
    # trailing in points: switch after +20 points, trail 10 points
    trail = dict(base, id="t4", exits={"sl": 25, "target": 0, "trail_after_type": "points", "trail_after": 20,
                                       "trail_type": "points", "trail": 10})
    peak = {str(k): walk(0, 0, [100] * 16 + [100 + 3 * i for i in range(1, 20)] + [157 - 2 * i for i in range(1, 30)] + [99] * 312
                         if k == 25000 else [50] * 376) for k in strikes}
    eng, j = _rules_case(trail, call=peak)
    fills = [r for r in j.lines if r["kind"] == "fill"]
    on = [r for r in j.lines if r["kind"] == "trail-on"]
    ok("rules: points trailing switched on", on and on[0]["by_type"] == "points", on[:1])
    ok("rules: trailing exit about 10 points under the peak", fills and fills[-1]["tag"] == "trail"
       and 140 <= fills[-1]["price"] <= 150, [(f["price"], f["tag"]) for f in fills])


def test_compare_and_groups():
    from datetime import datetime as dt, timedelta as td
    from .indicators import check
    t0 = dt(2026, 11, 2, 9, 15)
    y = [(dt(2026, 10, 30, 9, 15) + td(minutes=i), 100, 102, 98, 100) for i in range(376)]
    today = [(t0 + td(minutes=i), 100 + i * 0.1, 100.2 + i * 0.1, 99.9 + i * 0.1, 100.1 + i * 0.1) for i in range(60)]
    bars = y + today
    now = t0 + td(minutes=60)
    cmp = lambda left, op, right, tf=1, ctx=None: check({"type": "compare", "left": left, "op": op, "right": right, "tf": tf},
                                                         bars, now, None, "2026-11-03", ctx)
    ok("compare: index above yesterday's high", cmp({"src": "price"}, ">", {"src": "prev_high"})[0])
    ok("compare: index crosses above yesterday's high on the right bar", not cmp({"src": "price"}, "crosses_above", {"src": "prev_high"})[0])
    ok("compare: today's low vs a number", cmp({"src": "day_low"}, "<", {"src": "value", "value": 100})[0])
    ok("compare: % from yesterday's close", cmp({"src": "chg_prev"}, ">", {"src": "value", "value": 5})[0], cmp({"src": "chg_prev"}, ">", {"src": "value", "value": 5})[1])
    ok("compare: EMA 9 above EMA 21 in a rise", cmp({"src": "ema", "n": 9}, ">", {"src": "ema", "n": 21})[0])
    ok("compare: ATR is positive", cmp({"src": "atr", "n": 14}, ">", {"src": "value", "value": 0})[0])
    from .indicators import adx
    trend = [(t0 + td(minutes=i), 100 + i, 101 + i, 99.5 + i, 100.8 + i) for i in range(80)]
    chop = [(t0 + td(minutes=i), 100, 100.6 + (i % 2) * .2, 99.4 - (i % 2) * .2, 100 + (.3 if i % 2 else -.3)) for i in range(80)]
    a_t, a_c = adx(trend, 14)[-1], adx(chop, 14)[-1]
    ok("ADX: a steady trend reads strong (> 50)", a_t is not None and a_t > 50, a_t)
    ok("ADX: back-and-forth reads weak (< 20)", a_c is not None and a_c < 20, a_c)
    ok("ADX: none before 2 x period bars", adx(trend[:27], 14)[-1] is None and adx(trend[:28], 14)[-1] is not None)
    ok("compare: ADX above 25 in a steady rise", cmp({"src": "adx", "n": 14}, ">", {"src": "value", "value": 25})[0])
    ok("compare: option price under a level", cmp({"src": "opt_price"}, "<", {"src": "value", "value": 150}, ctx={"opt_price": 120})[0])
    ok("compare: option price over a level is false", not cmp({"src": "opt_price"}, ">", {"src": "value", "value": 150}, ctx={"opt_price": 120})[0])
    ok("compare: days to expiry", cmp({"src": "dte"}, "<=", {"src": "value", "value": 1})[0])
    ok("compare: opening-range high known after 15 minutes", cmp({"src": "price"}, ">", {"src": "orb_high", "n": 15})[0])
    # groups in a full replay: (breakdown) or (option price under 150) -> trades; with "all" -> no trade
    strikes = range(24800, 25300, 50)
    flatcall = {str(k): walk(0, 0, [100] * 376) for k in strikes}
    base = {"id": "g1", "name": "groups", "index": "NIFTY", "side": "BUY", "right": "C", "strike": {"mode": "atm", "steps": 0},
            "expiry": "nearest", "lots": 1, "window": {"from": "09:30", "until": "14:30"}, "exits": {"sl": 25, "target": 0, "trail": 0},
            "style": "intraday", "max_trades_day": 1,
            "groups": [{"match": "all", "signals": [{"type": "orb", "minutes": 15, "dir": "down"}]},
                       {"match": "all", "signals": [{"type": "compare", "left": {"src": "opt_price"}, "op": "<", "right": {"src": "value", "value": 150}}]}],
            "groups_match": "any"}
    eng, j = _rules_case(base, call=flatcall)
    o = [r for r in j.lines if r["kind"] == "order"]
    ok("groups: any group true -> trades", len(o) >= 1 and "option price" in o[0]["reason"], o[:1])
    eng, j = _rules_case(dict(base, groups_match="all"), call=flatcall)
    ok("groups: all groups needed -> no trade", j.count("order") == 0)
    from .strategies.rules import clean
    c = clean({"groups": [{"signals": [{"type": "compare", "left": {"src": "opt_price"}, "op": "crosses_above", "right": {"src": "value", "value": 1}},
                                       {"type": "compare", "left": {"src": "nonsense"}, "op": ">", "right": {"src": "value"}}]}]})
    ok("clean: option-price cross turned into a plain comparison, unknown data dropped",
       len(c["groups"][0]["signals"]) == 1 and c["groups"][0]["signals"][0]["op"] == ">", c["groups"])


def test_regime_autopilot_by_strategy():
    from datetime import datetime as dt, timedelta as td
    from .autopilot import choose, MIN_TRADES
    from .regime import classify
    from .summary import build
    y0, t0 = dt(2026, 10, 30, 9, 15), dt(2026, 11, 2, 9, 15)
    calm = [(y0 + td(minutes=i), 100 + (i % 2) * .2, 100.3 + (i % 2) * .2, 99.9 + (i % 2) * .2, 100.1 + (i % 2) * .2) for i in range(376)]
    def day(path, wiggle=0.1):
        return [(t0 + td(minutes=i), p, p + wiggle, p - wiggle, p) for i, p in enumerate(path)]
    now = t0 + td(minutes=60)
    up = calm + day([100 + i * 0.02 for i in range(60)])
    ok("regime: steady rise is a trend up", classify(up, now, "2026-11-05")[0] == "trend_up", classify(up, now, "2026-11-05"))
    down = calm + day([100 - i * 0.02 for i in range(60)])
    ok("regime: steady fall is a trend down", classify(down, now, "2026-11-05")[0] == "trend_down")
    flat = calm + day([100 + (0.05 if i % 10 < 5 else -0.05) for i in range(60)])
    ok("regime: back and forth is range-bound", classify(flat, now, "2026-11-05")[0] == "range", classify(flat, now, "2026-11-05"))
    wild = calm + day([100 + (1.5 if (i // 5) % 2 else -1.5) for i in range(60)], wiggle=1.0)
    ok("regime: wide swings going nowhere are volatile", classify(wild, now, "2026-11-05")[0] == "volatile", classify(wild, now, "2026-11-05"))
    ok("regime: expiry day comes first", classify(up, now, "2026-11-02")[0] == "expiry_day")
    ok("regime: no reading before 09:30", classify(calm + day([100] * 10), t0 + td(minutes=10), "2026-11-05")[0] is None)

    items = [{"id": "a", "name": "A", "index": "NIFTY", "conditions": ["trend_up"]},
             {"id": "b", "name": "B", "index": "NIFTY", "conditions": ["trend_up", "range"]},
             {"id": "c", "name": "C", "index": "NIFTY", "conditions": ["range"]},
             {"id": "f", "name": "F", "index": "NIFTY", "conditions": []}]
    bt = {"a": {"by_regime": {"trend_up": {"trades": 12, "wins": 7, "pnl": 2400}}},
          "b": {"by_regime": {"trend_up": {"trades": 20, "wins": 12, "pnl": 3000}}},
          "c": {"by_regime": {"range": {"trades": 4, "wins": 3, "pnl": 900}}}}
    it, why, sc = choose(items, {"NIFTY": "trend_up"}, bt, {}, "f")
    ok("autopilot: best average among tagged and qualified", it["id"] == "a", (it, why))
    paper = {"b": {"trend_up": {"trades": 5, "wins": 5, "pnl": 3000}}}
    it, why, sc = choose(items, {"NIFTY": "trend_up"}, bt, paper, "f")
    ok("autopilot: paper results add to the record", it["id"] == "b", (it, why))
    it, why, sc = choose(items, {"NIFTY": "range"}, bt, {}, "f")
    ok("autopilot: too few trades -> fallback", it["id"] == "f" and "fallback" in why, (it, why))
    it, why, sc = choose(items, {"NIFTY": "range"}, bt, {}, None)
    ok("autopilot: no fallback -> watch only", it is None and "watching only" in why, why)
    it, why, sc = choose(items, {"NIFTY": "volatile"}, bt, {}, None)
    ok("autopilot: untagged condition -> watch only", it is None)
    loser = {"a": {"by_regime": {"trend_up": {"trades": 30, "wins": 5, "pnl": -4000}}}}
    it, why, sc = choose(items[:1], {"NIFTY": "trend_up"}, loser, {}, None)
    ok("autopilot: a losing record never qualifies", it is None)

    rows = [{"t": "2026-11-02T09:20:00", "kind": "start", "strategy": "A one", "strategy_id": "a"},
            {"t": "2026-11-02T09:30:00", "kind": "order", "contract": "NIFTY 2026-11-03 25000C", "side": "BUY", "order": "1", "tag": "s:a", "reason": "A one: x", "regime": "trend_up"},
            {"t": "2026-11-02T09:30:00", "kind": "fill", "contract": "NIFTY 2026-11-03 25000C", "side": "BUY", "qty": 65, "price": 100, "charges": 20, "tag": "s:a", "order": "1"},
            {"t": "2026-11-02T10:00:00", "kind": "fill", "contract": "NIFTY 2026-11-03 25000C", "side": "SELL", "qty": 65, "price": 130, "charges": 20, "tag": "target", "order": "2"},
            {"t": "2026-11-02T10:30:00", "kind": "order", "contract": "NIFTY 2026-11-03 24900P", "side": "BUY", "order": "3", "tag": "s:b", "reason": "B two: y", "regime": "range"},
            {"t": "2026-11-02T10:30:00", "kind": "fill", "contract": "NIFTY 2026-11-03 24900P", "side": "BUY", "qty": 65, "price": 80, "charges": 20, "tag": "s:b", "order": "3"},
            {"t": "2026-11-02T11:00:00", "kind": "fill", "contract": "NIFTY 2026-11-03 24900P", "side": "SELL", "qty": 65, "price": 60, "charges": 20, "tag": "stop", "order": "4"}]
    sm = build(rows, now=dt(2026, 11, 2, 16))
    bs = sm["by_strategy"]
    ok("by strategy: two strategies, biggest profit first", [x["name"] for x in bs] == ["A one", "B two"], bs)
    ok("by strategy: profit after charges", bs[0]["pnl"] == 30 * 65 - 40 and bs[1]["pnl"] == -20 * 65 - 40, bs)
    ok("by strategy: each trade names its strategy and condition",
       {(t["strategy"], t["regime"]) for t in sm["trades"]} == {("A one", "trend_up"), ("B two", "range")}, sm["trades"])
    ok("by strategy: paper record by condition", sm["by_strategy_regime"]["a"]["trend_up"]["trades"] == 1, sm["by_strategy_regime"])


def test_week():
    """An expiry with every session from the owner's files ("days"): four sessions, the day's loss stop resets."""
    days = ["2026-10-29", "2026-10-30", PREV, EXP]

    class DayScript(Script):
        def step(self, view):
            self.seen = getattr(self, "seen", []) + [(view.now.strftime("%Y-%m-%d"), view.feed.is_day_before(EXP))]
            key = (view.now.strftime("%Y-%m-%d"), view.now.hour * 60 + view.now.minute - 555)
            if key in self.plan and key not in self.sent:
                self.sent.add(key)
                return self.plan[key]
            return []

    e = {"days": days, "expiry": EXP, "call": {"25000": walk(0, 30, [100, 95, 90, 85, 80, 78, 76, 74]) +
                                                      walk(1, 30, [80, 82, 84, 86]) + walk(3, 30, [90, 91])}, "put": {}}
    s = Settings(strategy="script", stale_seconds=300, max_daily_loss=500, stop_loss=0.5)
    sc = DayScript({(days[0], 30): [buy()], (days[1], 31): [buy()]}, {C})
    j = Journal()
    eng = run("NIFTY", e, 25100.0, sc, s, j)
    seen = sorted({d for d, _ in sc.seen})
    ok("week: all four sessions stepped", seen == days, seen)
    ok("week: day-before only on the day before expiry", {d for d, b in sc.seen if b} == {PREV})
    kills = [r for r in j.lines if r["kind"] == "kill"]
    ok("week: day one stopped by its loss limit", len(kills) == 1 and kills[0]["t"].startswith(days[0]), kills)
    orders = [r for r in j.lines if r["kind"] == "order"]
    ok("week: next day trades again (the day's stop resets)", any(r["t"].startswith(days[1]) for r in orders),
       [r["t"] for r in j.lines if r["kind"] in ("order", "refused")])
    ok("week: settled on expiry day", any(r["kind"] == "settle" for r in j.lines) or eng.book.open_legs() == 0)


def test_range_filter():
    """Range Filter (owner's TradingView script, 14 Nov 2026): ready after per + 2*per - 2 bars, the filter only moves
    when price leaves its range, a buy only after a sell state, and the signal type works through check()."""
    from datetime import datetime, timedelta
    from .indicators import range_filter, check
    up = [100 + i * 0.5 for i in range(80)]
    down = [up[-1] - i * 0.5 for i in range(1, 81)]
    flat = [down[-1] + (0.3 if i % 2 else -0.3) for i in range(60)]
    xs = up + down + up[:0] + [down[-1] + i * 0.6 for i in range(1, 81)] + flat
    r = range_filter(xs, 10, 1.0)
    first = next(i for i, v in enumerate(r["filt"]) if v is not None)
    ok("range filter: first value after per + 2*per - 2 bars", first == 10 + 19 - 1, first)
    moves = sum(1 for i in range(first + 1, len(xs)) if r["filt"][i] != r["filt"][i - 1])
    ok("range filter: holds still inside its range", moves < len(xs) - first - 1, moves)
    b, s = [i for i, v in enumerate(r["buy"]) if v], [i for i, v in enumerate(r["sell"]) if v]
    ok("range filter: a sell on the fall and a buy on the rise", s and b and s[0] < b[-1], (b, s))
    ok("range filter: buys and sells alternate", all(x < y for x, y in zip(sorted(s + b), sorted(s + b)[1:])), (b, s))
    t0 = datetime(2026, 11, 13, 9, 15)
    bars = [(t0 + timedelta(minutes=i), x, x, x, x) for i, x in enumerate(xs)]
    st_ok, why = check({"type": "range_filter", "per": 10, "mult": 1.0, "tf": 1, "dir": "up"}, bars, t0 + timedelta(minutes=len(xs)), None, None)
    ok("range filter: signal reads the state", st_ok == (r["state"][-1] == 1) and "Range Filter" in why, why)


def test_fast_signals():
    """Back-test speed (14 Nov 2026): grouping carried on minute by minute and answers kept per tf-minute bar must
    give exactly what working everything out from scratch gives, every minute, over two sessions."""
    import random
    from datetime import datetime, timedelta
    from . import indicators as I
    rnd, bars, x = random.Random(7), [], 25000.0
    for day in (datetime(2026, 11, 12, 9, 15), datetime(2026, 11, 13, 9, 15)):
        for m in range(375):
            o = x
            x += rnd.uniform(-12, 12)
            bars.append((day + timedelta(minutes=m), o, max(o, x) + 3, min(o, x) - 3, x))
    sigs = [{"type": "supertrend", "period": 10, "mult": 3, "tf": 5, "dir": d} for d in ("buy", "sell", "up")] +            [{"type": "rsi", "period": 14, "tf": 3, "op": "crosses_above", "level": 55},
            {"type": "ma_cross", "ma": "ema", "fast": 9, "slow": 21, "tf": 15, "dir": "up"},
            {"type": "range_filter", "per": 20, "mult": 2, "tf": 5, "dir": "buy"}]
    I._RS.clear(); I._CHK.clear()
    same_rs = same_chk = True
    for n in range(1, len(bars) + 1, 3):
        now = bars[n - 1][0] + timedelta(minutes=1)
        b = I.completed(bars, now)
        same_rs &= b == bars[:n] and all(I.resample(b, tf) == I.resample_plain(b, tf) for tf in (3, 5, 15))
        for s in sigs:
            fast = I.check(s, b, now, None, None)
            slow = I._check_tf(s["type"], s, I.resample_plain(b, int(s["tf"])), int(s["tf"]))
            same_chk &= fast == slow
    ok("fast signals: grouping matches the plain one every minute", same_rs)
    ok("fast signals: kept answers match fresh ones every minute", same_chk)


def test_both_directions():
    """Both directions (owner, 14 Nov 2026): the call on the call side's signal, then the put side's signal closes the
    call and buys the put (a reversal), all day-only and closed at the exit time."""
    d = {"id": "tb", "name": "Both ways", "index": "NIFTY", "side": "BUY", "right": "C",
         "strike": {"mode": "atm", "steps": 0}, "expiry": "nearest", "lots": 1,
         "window": {"from": "09:30", "until": "14:30"},
         "groups": [{"match": "all", "signals": [{"type": "change", "from": "open", "op": "above", "pct": 0.3}]}],
         "put_groups": [{"match": "all", "signals": [{"type": "change", "from": "open", "op": "below", "pct": -0.3}]}],
         "exits": {"sl": 90, "target": 0, "trail": 0, "exit_by": "15:15"}, "style": "intraday", "max_trades_day": 3}
    path = [25000] * 15 + [25000 + 3 * i for i in range(1, 51)] + [25150 - 4 * i for i in range(1, 101)]
    path += [path[-1]] * (376 - len(path))
    flat = {str(k): walk(0, 0, [100] * 376) for k in range(24600, 25400, 50)}
    eng, j = _rules_case(d, call=flat, put=dict(flat), index_path=path)
    orders = [r for r in j.lines if r["kind"] == "order"]
    sides = [(r["contract"][-1], r["side"], bool(r.get("closing"))) for r in orders]
    ok("both ways: call bought on the call signal", sides[:1] == [("C", "BUY", False)], sides)
    ok("both ways: put signal closes the call, then buys the put", sides[1:3] == [("C", "SELL", True), ("P", "BUY", False)], sides)
    ok("both ways: put closed at the exit time", sides[-1:] == [("P", "SELL", True)] and eng.book.open_legs() == 0, sides)


def test_recorder_merge():
    """IBKR day recorder (14 Nov 2026): a new day slots into a stored week in date order, old rows keep their dates,
    a stored day is never overwritten, and the expiry is marked complete only on its expiry day."""
    from trader import recorder as R
    store = {}
    R.load_gz = lambda p: json.loads(json.dumps(store[p])) if p in store else None
    R.save_gz = lambda p, b, m: store.__setitem__(p, json.loads(json.dumps(b))) or 1
    R.load = lambda p: json.loads(json.dumps(store[p])) if p in store else None
    R.save = lambda p, b, m, merge=False: store.__setitem__(p, json.loads(json.dumps(b)))
    wk = f"{R.WEEKS}/NIFTY/2026-11-17.json.gz"
    store[wk] = {"days": ["2026-11-11", "2026-11-13"], "expiry": "2026-11-17", "call": {"25000": [[0, 0, 1, 1, 1, 1, 5, 9], [1, 0, 2, 2, 2, 2, 5, 9]]},
                 "put": {}, "source": "owner files"}
    body = {"index": "NIFTY", "day": "2026-11-12", "expiries": ["2026-11-17"],
            "options": {"2026-11-17": {"call": {"25000": [[0, 7, 7, 7, 7, 3]], "25100": [[5, 4, 4, 4, 4, 1]]}, "put": {}}}}
    R.merge_week(body)
    e = store[wk]
    assert e["days"] == ["2026-11-11", "2026-11-12", "2026-11-13"], e["days"]
    assert e["call"]["25000"] == [[0, 0, 1, 1, 1, 1, 5, 9], [1, 0, 7, 7, 7, 7, 3, 0], [2, 0, 2, 2, 2, 2, 5, 9]], e["call"]["25000"]
    assert e["call"]["25100"] == [[1, 5, 4, 4, 4, 4, 1, 0]] and "IBKR" in e["source"]
    assert "added" not in R.merge_week(body) and store[wk]["days"] == e["days"]          # stored day left alone
    assert R.EXP_DONE not in store                                                     # not complete yet
    R.merge_week(dict(body, day="2026-11-17"))
    assert store[R.EXP_DONE]["NIFTY_2026-11-17"]["weeks"] is True


def test_market_signals():
    """Market signals (14 Nov 2026): the PREVIOUS session's figures only, shares as %, event days, cleaning."""
    from datetime import datetime as _dt
    from trader.indicators import check as sig_check
    from trader.market import Market
    from trader.strategies.rules import clean
    say = ok

    def check(cond, name, detail=""):
        say(name, cond, detail)
    t = {"2026-11-12": {"vix": 14.0, "NIFTY": {"iv": 12.0, "iv_pct": 40.0, "pcr": 0.9}, "fii": {"fut": -0.2}},
         "2026-11-13": {"vix": 19.0, "NIFTY": {"iv": 18.0, "iv_pct": 85.0, "pcr": 1.3}, "fii": {"fut": -0.31}},
         "2026-11-16": {"holiday": True}}
    m = Market(t)
    check(m.prev("NIFTY", "2026-11-13")["iv_pct"] == 40.0, "market: the day's own figures are never used", m.prev("NIFTY", "2026-11-13"))
    p = m.prev("NIFTY", "2026-11-17")
    check(p["iv_pct"] == 85.0 and p["vix"] == 19.0 and p["fii_fut"] == -31.0, "market: last session before the day, past a holiday", p)
    check(m.prev("NIFTY", "2026-11-01") == {}, "market: nothing before the table starts")
    fl = Market(t, {"2026-11-12": {"fii_cash": 1500.0}, "2026-11-13": {"fii_cash": -900.0, "sp500_chg": -0.4},
                    "2026-11-17": {"news_score": 2}})
    q = fl.prev("NIFTY", "2026-11-17")
    check(q["fii_cash"] == -900.0 and q["sp500_chg"] == -0.4 and "news_score" not in q,
          "diary: last session's flows; no news input", q)
    check(fl.prev("NIFTY", "2026-11-13")["fii_cash"] == 1500.0, "diary: never the same day's flows")
    stale = m.prev("NIFTY", "2026-12-20")
    check(stale.get("iv_pct") is None and stale.get("vix") is None, "market: figures more than a week old are not used", stale)
    sig = {"type": "compare", "left": {"src": "iv_pct"}, "op": ">", "right": {"src": "value", "value": 70}, "tf": 5}
    fired, words = sig_check(sig, [], _dt(2026, 11, 17, 9, 30), None, "2026-11-17", dict(p))
    check(fired and "85" in words, "market: IV percentile above 70 fires on the figures", words)
    fired, _ = sig_check(sig, [], _dt(2026, 11, 13, 9, 30), None, "2026-11-17", m.prev("NIFTY", "2026-11-13"))
    check(not fired, "market: and not on the day before")
    fired, _ = sig_check(sig, [], _dt(2026, 11, 17, 9, 30), None, "2026-11-17", {})
    check(not fired, "market: no table, no entry")
    ev = {"type": "event", "when": "today", "kinds": ["rbi"]}
    check(sig_check(ev, [], _dt(2026, 10, 7, 10, 0), None, None)[0] and not sig_check(ev, [], _dt(2026, 10, 8, 10, 0), None, None)[0],
          "event: RBI policy day only")
    check(sig_check(dict(ev, when="not_today"), [], _dt(2026, 10, 8, 10, 0), None, None)[0], "event: 'not today' outside it")
    d = clean({"name": "x", "groups": [{"match": "all", "signals": [sig, ev, {"type": "event", "kinds": ["bogus"]}]}]})
    sg = d["groups"][0]["signals"]
    check(sg[0]["left"]["src"] == "iv_pct" and sg[1]["kinds"] == ["rbi"] and len(sg[2]["kinds"]) == 3, "market: kept by the cleaner", sg)


def test_packages():
    """Multi-leg positions (14 Nov 2026, step 2): all legs or none, wings first, one combined stop, shorts closed first,
    one trade in the summary; a strangle and a condor built from the strategy's settings."""
    from .summary import build
    sc, sp = Contract("NIFTY", EXP, 25100.0, "C"), Contract("NIFTY", EXP, 24900.0, "P")
    wc, wp = Contract("NIFTY", EXP, 25200.0, "C"), Contract("NIFTY", EXP, 24800.0, "P")
    ex = {"sl_type": "pct", "sl": 50, "target_type": "pct", "target": 0, "trail": 0, "exit_by": "15:15"}
    pk = lambda: [OrderRequest(sc, "SELL", 1, None, "t", group="g1", group_exits=ex),
                  OrderRequest(sp, "SELL", 1, None, "t", group="g1", group_exits=ex),
                  OrderRequest(wc, "BUY", 1, None, "t", group="g1", group_exits=ex, hedge=True),
                  OrderRequest(wp, "BUY", 1, None, "t", group="g1", group_exits=ex, hedge=True)]
    n = 12
    calls = {"25100": walk(0, 30, [50, 50, 60, 70, 85, 100, 110, 110, 110, 110, 110, 110]),
             "25200": walk(0, 30, [20, 20, 24, 28, 33, 38, 40, 40, 40, 40, 40, 40])}
    puts = {"24900": walk(0, 30, [50] * n), "24800": walk(0, 30, [20] * n)}
    eng, j = go(entry(calls, puts), {(0, 30): pk()}, {sc, sp, wc, wp})
    fills = [r for r in j.lines if r["kind"] == "fill"]
    ok("package: four legs filled, wings first", len(fills) >= 4 and [f["side"] for f in fills[:4]] == ["BUY", "BUY", "SELL", "SELL"],
       [(f["side"], f["contract"]) for f in fills[:4]])
    po = next((r for r in j.lines if r["kind"] == "package-open"), None)
    ok("package: opened as a credit", po and po["credit"] and po["premium"] > 0, po)
    ok("package: no stop on the hedged legs", all(not r.get("stop") for r in j.lines if r["kind"] == "order"))
    closes = fills[4:]
    ok("package: combined stop closed all four, shorts bought back first",
       len(closes) == 4 and {f["tag"] for f in closes} == {"stop"} and [f["side"] for f in closes[:2]] == ["BUY", "BUY"],
       [(f["side"], f["tag"]) for f in closes])
    ok("package: flat afterwards, closed in the journal", eng.book.open_legs() == 0 and j.count("package-closed") == 1)
    sm = build(j.lines)
    ok("package: one trade in the summary with four legs", len(sm["trades"]) == 1 and len(sm["trades"][0]["legs"]) == 4,
       [t.get("contract") for t in sm["trades"]])
    ok("package: summary profit matches the book", abs(sm["trades"][0]["pnl"] - eng.book.pnl()) < 1,
       (sm["trades"][0]["pnl"], round(eng.book.pnl(), 2)))
    # a leg without a price: the whole package is refused, nothing is sent
    eng, j = go(entry(calls, {"24900": walk(0, 30, [50] * n)}), {(0, 30): pk()}, {sc, sp, wc, wp})
    ok("package: refused whole when a leg has no price", j.count("fill") == 0 and
       any(r["kind"] == "refused" and r["side"] == "package" for r in j.lines))
    # built from a strategy's settings: a sold strangle 2 strikes out, flat index
    base = {"id": "pk", "name": "Strangle", "index": "NIFTY", "lots": 1, "expiry": "nearest",
            "structure": {"kind": "strangle", "side": "SELL", "width": 2},
            "window": {"from": "09:30", "until": "14:30"}, "match": "all",
            "signals": [{"type": "weekday", "days": [1, 2, 3, 4, 5]}],
            "exits": {"sl_type": "pct", "sl": 50, "target_type": "pct", "target": 40, "trail": 0}, "style": "intraday",
            "max_trades_day": 1}
    strikes = range(24700, 25350, 50)
    falling = {str(k): walk(0, 0, [max(1.0, (60 - (k - 25000) * 0.3) * (1 - min(i, 120) / 200)) for i in range(376)]) for k in strikes}
    eng, j = _rules_case(base, call=falling, put=falling, index_path=[25000] * 376)
    orders = [r for r in j.lines if r["kind"] == "order" and not r.get("closing")]
    ok("strangle: two sold legs, 2 strikes out", sorted(o["contract"][-6:] for o in orders) == ["24900P", "25100C"]
       and all(o["side"] == "SELL" for o in orders), [(o["side"], o["contract"]) for o in orders])
    ok("strangle: emergency stops at IBKR on the unhedged short legs", all(o["stop"] for o in orders), [o["stop"] for o in orders])
    ok("strangle: closed together at the target", j.count("package-closed") == 1 and
       {r["tag"] for r in j.lines if r["kind"] == "fill" and r["side"] == "BUY"} == {"target"})
    # condor legs from the settings
    from .strategies.rules import legs_of, structure
    ks = [24700 + 50 * i for i in range(13)]
    legs = legs_of(structure({"kind": "iron_condor", "width": 2, "wing": 2}), ks, 6)
    ok("condor: sells 2 out, buys 4 out", legs == [(25100, "C", "SELL"), (24900, "P", "SELL"), (25200, "C", "BUY"), (24800, "P", "BUY")], legs)
    legs = legs_of(structure({"kind": "spread", "right": "P", "width": 0, "wing": 3}), ks, 6)
    ok("spread: put debit spread from ATM", legs == [(25000, "P", "BUY"), (24850, "P", "SELL")], legs)
    ok("condor: too short a chain gives none", legs_of(structure({"kind": "iron_condor", "width": 5, "wing": 5}), ks, 6) is None)


def test_session_rules():
    """SEBI 15 Oct 2026 circular (from 7 Dec 2026): index options to 15:45 on normal days, 15:30 on their expiry day."""
    from .session import busy_until, exit_cap, last_minute, option_close
    ok("session: 15:30 before 7 Dec 2026", option_close("2026-12-04") == "15:30" and last_minute("2026-12-04") == 375)
    ok("session: 15:45 from 7 Dec 2026", option_close("2026-12-07") == "15:45" and last_minute("2026-12-09") == 390)
    ok("session: 15:30 on the contract's expiry day", option_close("2026-12-08", True) == "15:30")
    ok("session: worker and bot keep clear to 15:50", busy_until("2026-12-09") == "15:50" and busy_until("2026-11-16") == "15:35")
    ok("session: exit capped only on expiry day", exit_cap("2026-12-08", "2026-12-08") == "15:28" and exit_cap("2026-12-07", "2026-12-08") is None)
    # an exit time of 15:40 on the expiry day closes at 15:28 instead of never
    late = {"sl_type": "pct", "sl": 50, "target_type": "pct", "target": 0, "trail": 0, "exit_by": "15:40", "validity": "DAY"}
    e = entry({"25000": walk(1, 30, [100] * 346)})
    eng, j = go(e, {(1, 30): [buy(exits=late)]}, {C})
    closes = [r for r in j.lines if r["kind"] == "fill" and r["side"] == "SELL"]
    ok("session: a 15:40 exit on expiry day closes at 15:28", closes and closes[0]["tag"] == "time-exit" and closes[0]["t"][11:16] <= "15:29",
       [(c["t"], c["tag"]) for c in closes])


def test_kicker_matches_crons():
    """The trading machine's on-time starts (trader/kicker.py, 14 Nov 2026) use the same times as each workflow's own
    GitHub schedule (kept as the backup), so the two never drift apart."""
    import pathlib
    import re as _re
    from trader import kicker
    wf_dir = pathlib.Path(__file__).resolve().parent.parent / ".github" / "workflows"

    def expand(field, lo, hi):
        out = set()
        for part in field.split(","):
            step = 1
            if "/" in part:
                part, step = part.split("/")
                step = int(step)
            if part == "*":
                a, b = lo, hi
            elif "-" in part:
                a, b = map(int, part.split("-"))
            else:
                a = b = int(part)
            out.update(range(a, b + 1, step))
        return out

    for wf, rules in kicker.SCHEDULE.items():
        text = (wf_dir / wf).read_text(encoding="utf-8")
        ok(f"kicker: {wf} can be started by hand", "workflow_dispatch" in text)
        ok(f"kicker: {wf} skips a late schedule", "mode=kick_seen" in text)
        crons = set()
        for line in _re.findall(r'cron:\s*"([^"]+)"', text):
            mi, hr, _, _, dw = line.split()
            for h in expand(hr, 0, 23):
                for m in expand(mi, 0, 59):
                    for d in expand(dw.replace("7", "0"), 0, 6):     # cron: 0 = Sunday; UTC -> IST
                        t = h * 60 + m + 330
                        dd = (d + t // 1440) % 7
                        t %= 1440
                        crons.add(((dd + 6) % 7, f"{t // 60:02d}:{t % 60:02d}"))
        mine = {(d, t) for days, times in rules for d in days for t in times}
        if wf == "daily.yml":                                       # 18:05 by design (see kicker.SCHEDULE)
            crons = {(d, "18:05" if t == "18:00" else t) for d, t in crons}
        ok(f"kicker: {wf} same times as its cron", mine == crons, sorted(mine ^ crons)[:6])
    from datetime import datetime as _dt
    ok("kicker: Mon 09:20 IST starts close-estimate and algo-sync and live",
       kicker.due(_dt(2026, 11, 16, 9, 20, tzinfo=kicker.IST)) == ["algo-sync.yml", "close-estimate.yml", "live.yml"],
       kicker.due(_dt(2026, 11, 16, 9, 20, tzinfo=kicker.IST)))
    ok("kicker: Sat 09:20 IST starts nothing", kicker.due(_dt(2026, 11, 14, 9, 20, tzinfo=kicker.IST)) == [])


def test_no_ceiling_when_trailing():
    """16 Nov 2026: once the trailing stop has taken over, the target no longer caps the trade (owner: "let it multiply")."""
    ex = {"sl_type": "pct", "sl": 25, "target_type": "pct", "target": 25, "trail_after_type": "pct", "trail_after": 20,
          "trail_type": "pct", "trail": 10, "exit_by": None, "validity": "DAY"}
    e = entry({"25000": walk(0, 30, [100, 110, 122, 135, 150, 170, 190, 205, 200, 190, 180, 175])})
    eng, j = go(e, {(0, 30): [buy(exits=ex)]}, {C})
    fills = [r for r in j.lines if r["kind"] == "fill"]
    ok("no ceiling: trailing switched on", "trail-on" in [r["kind"] for r in j.lines])
    ok("no ceiling: not closed at the 25% target", fills[-1]["tag"] != "target", fills[-1])
    ok("no ceiling: closed by the trailing stop near 10% under the peak", fills[-1]["tag"] == "trail" and fills[-1]["price"] >= 170,
       fills[-1])
    e2 = entry({"25000": walk(0, 30, [100, 104, 108, 112, 115, 118, 119])})
    ex2 = dict(ex, target=15)
    eng2, j2 = go(e2, {(0, 30): [buy(exits=ex2)]}, {C})
    f2 = [r for r in j2.lines if r["kind"] == "fill"]
    ok("no ceiling: a target below the trailing start still closes", f2[-1]["tag"] == "target", f2[-1])


def test_emergency_stop():
    """17 Nov 2026: the dashboard's emergency stop closes everything and opens nothing; switching a strategy back on lifts
    only that stop; the per-minute helper keeps the KILL file in step with the relay."""
    import os as _os
    import tempfile
    from datetime import datetime as _dt
    from trader import kicker
    from trader.engine import KILL_REASON, Engine
    eng = Engine(None, None, None, Settings(), Journal())
    if True:
        eng.dash_kill(_dt(2026, 11, 17, 10, 5), True)
        ok("stop: kill switch on", eng.guard.killed == KILL_REASON)
        eng.dash_kill(_dt(2026, 11, 17, 10, 6), False)
        ok("stop: resume lifts it", eng.guard.killed is None)
        eng.guard.kill("day's loss limit")
        eng.dash_kill(_dt(2026, 11, 17, 10, 7), False)
        ok("stop: resume never lifts the loss limit", eng.guard.killed == "day's loss limit")
    with tempfile.TemporaryDirectory() as d:
        p = d + "/KILL"
        kicker.apply_kill("2026-11-17T10:05", p)
        on = _os.path.exists(p)
        kicker.apply_kill(None, p)
        ok("stop: KILL file follows the relay", on and not _os.path.exists(p))


def test_fill_idle():
    """17 Nov 2026: when the strategy in charge is done for the day, a strategy that passed testing with a record in the
    market condition now takes over; none with a record there, and it watches."""
    from trader.autopilot import fill_choice, is_done

    class _S:
        def __init__(self, trades, until, mx=1):
            self.trades, self.d = trades, {"max_trades_day": mx, "window": {"from": "10:00", "until": until}}
    ok("fill: open position is not done", not is_done(_S(1, "10:10"), 2, "11:00"))
    ok("fill: trades used is done", is_done(_S(1, "14:30"), 0, "11:00"))
    ok("fill: window over is done", is_done(_S(0, "10:10"), 0, "11:00"))
    ok("fill: still in its window is not done", not is_done(_S(0, "14:30"), 0, "11:00"))
    ok("fill: watching is done", is_done(None, 0, "11:00"))
    from datetime import datetime as _dt
    s1 = _S(1, "10:10"); s1.last_entry = _dt(2026, 11, 17, 10, 0, 1)
    ok("fill: orders sent but not filled is not done (17 Nov 10:00)", not is_done(s1, 0, "10:00", pending=2, now=_dt(2026, 11, 17, 10, 0, 2)))
    ok("fill: within 2 minutes of an entry is not done", not is_done(s1, 0, "10:01", pending=0, now=_dt(2026, 11, 17, 10, 1, 0)))
    ok("fill: done once filled, closed and 2 minutes on", is_done(s1, 0, "10:30", pending=0, now=_dt(2026, 11, 17, 10, 30)))
    P = [{"key": "a", "name": "Strangle", "by_regime": {"expiry_day": {"trades": 62, "profit": 11172, "won": 46}},
          "strategy": {"id": "p_a", "name": "Strangle", "index": "NIFTY"}},
         {"key": "b", "name": "Trend call", "by_regime": {"trend_up": {"trades": 30, "profit": 9000, "won": 18},
                                                         "range": {"trades": 3, "profit": 5000, "won": 3}},
          "strategy": {"id": "p_b", "name": "Trend call", "index": "NIFTY"}}]
    ok("fill: best record in the condition now", (fill_choice(P, {"NIFTY": "trend_up"}, set())[0] or {}).get("id") == "p_b")
    ok("fill: too few trades in that condition watches", fill_choice(P, {"NIFTY": "range"}, set())[0] is None)
    ok("fill: no record in that condition watches", fill_choice(P, {"NIFTY": "volatile"}, set())[0] is None)
    ok("fill: a finished strategy is not picked again", fill_choice(P, {"NIFTY": "trend_up"}, {"p_b"})[0] is None)


def test_feed_frozen():
    """20 Nov 2026: an index price that stands still for 3 minutes in market hours (or never arrives) is a dead feed."""
    from datetime import datetime as _dt, timedelta as _td
    from trader.indicators import feed_frozen
    t0, s = _dt(2026, 11, 19, 9, 20), {}
    ok("feed: first price is fine", not feed_frozen(s, 25500.0, t0))
    ok("feed: same price 2 minutes on is fine", not feed_frozen(s, 25500.0, t0 + _td(minutes=2)))
    ok("feed: same price 3 minutes on is dead", feed_frozen(s, 25500.0, t0 + _td(minutes=3)))
    ok("feed: a move resets it", not feed_frozen(s, 25501.0, t0 + _td(minutes=4)) and not feed_frozen(s, 25501.0, t0 + _td(minutes=6)))
    s2 = {}
    ok("feed: no price yet is fine at first", not feed_frozen(s2, None, t0))
    ok("feed: no price for 3 minutes is dead", feed_frozen(s2, None, t0 + _td(minutes=3)))
    import inspect
    from trader import ibkr as _ib
    from trader.indicators import WATCH_UNTIL
    ok("feed: not watched from 15:15 (IBKR's index stands still to the close)", WATCH_UNTIL == "15:15"
       and '< WATCH_UNTIL' in inspect.getsource(_ib.IBKR.index_bars))


def test_holidays_reload():
    """24 Nov 2026: the machine had no holiday list and traded-as-usual on Guru Nanak Jayanti; algo-sync now copies it,
    and a running program picks up a new or changed list without a restart."""
    import json as _j, os as _os, tempfile
    from datetime import date as _d
    from pathlib import Path as _P
    import hub.holidays as h
    old_file, old_cache, old_stamp = h.FILE, h._cache, h._stamp
    try:
        f = _P(tempfile.mkdtemp()) / "holidays.json"
        h.FILE, h._cache, h._stamp = f, None, None
        ok("holidays: no list -> weekdays are sessions", h.is_session(_d(2026, 11, 24)))
        f.write_text(_j.dumps({"days": ["2026-11-24"]}), encoding="utf-8")
        ok("holidays: a list arriving later is read at once", not h.is_session(_d(2026, 11, 24)))
        f.write_text(_j.dumps({"days": ["2026-11-24", "2026-12-25"]}), encoding="utf-8")
        _os.utime(f, (f.stat().st_atime, f.stat().st_mtime + 5))
        ok("holidays: a changed list is read again", not h.is_session(_d(2026, 12, 25)) and h.is_session(_d(2026, 11, 23)))
    finally:
        h.FILE, h._cache, h._stamp = old_file, old_cache, old_stamp


def test_suggest():
    """23 Nov 2026: simulated trades listed as steps to copy by hand (open, stop, close and why, still held)."""
    from trader.summary import build
    rows = [{"t": "2026-11-23T00:00:12", "kind": "start", "strategy": "autopilot", "orders": "simulated"},
            {"t": "2026-11-23T10:00:01", "kind": "order", "contract": "NIFTY 2026-11-23 25950C", "side": "SELL", "lots": 1, "order": "S1", "stop": 52.2},
            {"t": "2026-11-23T10:00:03", "kind": "fill", "contract": "NIFTY 2026-11-23 25950C", "side": "SELL", "qty": 65, "price": 17.15, "tag": "s:x", "order": "S1"},
            {"t": "2026-11-23T10:00:03", "kind": "fill", "contract": "NIFTY 2026-11-23 25350P", "side": "SELL", "qty": 65, "price": 13.9, "tag": "s:x", "order": "S3"},
            {"t": "2026-11-23T11:40:00", "kind": "fill", "contract": "NIFTY 2026-11-23 25950C", "side": "BUY", "qty": 65, "price": 5.1, "tag": "target", "order": "S5"}]
    s = build(rows, _dt_now := __import__("datetime").datetime(2026, 11, 23, 12, 0))["suggest"]
    ok("suggest: newest first, close with its reason", s[0]["side"] == "BUY" and not s[0]["opens"] and s[0]["why"] == "Target", s[0])
    ok("suggest: opening sell with its stop, now closed", s[2]["opens"] and s[2]["stop"] == 52.2 and s[2]["held"] is False and s[2]["lots"] == 1, s[2])
    ok("suggest: the put still held", s[1]["opens"] and s[1]["held"] is True, s[1])
    rows[0]["orders"] = "ibkr"
    ok("suggest: none when orders go to IBKR", build(rows, _dt_now)["suggest"] == [])


def test_morning_inputs():
    """23 Nov 2026: the 09:30 autopilot reading had no opening gap (IBKR's previous close not in yet) and no US close
    (FRED a day late); both now come from the last data that has them."""
    from datetime import date as _d, datetime as _dt
    from trader.autopilot import us_close
    from trader.indicators import prev_session_close
    bars = [(_dt(2026, 11, 19, 15, 29), 25510, 25515, 25509, 25514.3), (_dt(2026, 11, 20, 9, 15), 25367.9, 25418.4, 25353.85, 25371.3)]
    ok("inputs: previous close from yesterday's last minute", prev_session_close(bars, _d(2026, 11, 20)) == 25514.3)
    ok("inputs: no bars, no close", prev_session_close([], _d(2026, 11, 20)) is None)
    f = {"2026-11-18": {"sp500_chg": -0.23, "nasdaq_chg": 0.42}, "2026-11-19": {"fii_cash": 5993.34}}
    ok("inputs: US close from the last session that has one", us_close(f, _d(2026, 11, 20)) == {"session": "2026-11-18", "sp500": -0.23, "nasdaq": 0.42})


def test_us_close_lag():
    """1 Dec 2026: FRED's S&P 500 for last night was blank at the open in every morning copy from 20 to 30 Nov 2026 but
    one, so live rules read "not ready" while back-tests read the figure. Both now read a session at least two days
    back, the latest that has the figure (the real morning copies below)."""
    from trader.market import Market
    from trader.autopilot import us_close
    from datetime import date as _d
    # the diary as it stood at 08:12 IST Fri 27 Nov 2026 (25 Nov S&P late, 26 Nov a US holiday)
    morn = {"2026-11-23": {"sp500_chg": 4.73, "nasdaq_chg": 6.51}, "2026-11-24": {"sp500_chg": -0.5, "nasdaq_chg": -1.48},
            "2026-11-25": {"nasdaq_chg": -0.62}, "2026-11-26": {"usdinr_chg": -0.33}}
    full = dict(morn, **{"2026-11-25": {"sp500_chg": -0.25, "nasdaq_chg": -0.62}})
    live, test = Market({}, morn).prev("NIFTY", "2026-11-27"), Market({}, full).prev("NIFTY", "2026-11-27")
    ok("us lag: live reads a figure, not a blank", live.get("sp500_chg") == -0.5 and live.get("nasdaq_chg") == -0.62, live)
    ok("us lag: back-test reads the same S&P figure", test.get("sp500_chg") == -0.25 and live.get("usdinr_chg") == -0.33, test)
    # the morning copies of Wed 25 and Thu 26 Nov: live and back-test now agree exactly
    m25 = {"2026-11-20": {"sp500_chg": -3.7}, "2026-11-23": {"sp500_chg": 4.73}, "2026-11-24": {}}
    f25 = dict(m25, **{"2026-11-24": {"sp500_chg": -0.5}})
    ok("us lag: Wed reads Mon, live = back-test", Market({}, m25).prev("NIFTY", "2026-11-25")["sp500_chg"]
       == Market({}, f25).prev("NIFTY", "2026-11-25")["sp500_chg"] == 4.73)
    ok("us lag: Tue reads Fri", Market({}, {"2026-11-27": {"sp500_chg": 1.6}, "2026-11-30": {"sp500_chg": 0.65}}).prev("NIFTY", "2026-12-01")["sp500_chg"] == 1.6)
    ok("us lag: nothing within a week -> blank", Market({}, {"2026-11-01": {"sp500_chg": 1}}).prev("NIFTY", "2026-11-27")["sp500_chg"] is None)
    ok("us lag: the journal shows what the rules read", us_close(morn, _d(2026, 11, 27))
       == {"session": "2026-11-24", "sp500": -0.5, "nasdaq": -0.62, "nasdaq_session": "2026-11-25"}, us_close(morn, _d(2026, 11, 27)))


def test_research_us_retest():
    """1 Dec 2026: research ideas that read a US close are tested again under the new rule, under their own key."""
    from trader.research import COST_VERSION, US_RULE, current
    base = {"cost": COST_VERSION, "stored": True}
    us = {"groups": [{"signals": [{"type": "compare", "left": {"src": "sp500_chg"}, "op": "<", "right": {"src": "value", "value": -1}}]}]}
    ok("retest: a flows idea on the old rule is stale", not current(dict(base, family="flows_follow")))
    ok("retest: a condor idea stays current", current(dict(base, family="vol_condor")))
    ok("retest: a Gemini idea waits for its file check", not current(dict(base, family="ai")))
    ok("retest: an idea reading the S&P is stale", not current(dict(base, family="ai", strategy=us)))
    ok("retest: once re-tested it is current", current(dict(base, family="flows_follow", us_rule=US_RULE)))
    ok("retest: an older cost is stale anyway", not current({"cost": COST_VERSION - 1, "stored": True, "us_rule": US_RULE}))
    # 1 Dec 2026, 16:00: the picker reads the gzip files, re-queues US readers under their own key, marks the rest
    from trader.research import stale_us
    flat = {"groups": [{"signals": [{"type": "compare", "left": {"src": "vix"}, "op": "<", "right": {"src": "value", "value": 20}}]}]}
    files = {"aaa": {"strategy": us}, "bbb": {"strategy": flat}, "ccc": None}
    led = {k: dict(base, family="ai", name=k) for k in files}
    led["ddd"] = dict(base, family="flows_follow", name="ddd")
    seen = []

    def read(path):
        k = path.rsplit("/", 1)[-1].split(".")[0]
        seen.append(k)
        if k == "ddd":
            raise OSError("refused")
        return files[k]
    q = stale_us(led, 50, log=lambda *_: None, read=read)
    ok("retest: a US reader is queued under its own key", [d.get("_key") for _, d, _, _ in q] == ["aaa"])
    ok("retest: no US close or no file: marked", led["bbb"].get("us_rule") == US_RULE and led["ccc"].get("us_rule") == US_RULE)
    ok("retest: a failed read is not marked", "us_rule" not in led["ddd"] and current(led["bbb"]) and not current(led["ddd"]))
    ok("retest: each file read once", sorted(seen) == ["aaa", "bbb", "ccc", "ddd"])
    seen.clear()
    stale_us(led, 50, log=lambda *_: None, read=read)
    ok("retest: marked ones are not read again", sorted(seen) == ["aaa", "ddd"])


def test_official_prev_close():
    """1 Dec 2026: without IBKR's close at 09:30, the opening gap uses NSE's official close, not the frozen 15:15 minute."""
    from trader.market import Market, last_close
    m = Market({"2026-11-27": {"NIFTY": {"close": 25607.2}}, "2026-11-30": {"NIFTY": {"close": 26150.55}},
                "2026-12-01": {"NIFTY": {"close": 1}}})
    ok("close: the session before the day", last_close(m, "NIFTY", "2026-12-01") == 26150.55)
    ok("close: never the day's own", last_close(m, "NIFTY", "2026-12-02") == 1.0)
    ok("close: none for another index", last_close(m, "BANKNIFTY", "2026-12-01") is None)
    ok("close: none when older than a week", last_close(m, "NIFTY", "2026-12-20") is None)


def test_sim_broker():
    """22 Nov 2026 (IBKR switched off program orders for India): orders are filled by the program on live quotes; the
    stop, the trailing stop and expiry settlement work, and the book survives a restart."""
    import os
    import tempfile
    from datetime import datetime as _dt
    import sys as _sys
    import types
    from trader.model import Contract, OrderRequest, Quote
    try:
        import ib_async  # noqa: F401
    except ImportError:                                        # the laptop: no IBKR library; nothing here talks to IBKR
        stub = types.ModuleType("ib_async")
        for n in ("Index", "LimitOrder", "Option", "Order", "StopOrder", "Stock"):
            setattr(stub, n, object)
        stub.IB = lambda: None
        _sys.modules["ib_async"] = stub
    from trader import sim as simmod
    path = os.path.join(tempfile.mkdtemp(), "sim_book.json")
    c = Contract("NIFTY", "2026-11-24", 25800.0, "C")
    now = [_dt(2026, 11, 23, 10, 0)]
    Q = {}
    simmod.datetime = type("D", (), {"now": staticmethod(lambda: now[0])})
    try:
        def broker():
            b = simmod.SimIBKR(path)
            b.quotes = lambda: Q
            b._index_close = lambda idx, day, n: 25900.0
            return b
        b = broker()
        Q[c] = Quote(100.0, 101.0, 100.5, now[0])
        oid = b.submit(OrderRequest(c, "BUY", 1, None, "test"), Q[c], now[0], stop=75.0)
        f = b.poll_fills()
        ok("sim: entry fills at the ask", len(f) == 1 and f[0].price == 101.0 and f[0].qty == 65 and f[0].order_id == oid, f)
        ok("sim: the stop is live after the entry", b.stops[c]["live"] and b.held() == {c: 65})
        Q[c] = Quote(140.0, 141.0, 140.5, now[0])
        ok("sim: trailing stop starts", bool(b.trail(c, 10, now[0])) and b.stops[c]["stop"] == 126.45, b.stops.get(c))
        Q[c] = Quote(160.0, 161.0, 160.5, now[0]); b.poll_fills()
        ok("sim: trailing stop follows the best price", b.stops[c]["stop"] == 144.45, b.stops[c])
        b2 = broker()                                          # a restart
        ok("sim: book and stop survive a restart", b2.held() == {c: 65} and b2.restore() == 1 and b2.avg_costs() == {c: 101.0})
        Q[c] = Quote(144.0, 145.0, 144.5, now[0])
        f = b2.poll_fills()
        ok("sim: trailing stop hit, sells at the bid", len(f) == 1 and f[0].side == "SELL" and f[0].price == 144.0 and f[0].tag == "trail", f)
        ok("sim: position closed", b2.held() == {} and not b2.stops)
        Q[c] = Quote(100.0, 101.0, 100.5, _dt(2026, 11, 23, 9, 58))
        b2.submit(OrderRequest(c, "BUY", 1, None, "test"), Q[c], now[0])
        ok("sim: an old quote does not fill", b2.poll_fills() == [])
        Q[c] = Quote(99.0, 102.0, 100.5, now[0])
        b2.waiting = [(o, r) for o, r in b2.waiting]; b2.waiting[0][1].limit = 101.0
        ok("sim: a limit below the ask waits", b2.poll_fills() == [])
        Q[c] = Quote(99.0, 100.0, 99.5, now[0])
        ok("sim: fills once the ask reaches the limit", [x.price for x in b2.poll_fills()] == [100.0])
        now[0] = _dt(2026, 11, 24, 15, 30)
        f = b2.poll_fills()
        ok("sim: settled at 15:30 on expiry day at its value", len(f) == 1 and f[0].price == 100.0 and f[0].tag == "expiry"
           and f[0].side == "SELL" and b2.held() == {}, f)
    finally:
        simmod.datetime = _dt


def test_refused():
    """20 Nov 2026: an order IBKR refused shows on the app (status.refused, with what and why) until the next day."""
    from trader.summary import build
    rows = [{"t": "2026-11-20T00:00:00", "kind": "start", "strategy": "autopilot"},
            {"t": "2026-11-20T11:56:00", "kind": "order", "contract": "NIFTY 2026-11-23 25550C", "side": "BUY", "lots": 1, "order": "538"},
            {"t": "2026-11-20T11:56:01", "kind": "refused", "order": "538", "why": "API orders for NSE instruments are not allowed"}]
    r = build(rows)["status"]["refused"]
    ok("refused: shown with the order's contract and time", r == {"t": "2026-11-20T11:56:00", "contract": "NIFTY 2026-11-23 25550C",
                                                                 "why": "API orders for NSE instruments are not allowed"}, r)
    rows.append({"t": "2026-11-21T00:00:00", "kind": "start", "strategy": "autopilot"})
    ok("refused: gone the next day", build(rows)["status"]["refused"] is None)


def test_feed_watch():
    """20 Nov 2026 (owner: "The error should appear on the app"): a dead index price is renewed; still dead after a
    second renewal it is "down" (the app shows it); moving again it is "ok" and the summary drops the warning."""
    from datetime import datetime as _dt, timedelta as _td
    from trader.indicators import FeedWatch
    from trader.summary import build
    w, t0, m = FeedWatch(), _dt(2026, 11, 19, 9, 20), lambda k: _dt(2026, 11, 19, 9, 20) + _td(minutes=k)
    ok("watch: live price, nothing", w.check("NIFTY", 25500.0, t0) == (False, None) and w.check("NIFTY", 25501.0, m(1)) == (False, None))
    r1 = w.check("NIFTY", 25501.0, m(4))
    ok("watch: 3 minutes still -> renew, retry", r1[0] and r1[1]["state"] == "retry", r1)
    ok("watch: same dead price just after -> nothing yet", w.check("NIFTY", 25501.0, m(5)) == (False, None))
    r2 = w.check("NIFTY", 25501.0, m(8))
    ok("watch: still dead after the renewal -> down", r2[0] and r2[1]["state"] == "down" and r2[1]["since"] == "2026-11-19T09:21:00", r2)
    ok("watch: dead price just after the second renewal -> nothing", w.check("NIFTY", 25501.0, m(11)) == (False, None))
    r3 = w.check("NIFTY", 25501.0, m(14))
    ok("watch: third renewal, no new event", r3 == (True, None), r3)
    r4 = w.check("NIFTY", 25512.5, m(15))
    ok("watch: moving again -> ok", r4[1] and r4[1]["state"] == "ok", r4)
    ok("watch: no price ever -> renew after 3 minutes", w.check("BANKNIFTY", None, t0) == (False, None) and w.check("BANKNIFTY", None, m(3))[0])
    rows = [{"t": "2026-11-19T00:00:00", "kind": "start", "strategy": "autopilot"},
            {"t": "2026-11-19T09:28:00", "kind": "feed", "index": "NIFTY", "state": "down", "since": "2026-11-19T09:21:00"}]
    ok("watch: summary shows the warning", build(rows)["status"]["feed"] == {"NIFTY": "2026-11-19T09:21:00"})
    rows.append({"t": "2026-11-19T09:32:00", "kind": "feed", "index": "NIFTY", "state": "ok"})
    ok("watch: summary drops it when prices return", build(rows)["status"]["feed"] == {})


def test_first_choice():
    """17 Nov 2026: autopilot puts a strategy that passed testing and suits the market now first; only when none does,
    the evening's market-match pick (with the gap rule); never one already done for the day. The US close is logged."""
    from datetime import date as _d
    from trader.autopilot import first_choice, us_close
    P = [{"key": "a", "name": "Strangle", "by_regime": {"expiry_day": {"trades": 62, "profit": 11172, "won": 49}},
          "strategy": {"id": "p_a", "name": "Strangle", "index": "NIFTY"}}]
    b = {"passed": P, "match_pick": {"asof": "2026-11-16", "key": "m", "name": "Put buy", "total": 25204, "won": 4,
                                     "strategy": {"name": "Put buy", "index": "NIFTY"}}}
    t = _d(2026, 11, 17)
    ok("first: passed and suited goes first", (first_choice(b, {"NIFTY": "expiry_day"}, 0.1, t, set())[0] or {}).get("id") == "p_a")
    ok("first: else the evening pick", (first_choice(b, {"NIFTY": "range"}, 0.1, t, set())[0] or {}).get("id") == "m_m")
    ok("first: evening pick still sits out a big gap", first_choice(b, {"NIFTY": "range"}, -1.1, t, set())[0] is None)
    ok("first: passed one done for the day -> evening pick", (first_choice(b, {"NIFTY": "expiry_day"}, 0.1, t, {"p_a"})[0] or {}).get("id") == "m_m")
    ok("first: both done -> watch", first_choice(b, {"NIFTY": "expiry_day"}, 0.1, t, {"p_a", "m_m"})[0] is None)
    u = us_close({"2026-11-14": {"sp500_chg": 0.4}, "2026-11-16": {"sp500_chg": -1.92, "nasdaq_chg": -2.1}, "2026-11-17": {"sp500_chg": 9}}, t)
    ok("first: US close is two days back at least (1 Dec 2026 rule)", u == {"session": "2026-11-14", "sp500": 0.4, "nasdaq": None}, u)


def test_autopilot_off_clears():
    """16 Nov 2026: after autopilot is turned off the summary no longer shows its last market reading."""
    from trader import summary
    rows = [{"t": "2026-11-16T09:30:27", "kind": "switch", "strategy": "autopilot"},
            {"t": "2026-11-16T09:30:27", "kind": "autopilot", "regime": "range", "strategy": "X"},
            {"t": "2026-11-16T10:44:00", "kind": "switch", "strategy": "watch only"}]
    st = summary.build(rows)["status"]
    ok("autopilot off: no old reading", st["autopilot"] is None and st["strategy"] == "watch only", st)


def test_match_choice():
    """16 Nov 2026: autopilot by market match runs the evening's pick; nothing when it is missing or stale."""
    from datetime import date as _d
    from trader.autopilot import match_choice
    pick = {"asof": "2026-11-16", "key": "abc", "name": "Put buy", "total": 25204, "won": 4,
            "strategy": {"name": "Put buy", "index": "NIFTY", "side": "BUY", "right": "P"}}
    item, why = match_choice({"match_pick": pick}, _d(2026, 11, 17))
    ok("match: runs the pick", item and item["id"] == "m_abc" and item["name"] == "Put buy", (item, why))
    ok("match: stale pick watches", match_choice({"match_pick": pick}, _d(2026, 11, 25))[0] is None)
    ok("match: no pick watches", match_choice({}, _d(2026, 11, 17))[0] is None)
    ok("match: big opening gap sits out", match_choice({"match_pick": pick}, _d(2026, 11, 17), -0.85)[0] is None
       and match_choice({"match_pick": pick}, _d(2026, 11, 17), 1.2)[0] is None)
    ok("match: normal open runs", match_choice({"match_pick": pick}, _d(2026, 11, 17), 0.4)[0] is not None)
    # 28 Dec 2026 (owner: "yes add the trailing stop loss"): every evening pick trails; one with its own keeps it
    from trader.autopilot import first_choice
    off = {"sl_type": "pct", "sl": 60.0, "target_type": "pct", "target": 35.0, "trail_after": 20, "trail": 0.0, "exit_by": "15:15"}
    ex = lambda e: match_choice({"match_pick": dict(pick, strategy=dict(pick["strategy"], exits=e))}, _d(2026, 11, 17))[0]["exits"]
    got = ex(off)
    ok("match: trailing stop added", (got["trail_after"], got["trail"], got["trail_type"]) == (20, 10, "pct"), got)
    ok("match: stop-loss and exit time unchanged", (got["sl"], got["exit_by"]) == (60.0, "15:15") and off["trail"] == 0.0, got)
    ok("match: a trailing stop of its own is kept", ex(dict(off, trail_after=30, trail=15.0)) == dict(off, trail_after=30, trail=15.0))
    ok("match: the reason names it", "trailing stop 10% behind once 20% in profit" in why, why)
    p = {"key": "a", "name": "S", "by_regime": {"expiry_day": {"trades": 62, "profit": 11172, "won": 49}},
         "strategy": {"id": "p_a", "name": "S", "index": "NIFTY", "exits": dict(off)}}
    ok("match: a strategy that passed testing is left as tested",
       first_choice({"passed": [p], "match_pick": pick}, {"NIFTY": "expiry_day"}, 0.1, _d(2026, 11, 17), set())[0]["exits"] == off)


def test_live_push():
    """Live profit (16 Nov 2026): the per-minute helper sends a slim summary in market hours only, built by the same code
    as site/algo.json, with nothing but the screens' fields (no day-by-day lists) and no account number."""
    import json as _json
    import tempfile
    from datetime import datetime as _dt
    from trader import kicker
    ok("live: sent in market hours", kicker.live_due(_dt(2026, 11, 16, 9, 30, tzinfo=kicker.IST)))
    ok("live: quiet after 15:50 and at weekends", not kicker.live_due(_dt(2026, 11, 16, 15, 51, tzinfo=kicker.IST))
       and not kicker.live_due(_dt(2026, 11, 15, 10, 0, tzinfo=kicker.IST)))
    with tempfile.TemporaryDirectory() as d:
        rows = [{"t": "2026-11-16T09:15:00", "kind": "start", "strategy": "watch only"},
                {"t": "2026-11-16T09:16:00", "kind": "mark", "pnl": 0.0, "open_legs": 0, "positions": {}, "orders": []}]
        with open(d + "/2026-11-16.jsonl", "w", encoding="utf-8") as f:
            f.write(chr(10).join(_json.dumps(r) for r in rows))
        live = kicker.live_summary(d)
    ok("live: the screens' fields only", set(live) == set(kicker.LIVE_KEYS) and live["status"]["last"] == "2026-11-16T09:16:00", live)
    ok("live: small enough for the relay's cache", len(_json.dumps(live)) < 90000)


def main() -> int:
    for t in [test_holidays_reload, test_suggest, test_morning_inputs, test_us_close_lag, test_research_us_retest, test_official_prev_close, test_sim_broker, test_refused, test_feed_watch, test_feed_frozen, test_first_choice, test_fill_idle, test_emergency_stop, test_indicators, test_rules, test_compare_and_groups, test_regime_autopilot_by_strategy, test_summary, test_stop_hit, test_trail, test_no_trail_without_gain, test_hedge_has_no_stop,
              test_kill_switch_no_double_sell, test_refusals, test_stale_price, test_settlement, test_condor, test_week, test_range_filter, test_both_directions,
              test_kicker_matches_crons, test_fast_signals, test_recorder_merge, test_market_signals, test_packages, test_session_rules, test_live_push, test_no_ceiling_when_trailing, test_autopilot_off_clears, test_match_choice]:
        t()
    bad = [n for n, good in R if not good]
    print(f"{len(R) - len(bad)} of {len(R)} passed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
