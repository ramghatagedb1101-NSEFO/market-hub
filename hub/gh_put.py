"""Saving a file to the private repo through GitHub's contents API, retried when GitHub refuses it with 409 Conflict.

3 Dec 2026: the research program commits to the private repo every few seconds at times; a large save (library.json,
several MB) that crosses one of those commits is refused with 409 although the file itself did not change. The 06:15
library run failed twice that way. The save is now retried with the file's current version. With keep_sha, a retry
happens only while the file is still the version the caller read (so a batch never overwrites another batch's work).
"""
from __future__ import annotations

import time

import requests


def put(url: str, headers: dict, msg: dict, timeout: int = 120, keep_sha: bool = False, tries: int = 5):
    for attempt in range(tries):
        r = requests.put(url, headers=headers, json=msg, timeout=timeout)
        # 3 Dec 2026: a 403 "secondary rate limit" (many saves in a short time) also failed a library batch; wait it out
        if r.status_code in (403, 429) and "rate limit" in r.text.lower() and attempt < tries - 1:
            time.sleep(int(r.headers.get("retry-after") or 60))
            continue
        if r.status_code in (409, 422) and attempt < tries - 1:
            time.sleep(3 * (attempt + 1))
            got = requests.get(url, headers=headers, timeout=30)
            cur = got.json().get("sha") if got.status_code == 200 else None
            if keep_sha and cur != msg.get("sha"):
                r.raise_for_status()          # the file itself changed: a real conflict, do not overwrite
            if cur:
                msg["sha"] = cur
            else:
                msg.pop("sha", None)
            continue
        r.raise_for_status()
        return r
    return r
