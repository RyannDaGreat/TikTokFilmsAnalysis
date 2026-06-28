#!/usr/bin/env python3
# /// script
# dependencies = ["requests", "yt-dlp"]
# ///
"""
TikTok profile video scraper — no browser, no signing.

Extracts all publicly-accessible videos and full stats for a TikTok profile
using only plain HTTP requests + ttwid cookie (obtained from the profile page).

Command: python tiktok_scraper.py <@username>

Routes used:
  1. GET /@username HTML → ttwid cookie
  2. GET /api/user/playlist/ → playlist names + mixIds
  3. GET /api/mix/item_list/ (paginated) → video IDs per playlist
  4. yt-dlp --flat-playlist → all public profile video IDs (incl. standalones)
  5. GET /@username/video/<id> HTML → __UNIVERSAL_DATA_FOR_REHYDRATION__ → full stats

Signing: NOT required. All routes work with just ttwid cookie.
Limitation: TikTok only exposes publicly-visible videos. Private/deleted videos
show as empty cursor slots in mix/item_list — inaccessible without authentication.

Output: profile_videos.json in current directory.
"""

import sys
import json
import re
import time
import subprocess
from urllib.parse import urlencode

import requests

BROWSER_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/125.0.0.0 Safari/537.36"
)
REQUEST_DELAY_SECONDS = 0.4


def get_session_with_cookies(profile_url):
    """
    Query. Fetches the profile page to obtain ttwid + other session cookies.

    Args:
        profile_url (str): Full TikTok profile URL (https://www.tiktok.com/@username)

    Returns:
        requests.Session: Session with ttwid, tt_csrf_token, tt_chain_token cookies set.

    Examples:
        >>> # session = get_session_with_cookies("https://www.tiktok.com/@example")
        >>> # list(session.cookies.keys())
        >>> # ['ttwid', 'tt_csrf_token', 'tt_chain_token']
    """
    session = requests.Session()
    session.headers.update({
        "User-Agent": BROWSER_UA,
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
    })
    resp = session.get(profile_url, timeout=15)
    resp.raise_for_status()
    return session


def get_playlists(session, sec_uid, profile_url):
    """
    Query. Fetches playlist metadata for a TikTok user.
    Uses /api/user/playlist/ — no signing required.

    Args:
        session (requests.Session): Session with cookies.
        sec_uid (str): TikTok user secUid.
        profile_url (str): Profile URL (used as Referer header).

    Returns:
        list[dict]: Each item has keys: id, name, videoCount, cover.

    Examples:
        >>> # playlists = get_playlists(session, SEC_UID, PROFILE_URL)
        >>> # playlists[0]  # {"id": "...", "name": "The Erased Seven", "videoCount": 14}
    """
    params = {
        "aid": "1988",
        "app_name": "tiktok_web",
        "device_platform": "web_pc",
        "secUid": sec_uid,
        "count": "35",
        "cursor": "0",
    }
    url = "https://www.tiktok.com/api/user/playlist/?" + urlencode(params)
    resp = session.get(url, headers={"Referer": profile_url, "Accept": "application/json"}, timeout=15)
    resp.raise_for_status()
    data = resp.json()
    playlists = data.get("playList", [])
    return [
        {
            "id": pl.get("id"),
            "name": pl.get("name"),
            "videoCount": pl.get("videoCount"),
            "cover": pl.get("cover"),
        }
        for pl in playlists
    ]


def get_playlist_video_ids(session, mix_id, profile_url):
    """
    Query. Paginates /api/mix/item_list/ to collect all accessible video IDs for a playlist.
    No signing required. Returns only publicly-accessible items; private/deleted slots are empty.

    Args:
        session (requests.Session): Session with cookies.
        mix_id (str): The playlist mixId.
        profile_url (str): Profile URL (used as Referer header).

    Returns:
        list[str]: Ordered list of accessible video IDs.

    Examples:
        >>> # ids = get_playlist_video_ids(session, "7543930762567895838", PROFILE_URL)
        >>> # len(ids)  # 5 (out of 14 claimed; 9 are private/deleted)
    """
    cursor = 0
    video_ids = []
    while True:
        params = {
            "aid": "1988",
            "app_name": "tiktok_web",
            "device_platform": "web_pc",
            "mixId": mix_id,
            "count": "1",
            "cursor": str(cursor),
        }
        url = "https://www.tiktok.com/api/mix/item_list/?" + urlencode(params)
        resp = session.get(url, headers={"Referer": profile_url, "Accept": "application/json"}, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        items = data.get("itemList", [])
        if items:
            video_ids.append(items[0].get("id"))
        next_cursor = int(data.get("cursor", cursor + 1))
        has_more = data.get("hasMore", False)
        if not has_more:
            break
        cursor = next_cursor
        time.sleep(REQUEST_DELAY_SECONDS)
    return video_ids


def get_all_profile_video_ids_ytdlp(username):
    """
    Query. Uses yt-dlp --flat-playlist to enumerate all public videos on a profile.
    Finds both playlist and standalone videos. Returns same set as the API for unsigned access.

    Args:
        username (str): TikTok username without @ prefix.

    Returns:
        list[str]: Video IDs in profile order (newest first).

    Examples:
        >>> # ids = get_all_profile_video_ids_ytdlp("aidramalabs_anime2")
        >>> # len(ids)  # 6 (for this profile at time of testing)
    """
    result = subprocess.run(
        [
            "yt-dlp",
            "--flat-playlist",
            "--print", "%(id)s",
            "--no-warnings",
            f"https://www.tiktok.com/@{username}",
        ],
        capture_output=True,
        text=True,
        timeout=90,
    )
    ids = [line.strip() for line in result.stdout.strip().split("\n") if line.strip()]
    return ids


def get_video_stats_from_page(session, username, video_id):
    """
    Query. Fetches a single video's HTML page and extracts full stats from
    __UNIVERSAL_DATA_FOR_REHYDRATION__ JSON. No signing required.

    Args:
        session (requests.Session): Session with cookies.
        username (str): TikTok username without @ prefix.
        video_id (str): TikTok video ID.

    Returns:
        dict | None: Video data dict or None if not parseable.
            Keys: id, url, desc, createTime, playCount, diggCount,
                  commentCount, shareCount, collectCount.

    Examples:
        >>> # stats = get_video_stats_from_page(session, "aidramalabs_anime2", "7543937753361173790")
        >>> # stats["playCount"]  # 305900
    """
    vid_url = f"https://www.tiktok.com/@{username}/video/{video_id}"
    resp = session.get(vid_url, timeout=15)
    if resp.status_code != 200:
        return None
    match = re.search(
        r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>',
        resp.text,
        re.DOTALL,
    )
    if not match:
        return None
    try:
        vdata = json.loads(match.group(1))
    except json.JSONDecodeError:
        return None
    scope = vdata.get("__DEFAULT_SCOPE__", {})
    item_struct = scope.get("webapp.video-detail", {}).get("itemInfo", {}).get("itemStruct", {})
    if not item_struct:
        return None
    stats = item_struct.get("stats", {})
    return {
        "id": video_id,
        "url": vid_url,
        "desc": item_struct.get("desc", ""),
        "createTime": item_struct.get("createTime"),
        "playCount": stats.get("playCount"),
        "diggCount": stats.get("diggCount"),
        "commentCount": stats.get("commentCount"),
        "shareCount": stats.get("shareCount"),
        "collectCount": stats.get("collectCount"),
    }


def scrape_profile(username, sec_uid):
    """
    Command. Full pipeline: scrapes all public videos + stats for a TikTok profile.
    Writes results to profile_videos.json.

    Args:
        username (str): TikTok username without @ prefix.
        sec_uid (str): TikTok user secUid (from profile page or prior fetch).

    Returns:
        dict: Structured result with videos list and metadata.

    Examples:
        >>> # result = scrape_profile("aidramalabs_anime2", "MS4wLjAB...")
        >>> # result["total_videos_found"]  # 6
    """
    profile_url = f"https://www.tiktok.com/@{username}"
    print(f"[1/4] Fetching cookies from profile page...")
    session = get_session_with_cookies(profile_url)
    print(f"      Cookies obtained: {list(session.cookies.keys())}")

    print(f"[2/4] Fetching playlists...")
    playlists = get_playlists(session, sec_uid, profile_url)
    print(f"      Found {len(playlists)} playlists:")
    playlist_video_ids = {}
    for pl in playlists:
        print(f"        - {pl['name']} (mixId={pl['id']}, videoCount={pl['videoCount']})")
        if pl.get("videoCount", 0) > 0:
            ids = get_playlist_video_ids(session, pl["id"], profile_url)
            playlist_video_ids[pl["id"]] = {"name": pl["name"], "ids": ids}
            print(f"          Accessible: {len(ids)}/{pl['videoCount']} videos")
            time.sleep(REQUEST_DELAY_SECONDS)

    # Build reverse lookup: video_id -> playlist name
    id_to_playlist = {}
    for mix_id, info in playlist_video_ids.items():
        for vid_id in info["ids"]:
            id_to_playlist[vid_id] = info["name"]

    print(f"[3/4] Getting all public video IDs via yt-dlp...")
    all_ids = get_all_profile_video_ids_ytdlp(username)
    print(f"      Found {len(all_ids)} total public videos")

    # Merge: add any playlist-only IDs not in yt-dlp list
    for mix_info in playlist_video_ids.values():
        for vid_id in mix_info["ids"]:
            if vid_id not in all_ids:
                all_ids.append(vid_id)

    print(f"[4/4] Fetching full stats from {len(all_ids)} video pages...")
    videos = []
    for i, vid_id in enumerate(all_ids, 1):
        print(f"      [{i}/{len(all_ids)}] {vid_id}...", end=" ", flush=True)
        stats = get_video_stats_from_page(session, username, vid_id)
        if stats:
            stats["playlist"] = id_to_playlist.get(vid_id)
            videos.append(stats)
            print(f"plays={stats['playCount']} likes={stats['diggCount']}")
        else:
            print("FAILED (no rehydration data)")
        time.sleep(REQUEST_DELAY_SECONDS)

    result = {
        "target_user": username,
        "profile_url": profile_url,
        "sec_uid": sec_uid,
        "total_playlists": len(playlists),
        "total_videos_found": len(videos),
        "playlists": [
            {
                "name": pl["name"],
                "id": pl["id"],
                "claimed_video_count": pl["videoCount"],
                "accessible_video_count": len(playlist_video_ids.get(pl["id"], {}).get("ids", [])),
            }
            for pl in playlists
        ],
        "videos": videos,
    }
    return result


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(f"Usage: {sys.argv[0]} <username> <secUid>")
        print(f"Example: {sys.argv[0]} aidramalabs_anime2 MS4wLjABAAAA...")
        sys.exit(1)

    username = sys.argv[1].lstrip("@")
    sec_uid = sys.argv[2]

    result = scrape_profile(username, sec_uid)

    out_path = "profile_videos.json"
    with open(out_path, "w") as f:
        json.dump(result, f, indent=2, default=str)

    print(f"\nDone. {result['total_videos_found']} videos saved to {out_path}")
    print("\nSummary:")
    for v in result["videos"]:
        print(f"  [{v['id']}] ({v['playlist'] or 'standalone'}) plays={v['playCount']} likes={v['diggCount']} comments={v['commentCount']} shares={v['shareCount']}")
        print(f"    {v['desc'][:80]}")
