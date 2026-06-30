#!/usr/bin/env python3
"""
Command: retry pass for accounts that failed in run_batch (transient soft-blocks
under concurrency). Re-scrapes each with low concurrency + jitter, writes recovered
per-account JSONs, and rewrites dataset/failures.json with only the still-failing.

Usage: python run_retry.py [workers]   (default 2)
"""
import sys, json, time, random
from concurrent.futures import ThreadPoolExecutor, as_completed
import scrape_tiktok

OUT_DIR, ACCT_DIR = "dataset", "dataset/accounts"
WORKERS = int(sys.argv[1]) if len(sys.argv) > 1 else 2

failures = json.load(open(OUT_DIR + "/failures.json"))
handles = [f["username"] for f in failures]
print(f"== retry pass: {len(handles)} failed accounts, {WORKERS} workers ==", flush=True)

still_failing, recovered = [], 0


def work(handle):
    """Command. Re-scrapes one handle with a small random delay; returns (handle, ok, err)."""
    time.sleep(random.uniform(0.5, 2.5))
    try:
        scrape_tiktok.scrape_account_fast(handle, out_dir=ACCT_DIR)
        return handle, True, None
    except Exception as e:
        return handle, False, f"{type(e).__name__}: {e}"


with ThreadPoolExecutor(max_workers=WORKERS) as pool:
    futs = {pool.submit(work, h): h for h in handles}
    for fut in as_completed(futs):
        handle, ok, err = fut.result()
        if ok:
            recovered += 1
            print(f"  recovered @{handle}", flush=True)
        else:
            still_failing.append({"username": handle, "error": err})
            print(f"  STILL FAIL @{handle}: {err}", flush=True)

json.dump(still_failing, open(OUT_DIR + "/failures.json", "w"), indent=2, ensure_ascii=False)
print(f"\n== retry done: recovered {recovered}/{len(handles)}, {len(still_failing)} still failing ==", flush=True)
