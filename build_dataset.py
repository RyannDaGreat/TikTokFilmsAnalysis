#!/usr/bin/env python3
"""
Command: merges discovery + scraped stats + deep-dive research into the final
catalog dataset (dataset/catalog.json) and computes a transparent, tunable
per-episode revenue estimate over time for every account.

Inputs:
  drama_accounts.json                 discovery metadata (genres, languages, why_notable)
  dataset/accounts/tiktok_*.json      scraped profile + per-video stats
  .frenzy/deepdive_*/results.json     research (entity/ownership/revenue model/links...)

Output:
  dataset/catalog.json                one record per account, ready for the HTML report

Revenue model (intentionally simple + adjustable in the report):
  TikTok Creator Rewards pays roughly $0.40-$1.00 per 1,000 qualified views, and
  only videos >= 60s qualify. We estimate DIRECT TikTok payout as
      est_payout = qualified_views * CREATOR_RPM_USD / 1000
  This is a LOWER-BOUND proxy for creator/studio/AI-network accounts. For
  platform_app / broadcaster accounts, TikTok is a marketing funnel and real
  revenue is app IAP/subscriptions (see deep-dive monetization_notes) — for those,
  the TikTok-payout figure is NOT their business revenue and is flagged as such.
"""
import json, glob, os
from collections import defaultdict

CREATOR_RPM_USD = 0.50           # $ per 1,000 qualified views (TikTok Creator Rewards midpoint)
QUALIFYING_MIN_DURATION_S = 60   # Creator Rewards requires videos > 1 minute
FUNNEL_TYPES = {"platform_app", "broadcaster"}  # TikTok is a funnel, not the revenue source


def est_payout_usd(views, qualifies):
    """
    Pure function. Estimated TikTok Creator-Rewards payout for one video.

    Args:
        views (int): video view count.
        qualifies (bool): whether the video meets the >=60s rule.

    Returns:
        float: estimated USD payout (0 if it doesn't qualify).

    Examples:
        >>> round(est_payout_usd(1_000_000, True), 2)
        500.0
        >>> est_payout_usd(1_000_000, False)
        0.0
    """
    return (views * CREATOR_RPM_USD / 1000.0) if qualifies else 0.0


def month_key(createtime):
    """
    Pure function. Maps a unix timestamp to a 'YYYY-MM' bucket.

    Args:
        createtime (int|None): unix seconds.

    Returns:
        str|None: e.g. '2025-08', or None if no timestamp.

    Examples:
        >>> month_key(1756503000)
        '2025-08'
        >>> month_key(None) is None
        True
    """
    if not createtime:
        return None
    import datetime
    return datetime.datetime.fromtimestamp(int(createtime), datetime.timezone.utc).strftime("%Y-%m")


# ---- load inputs -------------------------------------------------------------
discovery = {a["username"]: a for a in json.load(open("drama_accounts.json"))["accounts"]}

deepdive = {}
for f in glob.glob(".frenzy/deepdive_*/results.json"):
    try:
        for rec in json.load(open(f)):
            u = (rec.get("username") or "").lstrip("@").lower()
            if u:
                deepdive[u] = rec
    except Exception as e:
        print(f"warn: bad deepdive file {f}: {e}")

records = []
for u_disc, disc in discovery.items():
    u = u_disc.lower()
    scraped_path = f"dataset/accounts/tiktok_{u_disc}.json"
    scraped = json.load(open(scraped_path)) if os.path.exists(scraped_path) else None
    prof = (scraped or {}).get("profile", {})
    vids = (scraped or {}).get("videos", [])

    # per-video revenue + monthly time series
    monthly = defaultdict(lambda: {"views": 0, "videos": 0, "est_payout_usd": 0.0})
    total_views = total_likes = total_comments = total_shares = 0
    total_payout = 0.0
    qualifying_videos = 0
    for v in vids:
        views = v.get("views") or 0
        dur = v.get("duration") or 0
        qualifies = dur >= QUALIFYING_MIN_DURATION_S
        pay = est_payout_usd(views, qualifies)
        v["est_payout_usd"] = round(pay, 2)
        total_views += views
        total_likes += v.get("likes") or 0
        total_comments += v.get("comments") or 0
        total_shares += (v.get("shares") or v.get("reposts") or 0)
        total_payout += pay
        qualifying_videos += 1 if qualifies else 0
        mk = month_key(v.get("createTime"))
        if mk:
            monthly[mk]["views"] += views
            monthly[mk]["videos"] += 1
            monthly[mk]["est_payout_usd"] += pay

    dd = deepdive.get(u, {})
    n = len(vids)
    is_funnel = dd.get("entity_type") in FUNNEL_TYPES

    records.append({
        "username": prof.get("username") or u_disc,
        "display_name": prof.get("display_name") or disc.get("display_name"),
        "scraped": scraped is not None,
        "profile_url": prof.get("profile_url"),
        "avatar": prof.get("avatar"),
        "bio": prof.get("bio"),
        "followers": prof.get("followers"),
        "following": prof.get("following"),
        "likes_total": prof.get("likes_total"),
        "verified": prof.get("verified"),
        # discovery
        "genres": disc.get("genres"),
        "languages": disc.get("languages"),
        "why_notable": disc.get("why_notable"),
        "found_by_count": disc.get("found_by_count"),
        # deep-dive (research)
        "entity_type": dd.get("entity_type"),
        "parent_company": dd.get("parent_company"),
        "ownership": dd.get("ownership"),
        "stock_ticker": dd.get("stock_ticker"),
        "funding": dd.get("funding"),
        "country_hq": dd.get("country_hq"),
        "founded_year": dd.get("founded_year"),
        "team_size_est": dd.get("team_size_est"),
        "num_creators_est": dd.get("num_creators_est"),
        "is_ai_generated": dd.get("is_ai_generated"),
        "production_model": dd.get("production_model"),
        "revenue_model": dd.get("revenue_model"),
        "monetization_notes": dd.get("monetization_notes"),
        "notable_series": dd.get("notable_series"),
        "research_links": dd.get("links"),
        "research_summary": dd.get("summary"),
        "research_confidence": dd.get("confidence"),
        "research_sources": dd.get("sources"),
        # scraped aggregates
        "videos_public_count": n,
        "total_views": total_views,
        "total_likes": total_likes,
        "total_comments": total_comments,
        "total_shares": total_shares,
        "avg_views_per_video": round(total_views / n) if n else 0,
        "qualifying_videos": qualifying_videos,
        # revenue estimate
        "est_tiktok_payout_total_usd": round(total_payout, 2),
        "est_payout_per_episode_usd": round(total_payout / n, 2) if n else 0,
        "tiktok_is_funnel": is_funnel,  # if True, app/brand revenue (not this) is primary
        "revenue_timeseries": [
            {"month": m, **{k: (round(val, 2) if k == "est_payout_usd" else val) for k, val in d.items()}}
            for m, d in sorted(monthly.items())
        ],
        "videos": vids,  # full per-episode list (with est_payout_usd)
    })

records.sort(key=lambda r: r["followers"] or 0, reverse=True)

out = {
    "assumptions": {
        "creator_rpm_usd_per_1000_qualified_views": CREATOR_RPM_USD,
        "qualifying_min_duration_s": QUALIFYING_MIN_DURATION_S,
        "note": "est_tiktok_payout is a tunable lower-bound proxy for direct TikTok Creator-Rewards income. For platform_app/broadcaster accounts (tiktok_is_funnel=true), real revenue is app IAP/subscriptions per monetization_notes, not this figure.",
    },
    "accounts_count": len(records),
    "deepdive_coverage": sum(1 for r in records if r["entity_type"]),
    "accounts": records,
}
os.makedirs("dataset", exist_ok=True)
json.dump(out, open("dataset/catalog.json", "w"), indent=2, ensure_ascii=False)

print(f"catalog: {len(records)} accounts, deep-dive coverage {out['deepdive_coverage']}/{len(records)}")
print(f"total est TikTok payout across all: ${sum(r['est_tiktok_payout_total_usd'] for r in records):,.0f}")
print(f"total views across all: {sum(r['total_views'] for r in records):,}")
print("top 5 by followers:")
for r in records[:5]:
    print(f"  @{r['username']:<22} {r['followers']:>12,} followers  {r['videos_public_count']:>5} vids  ${r['est_tiktok_payout_total_usd']:>12,.0f} est  [{r.get('entity_type')}]")
