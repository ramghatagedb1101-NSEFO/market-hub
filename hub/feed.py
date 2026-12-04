"""Builds docs/data/feed.json: everything the phone app shows, computed from state.json."""
import json
from datetime import date, datetime

from . import close_estimate, config, engine, holidays, horizons, market_events, news_score
from .store import Store


def _rnd(x, n=2):
    return None if x is None else round(float(x), n)


def _latest(store: Store, idx: str, h: str):
    rows = [p for p in store.data["predictions"] if p["index"] == idx and p["horizon"] == h]
    return max(rows, key=lambda p: (p["asof"], p["id"])) if rows else None


def _stats(settled: list) -> dict:
    if not settled:
        return {"n": 0}
    n = len(settled)
    return {
        "n": n,
        "direction_hit_pct": _rnd(100 * sum(p["direction_hit"] for p in settled) / n, 1),
        "coverage_pct": _rnd(100 * sum(p["in_band"] for p in settled) / n, 1),
        "mae_model_pct": _rnd(sum(abs(p["err_pct"]) for p in settled) / n, 3),
        "mae_naive_pct": _rnd(sum(abs(p["naive_err_pct"]) for p in settled) / n, 3),
    }


def _today_estimate(store: Store, idx: str, nxt: bool = False):
    """
    Estimate of today's close, made from the close before today. Not a stored pre-open record:
    the page labels it as an estimate. Once today's close exists, the actual is shown beside it.
    nxt: the next session's estimate from today's close (block "next", for the card after the close).
    """
    dates, closes = store.prices[idx]
    today = datetime.now(config.IST).date()
    if nxt:
        asof_i, actual = len(dates) - 1, None
    elif dates[-1] == today and len(dates) > 1:
        asof_i, actual = len(dates) - 2, float(closes[-1])
    else:
        asof_i, actual = len(dates) - 1, None
    asof = dates[asof_i]
    # the target is a NIFTY weekly expiry: GIFT's move carries less to the close (config.GIFT_BETA_EXPIRY)
    nifty_expiry = horizons.target_for("expiry", "NIFTY", asof) == horizons.target_for("day", "NIFTY", asof)
    own_expiry = horizons.target_for("expiry", idx, asof) == horizons.target_for("day", idx, asof)
    st = (store.data.get("meta", {}).get("expiry_straddle") or {}).get(idx) or {}
    fc = engine.forecast(idx, "day", asof, dates[:asof_i + 1], closes[:asof_i + 1],
                         store.get_weights(idx, "day"), store.get_band(idx, "day"))
    return {
        "target": fc["target"], "asof": fc["asof"], "base": _rnd(fc["base"]),
        "pred": _rnd(fc["pred"]), "lo": _rnd(fc["lo"]), "hi": _rnd(fc["hi"]),
        "expected_move_pct": _rnd((fc["pred"] / fc["base"] - 1) * 100),
        "actual": _rnd(actual),
        # For the phone's close estimate (26 Oct 2026): daily volatility and the overnight-US factor
        # (config.US_BETA). The phone moves the centre by last night's S&P 500 before 09:15 and works
        # from the live level after it.
        "sig_d": _rnd(fc["sig_h"] / fc["h"] ** 0.5, 6),
        "us_beta": config.US_BETA.get(idx),
        "gift": {"beta": config.GIFT_BETA_EXPIRY.get(idx) if nifty_expiry else config.GIFT_BETA.get(idx),
                 "hit": config.GIFT_HIT.get(idx), "range": config.GIFT_RANGE.get(idx), "nifty_expiry": nifty_expiry},
        # the index's own expiry day: straddle-sized pre-open range and the calmer expiry-afternoon curve (config)
        "own_expiry": own_expiry,
        "straddle_pct": st.get("pct") if own_expiry and st.get("date") == fc["target"] else None,
        "expiry_q80": config.EXPIRY_Q80_STRADDLE.get(idx),
    }


def build(store: Store) -> dict:
    out = {"generated_at": datetime.now(config.IST).isoformat(timespec="minutes"),
           "indices": {}, "trades": [], "notes": []}
    for idx in config.INDICES:
        dates, closes = store.prices[idx]
        block = {
            "last_close": _rnd(closes[-1]),
            "last_date": dates[-1].isoformat(),
            "history": [{"d": d.isoformat(), "c": _rnd(c)}
                        for d, c in zip(dates[-250:], closes[-250:])],
            "horizons": {},
        }
        for h in config.HORIZONS:
            latest = _latest(store, idx, h)
            settled = [p for p in store.data["predictions"]
                       if p["index"] == idx and p["horizon"] == h and p["settled_on"]]
            settled.sort(key=lambda p: p["target"])
            weights = store.get_weights(idx, h)
            block["horizons"][h] = {
                "forecast": None if latest is None else {
                    "made_on": latest["asof"], "target": latest["target"],
                    "base": _rnd(latest["base"]), "pred": _rnd(latest["pred"]),
                    "lo": _rnd(latest["lo"]), "hi": _rnd(latest["hi"]),
                    "expected_move_pct": _rnd((latest["pred"] / latest["base"] - 1) * 100),
                },
                "stats": _stats(settled),
                "history": [{"target": p["target"], "pred": _rnd(p["pred"]),
                             "lo": _rnd(p["lo"]), "hi": _rnd(p["hi"]),
                             "actual": _rnd(p["actual"]), "err_pct": _rnd(p["err_pct"], 3),
                             "in_band": p["in_band"], "direction_hit": p["direction_hit"]}
                            for p in settled[-200:]],
                "tools": sorted(
                    [{"tool": t, "weight": _rnd(w, 4)} for t, w in weights.items()],
                    key=lambda r: -r["weight"]),
                "band_k": _rnd(store.get_band(idx, h), 3),
            }
        block["today"] = _today_estimate(store, idx)
        # 26 Oct 2026: after the close "today" keeps the day's result until midnight, so the card had no estimate for
        # the next session until the morning run; "next" lets it move on in the evening
        if block["today"]["actual"] is not None:
            block["next"] = _today_estimate(store, idx, nxt=True)
        out["indices"][idx] = block
    # upcoming NSE trading holidays: the recorders stay quiet on them instead of failing for "nothing to record"
    today = datetime.now(config.IST).date().isoformat()
    out["holidays"] = sorted(d for d in holidays.load() if d >= today)[:10]
    # 4 Dec 2026 (owner): scheduled market-moving days (RBI policy, Budget, election results): the phone shows a
    # full-screen alert on the day and a line on the home screen the day before
    out["events"] = market_events.upcoming(date.fromisoformat(today))
    market_events.warn(date.fromisoformat(today))
    out["close_estimate_record"] = close_estimate.summary(store.prices)   # the phone card's own record
    out["news_score_record"] = news_score.summary(store.prices)          # recorded to be tested; not used in estimates

    if config.TRADES_FILE.exists():
        out["trades"] = json.loads(config.TRADES_FILE.read_text(encoding="utf-8"))
    else:
        out["notes"].append("F&O trade picks are not connected yet (see README).")
    return out


def write(store: Store) -> None:
    config.FEED_FILE.parent.mkdir(parents=True, exist_ok=True)
    config.FEED_FILE.write_text(json.dumps(build(store), separators=(",", ":")), encoding="utf-8")
