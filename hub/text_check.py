"""Checks every line of text the phone and dashboard will show, before it is published (3 Dec 2026).

Owner, 3 Dec 2026: "we cant keep fixing things for each stock separately. the reason for the mistakes need to be
corrected." Each reason line was written with its own number format and nothing read the finished text: "-0%",
"0.0% pledged", "within -0% of its 52-week high" and the same fact said twice reached the phone one at a time.

hub/site_data.push runs every changed file through clean() on its way to the private repo:
  - repaired on the way (no human needed): a signed zero ("-0%", "+0.0%", "-0 pts") becomes "0%"; a date written
    2026-09-30 inside a sentence becomes "Wed 30 Sep 2026" (and "2026-10-27..2026-11-10" "... to ..."), reported so
    the line that wrote it gets fixed too;
  - reported as a GitHub warning on the run (and returned): missing values printed as words (nan, None, null,
    undefined), "+-", and the same line twice in one list.
Text copied from a company's own filing (NSE announcement text) is left alone: it is theirs, not ours.

`python -m hub.text_check FILE...` checks files by hand (used in audits: every row, not the top few).
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date

# keys whose strings are the source's own words (NSE announcement text), not ours
SOURCE_TEXT = {"x"}
# keys whose strings are machine values (ids, dates, contract names), never shown as a sentence
# keys holding lists of labels, not sentences ("cls": sector / industry / sub-industry, where two levels can share a name)
LABELS = {"cls"}
MACHINE = {"id", "as", "t", "date", "as_of", "generated", "updated", "period", "contract", "i", "n", "doc_type", "cat"}

SIGNED_ZERO = re.compile(r"(?<![\d.])[-+−]0(?:\.0+)?(?=\s?(?:%|pts?\b|x\b|×))")
WARN = [
    (re.compile(r"\b(?:nan|NaN|None|null|undefined)\b"), "a missing value printed as a word"),
    (re.compile(r"\+-|-\+"), "two signs"),
]
ISO_DATE = re.compile(r"(?<![\w-])(\d{4})-(\d{2})-(\d{2})(?![\w-])")
ISO_RANGE = re.compile(r"(?<![\w-])(\d{4}-\d{2}-\d{2})\.\.(\d{4}-\d{2}-\d{2})(?![\w-])")


def _day(m) -> str:
    try:
        d = date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        return f"{d:%a} {d.day} {d:%b %Y}"
    except ValueError:
        return m.group(0)


def fix_dates(s: str) -> str:
    """'2026-09-30' -> 'Wed 30 Sep 2026' inside a sentence (3 Dec 2026)."""
    return ISO_DATE.sub(_day, ISO_RANGE.sub(r"\1 to \2", s))


def _sentence(s: str) -> bool:
    return " " in s and re.search(r"[A-Za-z]{3}", s) is not None


def clean(obj, where: str = ""):
    """Returns (cleaned object, repairs, problems). repairs / problems are lists of (where, text, what)."""
    repairs, problems = [], []

    def fix(o, key, path):
        if key in LABELS:
            return o
        if isinstance(o, dict):
            return {k: fix(v, k, f"{path}.{k}") for k, v in o.items()}
        if isinstance(o, list):
            out = [fix(v, key, f"{path}[]") for v in o]
            texts = [v for v in out if isinstance(v, str) and _sentence(v)]
            seen = set()
            for t in texts:
                if t in seen:
                    problems.append((path, t, "the same line twice in one list"))
                seen.add(t)
            return out
        if not isinstance(o, str) or key in SOURCE_TEXT or key in MACHINE or not _sentence(o):
            return o
        new = SIGNED_ZERO.sub("0", o)
        if new != o:
            repairs.append((path, o, "signed zero"))
        dated = fix_dates(new)
        if dated != new:
            repairs.append((path, new, "date written as yyyy-mm-dd"))
            new = dated
        for pat, what in WARN:
            if pat.search(new):
                problems.append((path, new, what))
        return new

    return fix(obj, "", where), repairs, problems


def clean_bytes(name: str, data: bytes):
    """For site_data.push: the file's bytes, repaired, plus what was found. Non-JSON files pass through."""
    if not name.endswith(".json"):
        return data, [], []
    try:
        obj = json.loads(data.decode("utf-8"))
    except ValueError:
        return data, [], []
    new, repairs, problems = clean(obj, name)
    if repairs:
        data = json.dumps(new, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return data, repairs, problems


def report(name, repairs, problems, limit=5):
    """GitHub warning lines, a few examples each, so a run shows them without failing."""
    if repairs:
        print(f"::warning title=text repaired in {name}::{len(repairs)} line(s), e.g. "
              + " | ".join(t for _, t, _ in repairs[:limit]))
    kinds = {}
    for p, t, what in problems:
        kinds.setdefault(what, []).append(f"{p}: {t[:120]}")
    for what, rows in kinds.items():
        print(f"::warning title=text check {name}::{what}: {len(rows)} line(s), e.g. " + " | ".join(rows[:limit]))


if __name__ == "__main__":
    bad = 0
    for f in sys.argv[1:]:
        raw = open(f, "rb").read()
        _, rep, prob = clean_bytes(f, raw)
        report(f, rep, prob, limit=20)
        bad += len(rep) + len(prob)
        print(f"{f}: {len(rep)} to repair, {len(prob)} to look at")
    sys.exit(1 if bad else 0)
