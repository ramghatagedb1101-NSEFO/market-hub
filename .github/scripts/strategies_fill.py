"""algo-sync (1 Dec 2026): the relay's strategies, made ready for the trading machine.

    python .github/scripts/strategies_fill.py s.json mt.json s2.json kill.txt

Drops the 'changed' stamp (the file is written only when it really changes), and when the relay returned neither the
evening pick nor the passed list (its read of site/match.json failed), fills both from the private repo's
site/match.json (mt.json; same shape as relay/Strategy.gs stratMatchPick_). Exit 1 when s.json is not a strategies file.
"""
import json
import os
import sys


def pick_of(m: dict) -> dict | None:
    p = m.get("pick")
    return {"asof": m.get("asof"), "key": p.get("key"), "name": p.get("name"), "total": p.get("total"),
            "won": p.get("won"), "strategy": p.get("strategy")} if p else None


def main(src: str, match: str, out: str, kill: str) -> int:
    d = json.load(open(src, encoding="utf-8"))
    if "items" not in d:
        return 1
    d.pop("changed", None)
    if not d.get("match_pick") and not d.get("passed") and os.path.exists(match):
        try:
            m = json.load(open(match, encoding="utf-8"))
            d["match_pick"], d["passed"] = pick_of(m), m.get("passed") or []
            print("strategies: evening pick filled from site/match.json (the relay returned none)")
        except (OSError, ValueError):
            pass
    json.dump(d, open(out, "w", encoding="utf-8"), sort_keys=True)
    open(kill, "w", encoding="utf-8").write(d.get("kill") or "")
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:5]))
