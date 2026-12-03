"""
Shortlist (11 Oct 2026): the strongest companies of the two screens, as two lists by style, recorded
weekly so the engine's own track record can be measured. Computed in the daily library run and
published as site/shortlist.json (the dashboard only displays it); weekly records and every stint on a
list are kept in state/shortlist_history.json.

  Compounders  passes all six Proven-compounder rules. Ranked for quality at a sensible price.
  Emerging     REMOVED 16 Nov 2026 (owner: "remove the growth screen from the shortlist"). It took companies passing
               all four Early-multibagger gates; the back-test of 16 Nov (2,246 companies, 2016-2026) found the gates
               pick winners no better than a coin toss at any company size (hub/backtest_multibagger.py). Its open
               stints are closed in the track record; the screen itself stays on the Screens page.

Why two lists: the screens answer different questions (steady, widely held vs early, under-owned); one
league table with a bonus for being in both tilted the list to the large and steady.

Common filters: enough data (35+ testable measures), tradable (Rs 2 cr+ average daily turnover, or Rs
1,000 cr+ market value when turnover is missing), operating cash at least 0.6x profit, promoter pledge at most 10% (5% until 3 Dec 2026).
At most 2 companies per industry in each list, so one sector's good quarter cannot fill it. Industry is
BSE's finer classification (level 2: Banks, Capital Markets, ...) since 3 Dec 2026, else NSE's (NIFTY Total Market list) or the sector map; smaller companies often have neither, and the cap
cannot apply to them.

Momentum, in the spirit of NSE's Nifty200 Momentum 30 (6- and 12-month price returns relative to
volatility), with the latest month skipped as in the academic literature -- the last month tends to
reverse, so it is shown only as a "stretched" warning, never as a reason to rank higher:
    mom = average of (6-month return to a month ago, 12-month return to a month ago) / 1-year volatility
then expressed as a percentile across the library.

Steadiness (3 Dec 2026, owner: "same 5-10 stocks, no logic why these names"): the list was led by shipping, oil refining
and aluminium -- cyclicals that pass "profit grew 12% a year over 5 years" from a bad starting year and look cheap at
the top of their cycle, while 25% of the score rewarded a low P/E. The score now leans on steadiness (years of profit
growth out of 10, the worst one-year fall, profitable years, the worst ROE year, recent quarters) and cheapness weighs
10%; a company whose profit fell by more than half in a single year within ten is marked as cyclical and marked down.
Banks are judged on bad loans (gross under 3%, net under 1% of loans, from the bank's own NSE filing) and return on
assets (1%+) instead of operating cash, which means nothing for a lender; other lenders skip the cash rules.

Track record: one record a week (the first run of each ISO week). A stint starts when a company enters a
list's top N and ends when it leaves; its return from the entry close is compared with NIFTY 50 over the
same dates. "Core" means on the list in 3+ consecutive weekly records.

A ranked screen of the owner's own rules, not a recommendation.
"""
import json
import math
from datetime import date

from . import config

LIST_SIZE = 8
PER_INDUSTRY = 2
CORE_WEEKS = 3
HISTORY_FILE = config.REPO / "state" / "shortlist_history.json"
OUT_FILE = config.SITE_DIR / "data" / "shortlist.json"

_ge = lambda v, k, x: v(k) is not None and v(k) >= x
# Proven compounders (11 Oct 2026): judged on years of annual results, plus "still delivering" and the
# ownership / size gates. A company qualifies only once its 10-year record is loaded: the first catch-up
# run let companies without it through on the easier 8-quarter rules, which put PNB, YES Bank and Vedanta
# on the list while companies with a real record were judged harder. BharatStock reports equity for very
# few companies (5-year ROE for 30 of 2,573), so the ROE rule counts only where ROE is reported.
COMPOUNDER_RULES = (
    ("Profitable in 90%+ of the last 10 years", lambda v: _ge(v, "profitable_share_10y", 90)),
    ("Profit grew 12%+ a year over 5 years", lambda v: _ge(v, "profit_cagr_5y", 12)),
    ("Average ROE 15%+ over 5 years (where reported)", lambda v: v("roe_avg_5y") is None or v("roe_avg_5y") >= 15),
    ("Operating cash 0.8x+ profit over 5 years", lambda v: _ge(v, "cfo_to_pat_5y", 0.8)),
    ("Still delivering: profit grew in 5+ of the last 8 quarters", lambda v: _ge(v, "profit_consistency_8q", 5)),
    ("Held by 30+ fund schemes", lambda v: _ge(v, "mf_schemes_holding", 30)),
    # 3 Dec 2026 (owner): was "<= 5%". A small pledge is not alarming, a rising one is: up to 10% of the promoters'
    # shares (the library's own pledge measure) as long as it is not higher than a year ago
    ("Promoter pledge under 10% of their shares, not rising over the year",
     lambda v: v("pledge_pct") is None or (v("pledge_pct") <= 10 and (v("pledge_change") is None or v("pledge_change") <= 0))),
    ("Market cap >= Rs 5,000 cr", lambda v: _ge(v, "market_value_bucket", 5000)),
)
LEGACY_COMPOUNDER_RULES = (
    ("Profit grew in 6+ of last 8 quarters", lambda v: _ge(v, "profit_consistency_8q", 6)),
    ("Net margin >= 8%", lambda v: _ge(v, "net_margin", 8)),
    ("Operating cash >= 0.8x profit", lambda v: _ge(v, "cfo_to_pat", 0.8)),
    ("Held by 30+ fund schemes", lambda v: _ge(v, "mf_schemes_holding", 30)),
    ("Promoter pledge <= 5%", lambda v: v("pledge_pct") is None or v("pledge_pct") <= 5),
    ("Market cap >= Rs 5,000 cr", lambda v: _ge(v, "market_value_bucket", 5000)),
)
LONGTERM_KEYS = ("profitable_share_10y", "profit_cagr_5y", "roe_avg_5y", "cfo_to_pat_5y")
WAITING_RULES = (("Waiting for its 10-year record to load", lambda v: False),)


CASH_RULE = "Operating cash 0.8x+ profit over 5 years"


def bank_rules(bank: dict) -> tuple:
    """3 Dec 2026: a bank's two rules in place of the operating-cash one. bank: its latest filing's bad loans
    ({"gnpa", "nnpa"}, % of loans), empty until that filing has been read (then the rule is not met)."""
    g, n = (bank or {}).get("gnpa"), (bank or {}).get("nnpa")
    return (("Bad loans low: gross under 3%, net under 1% of loans (latest filing)",
             lambda v: g is not None and n is not None and g <= 3 and n <= 1),
            ("Return on assets 1%+ (latest year)", lambda v: _ge(v, "roa", 1)))


def compounder_rules(v, bank: dict | None = None, financial: bool = False):
    """The long-term rules once the company's 10-year record is loaded; until then it cannot qualify.
    bank: a bank's bad-loan figures ({} when not read yet), None for any other company. financial: a lender or other
    financial company that is not a bank -- the cash rule does not apply (lending is cash going out)."""
    if v("profitable_share_10y") is None:
        return WAITING_RULES
    if bank is not None:
        return tuple(r for r in COMPOUNDER_RULES if r[0] != CASH_RULE) + bank_rules(bank)
    if financial:
        return tuple(r for r in COMPOUNDER_RULES if r[0] != CASH_RULE)
    return COMPOUNDER_RULES
# Same factor definitions as the dashboard's factor rankings, except momentum (see the module note).
FACTORS = {
    "quality": [("roe", 1), ("roce", 1), ("net_margin", 1), ("operating_margin", 1), ("cfo_to_pat", 1),
                ("interest_cover", 1), ("debt_to_equity", -1), ("profit_consistency_8q", 1),
                ("roe_avg_5y", 1), ("roe_min_5y", 1), ("profitable_share_10y", 1), ("cfo_to_pat_5y", 1)],
    "growth": [("rev_yoy", 1), ("profit_yoy", 1), ("eps_yoy", 1), ("profit_run", 1), ("cfo_growth", 1),
               ("rev_cagr_5y", 1), ("profit_cagr_5y", 1), ("eps_cagr_5y", 1)],
    "value": [("pe", -1), ("pb", -1), ("ps", -1), ("dividend_yield", 1)],
    "steadiness": [("profit_up_share_10y", 1), ("profit_worst_fall_10y", 1), ("profitable_share_10y", 1),
                   ("roe_min_5y", 1), ("profit_consistency_8q", 1)],
    "ownership": [("promoter_change_yoy", 1), ("fii_change_qoq", 1), ("dii_change_qoq", 1),
                  ("mf_schemes_added", 1), ("pledge_pct", -1)],
}
POSITIVE_ONLY = {"pe", "pb", "ps"}
FIN_SKIP = {"roce", "net_margin", "operating_margin", "interest_cover", "debt_to_equity", "cfo_to_pat", "cfo_to_pat_5y"}
BASE_INPUTS = {"quality": 8, "growth": 5, "value": 4, "ownership": 5, "steadiness": 4}   # inputs before the long-term ones
BASE_INPUTS = {k: [None] * n for k, n in BASE_INPUTS.items()}
WEIGHTS = {
    "compounders": {"quality": .30, "steadiness": .25, "growth": .15, "value": .10, "momentum": .10, "ownership": .10},
    "emerging": {"growth": .35, "momentum": .25, "quality": .20, "value": .10, "ownership": .10},
}
WHY = (
    ("profit_cagr_5y", "Profit grew", lambda v: f"{v:.1f}% a year over 5 years", 1),
    ("roe_avg_5y", "Average ROE", lambda v: f"{v:.1f}% over 5 years", 1),
    ("profitable_share_10y", "Profitable in", lambda v: f"{v:.0f}% of the last 10 years", 1),
    ("profit_up_share_10y", "Profit grew in", lambda v: f"{v:.0f}% of the last 10 years", 1),
    # 3 Dec 2026: "-0%" / "+17%" read as nonsense on the phone; said in words instead
    ("profit_worst_fall_10y", "Profit", lambda v: "rose every year for the last 10 years" if v >= 0
        else f"never fell more than {max(1, _rnd(-v))}% in a year over the last 10 years", 1),
    ("roe", "ROE", lambda v: f"{v:.1f}%", 1), ("roce", "ROCE", lambda v: f"{v:.1f}%", 1),
    ("net_margin", "Net margin", lambda v: f"{v:.1f}%", 1),
    ("profit_consistency_8q", "Profit up in", lambda v: f"{v:.0f} of the last 8 quarters", 1),
    ("profit_yoy", "Profit growth", lambda v: f"{v:+.1f}%", 1), ("rev_yoy", "Revenue growth", lambda v: f"{v:+.1f}%", 1),
    ("cfo_to_pat", "Operating cash", lambda v: f"{v:.2f}x profit", 1), ("debt_to_equity", "Debt/equity", lambda v: f"{v:.2f}", -1),
    ("interest_cover", "Interest cover", lambda v: "over 50x (practically debt-free)" if v > 50 else f"{v:.1f}x", 1),
    ("mf_schemes_added", "Fund schemes added", lambda v: f"+{v:.0f}", 1),
    ("dii_change_qoq", "Domestic institutions", lambda v: f"+{v:.2f} pts", 1),
)


def _rnd(x):
    return int(math.floor(x + 0.5))


class Dist:
    """Percentile (mid-rank for ties) of a measure across the library, as the dashboard computes it."""
    def __init__(self, stocks, value):
        self.value, self.stocks, self.cache = value, stocks, {}

    def _arr(self, k):
        if k not in self.cache:
            vals = [self.value(s, k) for s in self.stocks]
            arr = sorted(x for x in vals if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)
                         and (k not in POSITIVE_ONLY or x > 0))
            self.cache[k] = arr
        return self.cache[k]

    def pct(self, k, v):
        import bisect
        a = self._arr(k)
        if not a or not isinstance(v, (int, float)) or isinstance(v, bool):
            return None
        below, upto = bisect.bisect_left(a, v), bisect.bisect_right(a, v)
        return _rnd((below + (upto - below) / 2) / len(a) * 100)


def momentum_measures(series) -> dict:
    """mom raw score, 1-month return, distance from 52-week high, and DMA trend, from adjusted closes."""
    closes = [c for _, c in series]
    out = {}
    if len(closes) < 130:
        return out
    rets = [math.log(closes[i] / closes[i - 1]) for i in range(max(1, len(closes) - 252), len(closes))
            if closes[i] and closes[i - 1]]
    vol = (sum((r - sum(rets) / len(rets)) ** 2 for r in rets) / (len(rets) - 1)) ** 0.5 * math.sqrt(252) if len(rets) > 30 else None
    skip = closes[-22]
    parts = []
    if len(closes) > 147 and closes[-148]:
        parts.append(skip / closes[-148] - 1)          # 6 months to a month ago
    if len(closes) > 273 and closes[-274]:
        parts.append(skip / closes[-274] - 1)          # 12 months to a month ago
    if parts and vol:
        out["mom"] = sum(parts) / len(parts) / vol
    out["ret_1m"] = (closes[-1] / closes[-22] - 1) * 100 if closes[-22] else None
    if len(closes) >= 200:
        out["above_50"] = closes[-1] > sum(closes[-50:]) / 50
        out["above_200"] = closes[-1] > sum(closes[-200:]) / 200
    hi = max(closes[-252:])
    out["off_high"] = (closes[-1] / hi - 1) * 100 if hi else None
    out["last"] = closes[-1]
    return out


FIGURES = ("roe", "net_margin", "rev_yoy", "profit_yoy", "profit_consistency_8q", "promoter_holding",
           "fii_holding", "dii_holding", "pledge_pct", "mf_schemes_holding", "debt_to_equity",
           "profit_cagr_5y", "rev_cagr_5y", "roe_avg_5y", "profitable_share_10y", "profit_up_share_10y",
           "profit_worst_fall_10y", "roa")


def build(stocks: list[dict], mb_by_sym: dict, industries: dict, prices: dict, nifty: dict,
          today: date, names: dict | None = None, cls: dict | None = None) -> dict:
    banks = {s_ for s_, v_ in (cls or {}).items() if len(v_) > 1 and v_[1] == "Banks"}
    by_sym = {s["symbol"]: s for s in stocks if s.get("cells")}

    def value(s, k):
        c = (s.get("cells") or {}).get(k)
        return c.get("value") if c else None

    def fii_ok(s):
        return (s.get("shp_v") or 0) >= 2

    dist = Dist(list(by_sym.values()), value)
    moms = {sym: momentum_measures(prices[sym][0]) for sym in by_sym if sym in prices and prices[sym][0]}
    mom_sorted = sorted(m["mom"] for m in moms.values() if m.get("mom") is not None)

    def mom_pct(x):
        import bisect
        if x is None or not mom_sorted:
            return None
        lo, hi = bisect.bisect_left(mom_sorted, x), bisect.bisect_right(mom_sorted, x)
        return _rnd((lo + (hi - lo) / 2) / len(mom_sorted) * 100)

    # 3 Dec 2026: banks and other lenders are scored on what means something for a lender. Return on capital, margins,
    # interest cover, debt/equity and operating cash are left out of their quality score (a bank's "ROCE" read 36-39% for
    # two state banks and put them above HDFC Bank and SBI); banks are compared with banks on return on assets and net
    # bad loans instead.
    def _bank_of(s):
        return ((s.get("check") or {}).get("bank") or {}) if s["symbol"] in banks else None

    def _fin(s):
        t = (industries.get(s["symbol"]) or s.get("sector") or "").lower()
        return "financial" in t or "bank" in t

    bank_roa = sorted(x for x in (value(by_sym[b], "roa") for b in banks if b in by_sym) if isinstance(x, (int, float)))
    bank_nnpa = sorted(x for x in ((_bank_of(by_sym[b]) or {}).get("nnpa") for b in banks if b in by_sym) if isinstance(x, (int, float)))

    def _in(arr, x):
        import bisect
        if not arr or not isinstance(x, (int, float)):
            return None
        lo, hi = bisect.bisect_left(arr, x), bisect.bisect_right(arr, x)
        return _rnd((lo + (hi - lo) / 2) / len(arr) * 100)

    def factor(s, key):
        if key == "momentum":
            return mom_pct(moms.get(s["symbol"], {}).get("mom"))
        fin = key == "quality" and _fin(s)
        xs = []
        for k, d in FACTORS[key]:
            v = value(s, k)
            if v is None or (k == "fii_change_qoq" and not fii_ok(s)) or (k in POSITIVE_ONLY and v <= 0) or (fin and k in FIN_SKIP):
                continue
            p = dist.pct(k, v)
            if p is not None:
                xs.append(p if d > 0 else 100 - p)
        bank = _bank_of(s) if key == "quality" else None
        if bank is not None:
            for p in (_in(bank_roa, value(s, "roa")), None if _in(bank_nnpa, bank.get("nnpa")) is None else 100 - _in(bank_nnpa, bank.get("nnpa"))):
                if p is not None:
                    xs.append(p)
        need = 3 if fin else max(2, math.ceil(len(BASE_INPUTS[key]) / 2))   # long-term inputs add to, never raise, the bar
        return _rnd(sum(xs) / len(xs)) if len(xs) >= need else None

    # industry P/E medians
    groups = {}
    for sym, s in by_sym.items():
        pe, ind = value(s, "pe"), industries.get(sym) or s.get("sector")
        if ind and isinstance(pe, (int, float)) and pe > 0:
            groups.setdefault(ind, []).append(pe)
    ind_pe = {k: sorted(v)[len(v) // 2] for k, v in groups.items() if len(v) >= 5}
    vol_pct = lambda s: dist.pct("volatility_60d", value(s, "volatility_60d"))

    pools = {"compounders": []}
    left_out = {"compounders": []}
    for sym, s in by_sym.items():
        v = lambda k, s=s: value(s, k)
        # Banks and financials: operating cash flow is not comparable, so that rule does not apply to them; banks
        # are judged on bad loans and return on assets instead (3 Dec 2026).
        fin_ind = (industries.get(sym) or s.get("sector") or "").lower()
        is_fin = "financial" in fin_ind or "bank" in fin_ind
        bank = ((s.get("check") or {}).get("bank") or {}) if sym in banks else None
        rules = compounder_rules(v, bank, is_fin)
        comp = all(rule(v) for name, rule in rules)
        mb = mb_by_sym.get(sym) or {}
        style = "compounders" if comp else None          # Emerging removed 16 Nov 2026 (see the top of this file)
        if not style:
            continue
        turnover, mcap = v("avg_turnover_20d"), v("market_value_bucket")
        drop = ("too little data" if (s.get("testable") or 0) < 35 else
                "hard to trade (under Rs 2 cr a day)" if (turnover < 2 if turnover is not None else not (mcap or 0) >= 1000) else
                "promoter pledge over 10%" if (v("pledge_pct") or 0) > 10 else
                "operating cash under 0.6x profit" if not is_fin and v("cfo_to_pat") is not None and v("cfo_to_pat") < 0.6 else None)
        if drop:
            left_out[style].append({"symbol": sym, "reason": drop})
            continue
        f = {k: factor(s, k) for k in ("quality", "steadiness", "growth", "value", "momentum", "ownership")}
        # 3 Dec 2026: steadiness needs a real record. The source holds banks' profits only from about 2020, after the
        # state banks' loss years, so six clean years read as "perfectly steady"; under 8 years it counts as average
        short = v("profit_years_10y") is not None and v("profit_years_10y") < 8
        if short and f["steadiness"] is not None:
            f["steadiness"] = min(f["steadiness"], 50)
        m = moms.get(sym, {})
        ind = industries.get(sym) or s.get("sector") or ""
        pe, ipe = v("pe"), ind_pe.get(ind)
        why, watch = [], []
        # Sanity: growth far beyond what a company of this size normally reports is usually a one-off or a
        # data problem (OFSS +68.7% revenue, 10 Oct); a profit jump over 200% is usually a low base. Such
        # growth is not rewarded: the growth score is held at neutral and the company flagged.
        rg, pg = v("rev_yoy"), v("profit_yoy")
        suspect = False
        chk = s.get("check") or {}
        if chk.get("status") == "mismatch":
            suspect = True
            watch.append("BharatStock disagreed with the company's NSE filing (" + "; ".join(chk.get("diffs") or []) + "); the NSE figures are used")
        elif chk.get("status") != "ok" and mcap and mcap >= 20000 and ((rg or 0) > 40 or (pg or 0) > 80):
            # Not yet confirmed against the filing: unusually fast growth for the size is held at neutral.
            suspect = True
            watch.append("Growth this fast is unusual for a company this size and not yet confirmed against its NSE filing")
        if pg is not None and pg > 200:
            suspect = True
            watch.append(f"Profit up {pg:.0f}% on a year ago: likely a low base or one-off")
        severe = [f["text"] for f in s.get("flags") or [] if f.get("level") == "severe"]
        if severe:
            suspect = True
            score_penalty = 4
            watch.extend(severe)
        else:
            score_penalty = 0
        if suspect and f["growth"] is not None:
            f["growth"] = min(f["growth"], 50)
        financial = is_fin
        w = WEIGHTS[style]
        score = sum(w[k] * (f[k] if f[k] is not None else 50) for k in w) - score_penalty
        if short:
            watch.append(f"Short record: profit figures for only {v('profit_years_10y'):.0f} of the last 10 years")
        if (v("pledge_pct") or 0) > 0:
            p = v("pledge_pct")
            watch.append("Promoters have pledged " + ("under 0.1%" if p < 0.1 else f"{p:.1f}%") + " of their shares")
        worst = v("profit_worst_fall_10y")
        if worst is not None and worst < -50:
            score -= 6
            watch.append(f"Cyclical: profit fell {-worst:.0f}% in one year within the last 10")
        if pe and pe > 0 and ipe and pe > 1.5 * ipe:
            score -= 6
            watch.append(f"P/E {pe:.1f}x against an industry median of {ipe:.1f}x")
        if (vol_pct(s) or 0) >= 90:
            score -= 4
            watch.append(f"Volatile: 60-day volatility {v('volatility_60d'):.0f}%")
        if m.get("off_high") is not None and m["off_high"] < -35:
            score -= 4
            watch.append(f"{-m['off_high']:.0f}% below its 52-week high")
        if (v("promoter_change_yoy") or 0) < -2:
            score -= 4
            watch.append(f"Promoters sold {-v('promoter_change_yoy'):.2f} pts in a year")
        if fii_ok(s) and (v("fii_change_qoq") or 0) <= -1:
            watch.append(f"Foreign investors cut {-v('fii_change_qoq'):.2f} pts last quarter")
        if m.get("ret_1m") is not None and m["ret_1m"] > 20:
            watch.append(f"Up {m['ret_1m']:.0f}% in a month: stretched. Recent spikes tend to cool; momentum here is measured over 6-12 months")
        if m.get("above_200") is False:
            watch.append("Below its 200-day average")
        cands = []
        for k, label, fmt, b in WHY:
            x = v(k)
            if x is None or (k in ("dii_change_qoq", "mf_schemes_added") and x <= 0) or (k == "profit_yoy" and x > 200) \
                    or (k == "profit_worst_fall_10y" and x < -10):
                continue
            if k == "profit_up_share_10y" and (v("profit_worst_fall_10y") or -1) >= 0:
                continue   # "rose every year" already says it
            if (suspect and k in ("rev_yoy", "profit_yoy")) or (financial and k in FIN_SKIP):
                continue
            p = dist.pct(k, x)
            if p is None:
                continue
            r = p if b > 0 else 100 - p
            if r >= 80:
                cands.append((r, f"{label} {fmt(x)} - better than {r}% of the library"))
        why = [t for _, t in sorted(cands, reverse=True)[:4]]
        if bank and bank.get("gnpa") is not None:
            q = date.fromisoformat(bank["quarter"])
            net = f" (net {bank['nnpa']:.2f}%)" if bank.get("nnpa") is not None else ""
            why.insert(0, f"Bad loans {bank['gnpa']:.2f}% of loans{net}, {q.strftime('%b')} {q.year} quarter")
        if f["momentum"] is not None and f["momentum"] >= 80:
            why.append(f"Sustained momentum: 6-12 month trend, adjusted for volatility, better than {f['momentum']}% of the library")
        if m.get("above_50") and m.get("above_200") and m.get("off_high") is not None and m["off_high"] > -10:
            off = _rnd(-m['off_high'])
            why.append("Trend intact: above its 50- and 200-day averages, " + ("at its 52-week high" if off <= 0 else f"within {off}% of its 52-week high"))
        if pe and pe > 0 and ipe and pe < 0.8 * ipe:
            why.append(f"Valued below its industry: P/E {pe:.1f}x against a median of {ipe:.1f}x")
        if chk.get("status") == "ok":
            try:
                pq = date.fromisoformat(str(chk.get("period")))
                pq = f"{pq.strftime('%b')} {pq.year} quarter"
            except ValueError:
                pq = "latest quarter"
            why.append(f"Results confirmed against the company's NSE filing ({pq})")
        figs = {k: v(k) for k in FIGURES if v(k) is not None and (k != "fii_holding" or fii_ok(s))}
        check_note = ("Results match the company's NSE filing." if chk.get("status") == "ok" else
                      "BharatStock disagreed with the NSE filing; NSE figures used." if chk.get("status") == "mismatch" else
                      "BharatStock is behind; growth and margin from the latest NSE filing." if chk.get("status") == "period_differs" else
                      "No BharatStock results; figures from the company's NSE filing." if chk.get("status") == "nse_only" else
                      "No BharatStock results; figures from the company's BSE results." if chk.get("status") == "bse_only" else "")
        pools[style].append({"symbol": sym, "name": (names or {}).get(sym, ""), "figures": figs, "check_note": check_note,
                             "industry": ind, "group": ((cls or {}).get(sym) or [None, None])[1] or ind,
                             "score": _rnd(score), "factors": f, "why": why,
                             "watch": watch, "ret_1m": m.get("ret_1m"), "last": m.get("last"),
                             "mcap": mcap, "pe": pe, "ret_12m": v("ret_12m"), "bank": bank or None})

    lists = {}
    for style, items in pools.items():
        items.sort(key=lambda x: -x["score"])
        per, chosen, held_back = {}, [], []
        for x in items:
            # 3 Dec 2026: the limit is per industry in BSE's finer classification (Banks, Capital Markets, Personal Care),
            # not the 22 broad groups: "Financial Services" let a power exchange and one bank hold back HDFC Bank and SBI
            key = x.get("group") or x["industry"] or x["symbol"]
            if per.get(key, 0) >= PER_INDUSTRY:
                held_back.append(x)
                continue
            per[key] = per.get(key, 0) + 1
            chosen.append(x)
        for i, x in enumerate(chosen, 1):
            x["rank"] = i
        # 3 Dec 2026 (owner: show every company that passes, not only 8): every one, best first, in a short form
        all_rows = [{"symbol": x["symbol"], "name": x["name"], "industry": x["industry"], "score": x["score"],
                     "rank": x.get("rank"), "mcap": x["mcap"], "pe": x["pe"], "ret_12m": x["ret_12m"],
                     "why": x["why"][:1], "watch": x["watch"][:1]} for x in items]
        lists[style] = {"top": chosen[:LIST_SIZE], "ranked": len(items), "next": chosen[LIST_SIZE:LIST_SIZE + 12], "all": all_rows,
                        "industry_cap_held_back": [x["symbol"] for x in held_back[:20]],
                        "left_out": left_out[style]}
    return lists


def _week(d: date) -> str:
    y, w, _ = d.isocalendar()
    return f"{y}-W{w:02d}"


def track(lists: dict, prices: dict, nifty: dict, today: date) -> dict:
    """Updates state/shortlist_history.json and returns the track record. A weekly record is taken on the
    first run of each ISO week; stints open when a company enters a list's top N in a weekly record and
    close when it is absent from the next one."""
    try:
        hist = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        hist = {"weeks": [], "stints": []}
    last_close = lambda sym: prices[sym][0][-1][1] if sym in prices and prices[sym][0] else None
    n_days = sorted(nifty)
    n_now = nifty[n_days[-1]] if n_days else None

    def nifty_on(day):
        prior = [d for d in n_days if d <= day]
        return nifty[prior[-1]] if prior else None

    week = _week(today)
    if not hist["weeks"] or hist["weeks"][-1]["week"] != week:
        rec = {"week": week, "date": today.isoformat(), "lists": {}}
        for style, L in lists.items():
            rec["lists"][style] = [x["symbol"] for x in L["top"]]
        hist["weeks"].append(rec)
        open_ = {(st["style"], st["symbol"]): st for st in hist["stints"] if not st.get("exit_date")}
        for style, syms in rec["lists"].items():
            for sym in syms:
                if (style, sym) not in open_ and last_close(sym):
                    hist["stints"].append({"style": style, "symbol": sym, "entry_date": today.isoformat(),
                                           "entry_price": last_close(sym), "entry_nifty": n_now})
            for (st_style, sym), st in open_.items():
                if st_style == style and sym not in syms:
                    st["exit_date"], st["exit_price"], st["exit_nifty"] = today.isoformat(), last_close(sym), n_now
        HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
        HISTORY_FILE.write_text(json.dumps(hist, separators=(",", ":")), encoding="utf-8")
    # a list that no longer exists (Emerging, 16 Nov 2026): its open stints close now, at today's prices
    gone = [st for st in hist["stints"] if not st.get("exit_date") and st["style"] not in lists]
    for st in gone:
        st["exit_date"], st["exit_price"], st["exit_nifty"] = today.isoformat(), last_close(st["symbol"]), n_now
    if gone:
        HISTORY_FILE.write_text(json.dumps(hist, separators=(",", ":")), encoding="utf-8")

    def perf(st):
        end_p = st.get("exit_price") if st.get("exit_date") else last_close(st["symbol"])
        end_n = st.get("exit_nifty") if st.get("exit_date") else n_now
        if not end_p or not st.get("entry_price") or not end_n or not st.get("entry_nifty"):
            return None
        r, n = (end_p / st["entry_price"] - 1) * 100, (end_n / st["entry_nifty"] - 1) * 100
        return {"ret": round(r, 2), "nifty": round(n, 2), "excess": round(r - n, 2)}

    def weeks_on(style, sym):
        n = 0
        for rec in reversed(hist["weeks"]):
            if sym in rec["lists"].get(style, []):
                n += 1
            else:
                break
        return n

    for style, L in lists.items():
        for x in L["top"]:
            st = next((s for s in hist["stints"] if s["style"] == style and s["symbol"] == x["symbol"]
                       and not s.get("exit_date")), None)
            x["weeks_on"] = weeks_on(style, x["symbol"])
            x["core"] = x["weeks_on"] >= CORE_WEEKS
            if st:
                x["entry_date"] = st["entry_date"]
                x["since_entry"] = perf(st)
    out = {"first_week": hist["weeks"][0]["date"] if hist["weeks"] else None, "weekly_records": len(hist["weeks"]), "styles": {}}
    # every list that ever had picks, so a removed list's final record stays visible (Emerging, 16 Nov 2026)
    for style in list(lists) + sorted({st["style"] for st in hist["stints"]} - set(lists)):
        ps = [(st, perf(st)) for st in hist["stints"] if st["style"] == style]
        ps = [(st, p) for st, p in ps if p]
        closed = [p for st, p in ps if st.get("exit_date")]
        allp = [p for _, p in ps]
        out["styles"][style] = {
            "stints": len(ps), "open": len(ps) - len(closed), "closed": len(closed),
            "avg_excess": round(sum(p["excess"] for p in allp) / len(allp), 2) if allp else None,
            "beat_nifty": sum(1 for p in allp if p["excess"] > 0),
            "closed_detail": [{"symbol": st["symbol"], "entry": st["entry_date"], "exit": st.get("exit_date"), **p}
                              for st, p in ps if st.get("exit_date")][-20:],
        }
        if style not in lists:
            out["styles"][style]["removed"] = max((st.get("exit_date") or "" for st, _ in ps), default=None)
    return out


def publish(stocks, mb_by_sym, industries, prices, nifty, today, generated, names=None, cls=None) -> dict:
    lists = build(stocks, mb_by_sym, industries, prices, nifty, today, names, cls)
    record = track(lists, prices, nifty, today)
    payload = {"generated": generated, "list_size": LIST_SIZE, "per_industry": PER_INDUSTRY, "core_weeks": CORE_WEEKS,
               "weights": WEIGHTS, "lists": lists, "track_record": record}
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return {k: {"ranked": v["ranked"], "top": [x["symbol"] for x in v["top"]]} for k, v in lists.items()}
