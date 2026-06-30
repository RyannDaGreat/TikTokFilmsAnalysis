#!/usr/bin/env python3
"""
Command: scrapes every account in drama_accounts.json via scrape_tiktok.scrape_account,
merges discovery metadata + live scraped stats into one giant dataset, and logs every
failure loudly (never silently dropped).

Outputs:
  dataset/accounts/tiktok_<user>.json   (one per account)
  dataset/dramas_top200.json            (merged: discovery meta + scraped profile/videos)
  dataset/failures.json                 (handle + error for every account that failed)

Usage: python run_batch.py [workers]   (default 4 concurrent accounts)
"""
import sys
import json
import time
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed

import scrape_tiktok

OUT_DIR = "dataset"
ACCT_DIR = OUT_DIR + "/accounts"
WORKERS = int(sys.argv[1]) if len(sys.argv) > 1 else 4

discovery = json.load(open("drama_accounts.json"))["accounts"]
meta_by_handle = {a["username"]: a for a in discovery}
handles = [a["username"] for a in discovery]

results = {}
failures = []
done = 0
total = len(handles)
t0 = time.time()


def work(handle):
    """Command. Scrapes one handle (fast bulk path); returns (handle, result_or_None, error_or_None)."""
    try:
        res = scrape_tiktok.scrape_account_fast(handle, out_dir=ACCT_DIR)
        return handle, res, None
    except Exception as e:
        return handle, None, f"{type(e).__name__}: {e}"


print(f"== batch scrape: {total} accounts, {WORKERS} workers ==", flush=True)
with ThreadPoolExecutor(max_workers=WORKERS) as pool:
    futures = {pool.submit(work, h): h for h in handles}
    for fut in as_completed(futures):
        handle, res, err = fut.result()
        done += 1
        elapsed = time.time() - t0
        if err:
            failures.append({"username": handle, "error": err})
            print(f"[{done}/{total}] FAIL @{handle}: {err}  ({elapsed:.0f}s elapsed)", flush=True)
        else:
            results[handle] = res
            v = res["videos_public_count"]
            f = res["profile"]["followers"]
            print(f"[{done}/{total}] ok   @{handle}: {v} videos, {f:,} followers  ({elapsed:.0f}s)", flush=True)

# Merge discovery metadata with scraped data, ranked by real follower count
merged = []
for handle, res in results.items():
    m = meta_by_handle.get(handle, {})
    merged.append({
        "username": handle,
        "discovery": {
            "display_name": m.get("display_name"),
            "genres": m.get("genres"),
            "languages": m.get("languages"),
            "why_notable": m.get("why_notable"),
            "found_by": m.get("found_by"),
            "found_by_count": m.get("found_by_count"),
            "followers_est_research": m.get("followers_str"),
        },
        "scraped": res,
    })
merged.sort(key=lambda r: r["scraped"]["profile"]["followers"], reverse=True)

giant = {
    "scraped_at_utc": scrape_tiktok.iso_utc(int(time.time())),
    "accounts_total": total,
    "accounts_succeeded": len(results),
    "accounts_failed": len(failures),
    "accounts": merged,
}
json.dump(giant, open(OUT_DIR + "/dramas_top200.json", "w"), indent=2, ensure_ascii=False)
json.dump(failures, open(OUT_DIR + "/failures.json", "w"), indent=2, ensure_ascii=False)

print(f"\n== DONE: {len(results)}/{total} ok, {len(failures)} failed in {time.time()-t0:.0f}s ==", flush=True)
print(f"   -> {OUT_DIR}/dramas_top200.json", flush=True)
if failures:
    print(f"   -> {OUT_DIR}/failures.json  ({len(failures)} failures logged)", flush=True)
