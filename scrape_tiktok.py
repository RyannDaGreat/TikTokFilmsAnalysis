#!/usr/bin/env python3
# /// script
# dependencies = ["requests", "yt-dlp", "fire", "pysocks", "rp"]
# ///
"""
Scalable TikTok public-profile scraper — no browser, no signing, no login.

Give it one or more usernames; it writes one JSON per account containing the
full public profile info plus every publicly-accessible video with all stats
(views, likes, comments, shares, saves, caption, upload date).

Discovered by a 10-agent frenzy as the most reliable + scalable route:
  1. GET /@username  HTML  -> ttwid cookie + secUid + profile-level stats
  2. GET /api/user/playlist/?secUid=...        -> playlists (name, mixId, count)
  3. GET /api/mix/item_list/?mixId=... (paged) -> playlist ("episode") video IDs
  4. yt-dlp --flat-playlist @username          -> all public IDs incl. standalones
  5. GET /@username/video/<id> HTML            -> per-video full stats (incl. shares)

Signing (X-Bogus / a_bogus / X-Gnarly) is NOT needed — the ttwid cookie from the
plain profile GET is sufficient for the playlist / mix / video-page routes. The
main feed endpoint /api/post/item_list IS bot-walled, so step 4 uses yt-dlp to
discover IDs instead. Only publicly-visible videos are reachable; deleted or
unpublished/scheduled posts show as empty mix-cursor slots and are invisible to
anyone not logged in as a follower.

Usage:
    python scrape_tiktok.py aidramalabs_anime2
    python scrape_tiktok.py user_a user_b user_c          # many accounts
    python scrape_tiktok.py --usernames=user_a,user_b      # via Fire flag

Scaling note: pure HTTP, ~0.4s/request, no rate-limiting observed up to hundreds
of videos. For thousands of accounts run behind rotating residential proxies and
a worker pool (see .frenzy/scratchpad_10 and scratchpad_2 RESULT.md).
"""

import os
import json
import re
import time
import subprocess
from urllib.parse import urlencode
import datetime

import requests
import fire

BROWSER_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
)
REQUEST_DELAY_SECONDS = 0.4
REHYDRATION_RE = re.compile(
    r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>', re.DOTALL
)


def iso_utc(timestamp):
    """
    Pure function. Converts a unix timestamp (seconds) to an ISO-8601 UTC string.

    Args:
        timestamp (int | str): Seconds since the epoch.

    Returns:
        str: e.g. "2025-08-29T21:30:00Z".

    Examples:
        >>> iso_utc(1756503000)
        '2025-08-29T21:30:00Z'
        >>> iso_utc("1755074910")
        '2025-08-13T08:48:30Z'
    """
    return datetime.datetime.fromtimestamp(int(timestamp), datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_rehydration(html):
    """
    Pure function. Extracts and parses the __UNIVERSAL_DATA_FOR_REHYDRATION__
    JSON blob TikTok embeds in every page's HTML.

    Args:
        html (str): Raw page HTML.

    Returns:
        dict: The "__DEFAULT_SCOPE__" object, or {} if the blob is absent.

    Examples:
        >>> parse_rehydration("<html>no blob here</html>")
        {}
        >>> # scope = parse_rehydration(profile_html)
        >>> # scope["webapp.user-detail"]["userInfo"]["user"]["nickname"]  # 'AnimeVerse'
    """
    match = REHYDRATION_RE.search(html)
    if not match:
        return {}
    return json.loads(match.group(1)).get("__DEFAULT_SCOPE__", {})


def warp_proxy_url():
    """
    Query (untested on macOS — WARP auto-install is Linux-only; verify on a Linux box).
    Ensures a free Cloudflare WARP SOCKS5 proxy is running (via rp) and returns its
    URL. Use to swap egress IP when TikTok soft-blocks the direct one (datacenter
    "are you a bot" walls). Idempotent.

    Returns:
        str: e.g. "socks5h://127.0.0.1:49876".

    Examples:
        >>> # warp_proxy_url()  # 'socks5h://127.0.0.1:49876'
    """
    import rp
    return rp.r._ensure_warp_proxy_running()


def open_session(proxy_url=None):
    """
    Query. Builds a requests session with a realistic browser UA, optionally
    routed through a SOCKS5 proxy.

    Args:
        proxy_url (str | None): SOCKS5 proxy URL, or None for a direct connection.

    Returns:
        requests.Session

    Examples:
        >>> s = open_session()
        >>> "Mozilla" in s.headers["User-Agent"]
        True
    """
    session = requests.Session()
    session.headers.update({
        "User-Agent": BROWSER_UA,
        "Accept-Language": "en-US,en;q=0.9",
    })
    if proxy_url:
        session.proxies = {"http": proxy_url, "https": proxy_url}
    return session


def fetch_profile(session, username):
    """
    Query. Fetches the profile page; returns parsed profile info + stats and,
    as a side effect on the session, the ttwid/csrf cookies needed downstream.

    Args:
        session (requests.Session): Mutated in place (cookies populated).
        username (str): Handle without the @.

    Returns:
        dict: {username, display_name, user_id, sec_uid, bio, verified, private,
               account_created, avatar, followers, following, likes_total,
               video_count_reported, friends}

    Examples:
        >>> # p = fetch_profile(open_session(), "aidramalabs_anime2")
        >>> # p["followers"], p["video_count_reported"]  # (5925556, 6)
    """
    profile_url = f"https://www.tiktok.com/@{username}"
    resp = session.get(profile_url, timeout=15)
    resp.raise_for_status()
    scope = parse_rehydration(resp.text)
    info = (scope.get("webapp.user-detail") or {}).get("userInfo")
    if not info or "user" not in info:
        raise ValueError(f"no userInfo in profile page for @{username} (private, region-locked, or nonexistent)")
    user, stats = info["user"], info["statsV2"]
    return {
        "username": user["uniqueId"],
        "display_name": user["nickname"],
        "profile_url": profile_url,
        "user_id": user["id"],
        "sec_uid": user["secUid"],
        "bio": user["signature"],
        "verified": user["verified"],
        "private": user["privateAccount"],
        "account_created": iso_utc(user["createTime"]),
        "avatar": user["avatarLarger"],
        "followers": int(stats["followerCount"]),
        "following": int(stats["followingCount"]),
        "likes_total": int(stats["heartCount"]),
        "video_count_reported": int(stats["videoCount"]),
        "friends": int(stats["friendCount"]),
    }


def fetch_playlists(session, sec_uid, profile_url):
    """
    Query. Lists a user's playlists ("mixes") via /api/user/playlist/. No signing.

    Args:
        session (requests.Session): Session carrying the ttwid cookie.
        sec_uid (str): The user's secUid.
        profile_url (str): Used as the Referer header.

    Returns:
        list[dict]: Each {name, mixId, posts_claimed}.

    Examples:
        >>> # fetch_playlists(s, SEC_UID, URL)
        >>> # [{"name": "The Erased Seven", "mixId": "7543930762567895838", "posts_claimed": 14}, ...]
    """
    params = {
        "aid": "1988", "app_name": "tiktok_web", "device_platform": "web_pc",
        "secUid": sec_uid, "count": "35", "cursor": "0",
    }
    url = "https://www.tiktok.com/api/user/playlist/?" + urlencode(params)
    resp = session.get(url, headers={"Referer": profile_url, "Accept": "application/json"}, timeout=15)
    resp.raise_for_status()
    return [
        {"name": pl.get("name"), "mixId": pl.get("id"), "posts_claimed": pl.get("videoCount")}
        for pl in resp.json().get("playList", [])
    ]


def fetch_mix_video_ids(session, mix_id, profile_url):
    """
    Query. Paginates /api/mix/item_list/ to collect accessible video IDs for one
    playlist. The cursor is an oldest-first index; empty slots = private/deleted.

    Args:
        session (requests.Session): Session carrying the ttwid cookie.
        mix_id (str): Playlist mixId.
        profile_url (str): Used as the Referer header.

    Returns:
        list[str]: Accessible video IDs (may be fewer than posts_claimed).

    Examples:
        >>> # fetch_mix_video_ids(s, "7543930762567895838", URL)
        >>> # ['7545673231525612831', ...]   # 5 of 14 claimed
    """
    cursor, ids = 0, []
    while True:
        params = {
            "aid": "1988", "app_name": "tiktok_web", "device_platform": "web_pc",
            "mixId": mix_id, "count": "30", "cursor": str(cursor),
        }
        url = "https://www.tiktok.com/api/mix/item_list/?" + urlencode(params)
        resp = session.get(url, headers={"Referer": profile_url, "Accept": "application/json"}, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        ids.extend(item["id"] for item in data.get("itemList", []))
        if not data.get("hasMore"):
            break
        cursor = int(data.get("cursor", cursor + 1))
        time.sleep(REQUEST_DELAY_SECONDS)
    return ids


def discover_video_ids(username, proxy_url=None):
    """
    Query. Enumerates all public video IDs (incl. standalones) via yt-dlp's
    flat-playlist mode — substitutes for the bot-walled /api/post/item_list.

    Args:
        username (str): Handle without the @.
        proxy_url (str | None): SOCKS5/HTTP proxy URL passed to yt-dlp --proxy.

    Returns:
        list[str]: Video IDs, newest first.

    Examples:
        >>> # discover_video_ids("aidramalabs_anime2")  # ['7546609487625391391', ...] (6 ids)
    """
    cmd = ["yt-dlp", "--flat-playlist", "--print", "%(id)s", "--no-warnings"]
    if proxy_url:
        cmd += ["--proxy", proxy_url]
    cmd.append(f"https://www.tiktok.com/@{username}")
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]


def fetch_video_stats(session, username, video_id):
    """
    Query. Pulls one video's full stats from its page's rehydration JSON. No signing.

    Args:
        session (requests.Session): Session carrying the ttwid cookie.
        username (str): Handle without the @.
        video_id (str): Video ID.

    Returns:
        dict | None: {id, url, caption, createTime, views, likes, comments,
                      shares, saves}, or None if the page lacked data.

    Examples:
        >>> # fetch_video_stats(s, "aidramalabs_anime2", "7543937753361173790")["views"]  # 305900
    """
    url = f"https://www.tiktok.com/@{username}/video/{video_id}"
    resp = session.get(url, timeout=15)
    if resp.status_code != 200:
        return None
    scope = parse_rehydration(resp.text)
    item = scope.get("webapp.video-detail", {}).get("itemInfo", {}).get("itemStruct", {})
    if not item:
        return None
    s = item.get("stats", {})
    return {
        "id": video_id,
        "url": url,
        "caption": item.get("desc", ""),
        "createTime": int(item["createTime"]),
        "upload_date": iso_utc(item["createTime"]),
        "views": int(s.get("playCount", 0)),
        "likes": int(s.get("diggCount", 0)),
        "comments": int(s.get("commentCount", 0)),
        "shares": int(s.get("shareCount", 0)),
        "saves": int(s.get("collectCount", 0)),
    }


def scrape_account(username, proxy=False, out_dir="."):
    """
    Command. Runs the full pipeline for one account and writes
    <out_dir>/tiktok_<username>.json. Returns the result dict.

    Args:
        username (str): Handle (with or without @).
        proxy (bool): Route all traffic through the free Cloudflare WARP SOCKS5
                      proxy (via rp) to dodge datacenter-IP soft-blocks. One shared
                      egress IP — not residential rotation. Defaults to False.
        out_dir (str): Directory to write the per-account JSON into. Defaults to cwd.

    Returns:
        dict: {profile, playlists, videos_public_count, videos}.

    Examples:
        >>> # scrape_account("aidramalabs_anime2")["videos_public_count"]  # 6
    """
    username = username.lstrip("@")
    proxy_url = warp_proxy_url() if proxy else None
    session = open_session(proxy_url)
    print(f"[{username}] profile…")
    profile = fetch_profile(session, username)

    print(f"[{username}] playlists…")
    playlists = fetch_playlists(session, profile["sec_uid"], profile["profile_url"])
    id_to_playlist = {}
    for pl in playlists:
        if pl["posts_claimed"]:
            ids = fetch_mix_video_ids(session, pl["mixId"], profile["profile_url"])
            pl["posts_public"] = len(ids)
            for vid in ids:
                id_to_playlist[vid] = pl["name"]
            print(f"  - {pl['name']}: {len(ids)}/{pl['posts_claimed']} public")
        else:
            pl["posts_public"] = 0

    print(f"[{username}] discovering video IDs (yt-dlp)…")
    all_ids = discover_video_ids(username, proxy_url)
    for vid in id_to_playlist:
        if vid not in all_ids:
            all_ids.append(vid)
    print(f"  {len(all_ids)} public videos")

    videos = []
    for i, vid in enumerate(all_ids, 1):
        stats = fetch_video_stats(session, username, vid)
        if stats:
            stats["playlist"] = id_to_playlist.get(vid)
            videos.append(stats)
            print(f"  [{i}/{len(all_ids)}] {vid} views={stats['views']}")
        else:
            print(f"  [{i}/{len(all_ids)}] {vid} FAILED")
        time.sleep(REQUEST_DELAY_SECONDS)

    videos.sort(key=lambda v: v["createTime"], reverse=True)
    result = {
        "scraped_at_utc": iso_utc(int(time.time())),
        "profile": profile,
        "playlists": playlists,
        "videos_public_count": len(videos),
        "videos": videos,
    }
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"tiktok_{username}.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(f"[{username}] -> {out_path}  ({len(videos)} videos, "
          f"{sum(v['views'] for v in videos):,} total views)\n")
    return result


def _best_thumbnail(entry):
    """
    Pure function. Picks the widest thumbnail URL from a yt-dlp entry's thumbnails list.

    Args:
        entry (dict): A yt-dlp flat-playlist entry.

    Returns:
        str | None: The chosen thumbnail URL, or None if absent.

    Examples:
        >>> _best_thumbnail({"thumbnails": [{"url": "a", "width": 100}, {"url": "b", "width": 720}]})
        'b'
        >>> _best_thumbnail({})  # None
    """
    thumbs = entry.get("thumbnails") or []
    if not thumbs:
        return None
    return max(thumbs, key=lambda t: t.get("width", 0) or 0).get("url")


def _video_from_ytdlp_entry(e, username):
    """
    Pure function. Maps one yt-dlp flat-playlist entry to our video schema.

    Args:
        e (dict): a yt-dlp entry.
        username (str): handle (for building a fallback url).

    Returns:
        dict: {id,url,caption,createTime,upload_date,duration,views,likes,comments,reposts,saves,thumbnail}.

    Examples:
        >>> _video_from_ytdlp_entry({"id":"7","view_count":100,"timestamp":1756503000}, "u")["views"]
        100
    """
    ts = e.get("timestamp")
    return {
        "id": e.get("id"),
        "url": e.get("url") or f"https://www.tiktok.com/@{username}/video/{e.get('id')}",
        "caption": e.get("title") or e.get("description") or "",
        "createTime": ts,
        "upload_date": iso_utc(ts) if ts else None,
        "duration": e.get("duration"),
        "views": e.get("view_count") or 0,
        "likes": e.get("like_count") or 0,
        "comments": e.get("comment_count") or 0,
        "reposts": e.get("repost_count") or 0,
        "saves": e.get("save_count") or 0,
        "thumbnail": _best_thumbnail(e),
    }


def fetch_mix_videos(session, mix_id, profile_url):
    """
    Query. Returns full video records (not just IDs) for a playlist via
    /api/mix/item_list/, which embeds per-video stats. No signing. Used as the
    fallback when yt-dlp can't enumerate a ticket-guard-blocked feed.

    Args:
        session (requests.Session): session carrying the ttwid cookie.
        mix_id (str): playlist mixId.
        profile_url (str): Referer header.

    Returns:
        list[dict]: videos in our schema (views from playCount, saves from collectCount).

    Examples:
        >>> # fetch_mix_videos(s, "7543930762567895838", URL)[0]["views"]  # 305900
    """
    cursor, out = 0, []
    while True:
        params = {
            "aid": "1988", "app_name": "tiktok_web", "device_platform": "web_pc",
            "mixId": mix_id, "count": "30", "cursor": str(cursor),
        }
        url = "https://www.tiktok.com/api/mix/item_list/?" + urlencode(params)
        resp = session.get(url, headers={"Referer": profile_url, "Accept": "application/json"}, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        for it in data.get("itemList", []):
            st = it.get("stats", {})
            ts = it.get("createTime")
            vid = (it.get("video") or {})
            out.append({
                "id": it.get("id"),
                "url": f"https://www.tiktok.com/@{it.get('author', {}).get('uniqueId', '')}/video/{it.get('id')}",
                "caption": it.get("desc", ""),
                "createTime": int(ts) if ts else None,
                "upload_date": iso_utc(ts) if ts else None,
                "duration": vid.get("duration"),
                "views": st.get("playCount") or 0,
                "likes": st.get("diggCount") or 0,
                "comments": st.get("commentCount") or 0,
                "reposts": st.get("shareCount") or 0,
                "saves": st.get("collectCount") or 0,
                "thumbnail": vid.get("cover") or vid.get("originCover"),
            })
        if not data.get("hasMore"):
            break
        cursor = int(data.get("cursor", cursor + 1))
        time.sleep(REQUEST_DELAY_SECONDS)
    return out


def scrape_account_fast(username, out_dir="."):
    """
    Command. Bulk-scale scrape: one profile fetch + one `yt-dlp --flat-playlist -J`
    call gives every public video with full stats — O(1) requests regardless of
    video count (vs scrape_account's O(videos) page fetches). Trade-off: no literal
    shareCount (repost_count + save_count stand in). Writes <out_dir>/tiktok_<user>.json.

    Args:
        username (str): Handle (with or without @).
        out_dir (str): Directory for the per-account JSON. Defaults to cwd.

    Returns:
        dict: {scraped_at_utc, profile, playlists, videos_public_count, videos[…]}.

    Examples:
        >>> # scrape_account_fast("aidramalabs_anime2")["videos_public_count"]  # 6
    """
    username = username.lstrip("@")
    session = open_session()
    profile = fetch_profile(session, username)
    try:
        playlists = fetch_playlists(session, profile["sec_uid"], profile["profile_url"])
    except Exception:
        playlists = []  # playlists are a nice-to-have; never block the scrape on them

    out = subprocess.run(
        ["yt-dlp", "--flat-playlist", "-J", "--no-warnings",
         f"https://www.tiktok.com/@{username}"],
        capture_output=True, text=True, timeout=300,
    )
    # yt-dlp prints the literal `null` (parses to None) when the feed is empty or
    # ticket-guard-blocked — guard against it instead of crashing on None.get.
    parsed = json.loads(out.stdout) if out.stdout.strip() else None
    entries = parsed.get("entries", []) if isinstance(parsed, dict) else []

    videos = [_video_from_ytdlp_entry(e, username) for e in entries]

    # Fallback: if yt-dlp couldn't enumerate the feed (blocked/empty), pull videos
    # straight from the playlist/mix endpoint, which carries full stats and is not
    # ticket-guarded. Recovers playlist-organized accounts the main feed hides.
    if not videos:
        seen = set()
        for pl in playlists:
            if not pl.get("mixId"):
                continue
            try:
                for v in fetch_mix_videos(session, pl["mixId"], profile["profile_url"]):
                    if v["id"] not in seen:
                        seen.add(v["id"])
                        v["playlist"] = pl.get("name")
                        videos.append(v)
            except Exception:
                pass  # one bad playlist shouldn't sink the others

    videos.sort(key=lambda v: v["createTime"] or 0, reverse=True)

    result = {
        "scraped_at_utc": iso_utc(int(time.time())),
        "profile": profile,
        "playlists": playlists,
        "videos_public_count": len(videos),
        "videos": videos,
    }
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"tiktok_{username}.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(f"[{username}] -> {out_path}  ({len(videos)} videos, "
          f"{sum(v['views'] for v in videos):,} total views)", flush=True)
    return result


def main(*usernames, usernames_csv=None, proxy=False):
    """
    Command. CLI entry: scrapes each given account. Accepts positional handles
    and/or a comma-separated --usernames_csv flag.

    Args:
        *usernames (str): One or more handles.
        usernames_csv (str | None): Comma-separated handles (Fire flag form).
        proxy (bool): Route through the free Cloudflare WARP SOCKS5 proxy (via rp)
                      to dodge datacenter-IP soft-blocks. Defaults to False.

    Returns:
        None

    Examples:
        >>> # python scrape_tiktok.py aidramalabs_anime2
        >>> # python scrape_tiktok.py --usernames_csv=a,b,c --proxy
    """
    handles = list(usernames)
    if usernames_csv:
        handles += [h for h in usernames_csv.split(",") if h]
    if not handles:
        raise SystemExit("Usage: python scrape_tiktok.py <username> [<username> ...]")
    for handle in handles:
        scrape_account(handle, proxy=proxy)


if __name__ == "__main__":
    fire.Fire(main)
