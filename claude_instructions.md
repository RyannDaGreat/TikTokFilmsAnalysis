# Manifest — TikTok Short-Form Vertical Drama Scraper & Dataset

## Project intent (theory of mind: assume zero prior context)

**Problem.** We want, for any public TikTok creator, a complete machine-readable record of
their public content: profile-level stats (followers, total likes, video count) plus every
publicly visible video ("episode") with its url, caption, upload date, and per-video stats
(views, likes, comments, shares, saves). TikTok does not offer this freely; its web app hides
the data behind a JS-rendered page and a bot-walled feed API.

**Goal of this dump.** (1) A portable, no-browser, no-login scraper that turns a username into
that JSON, and (2) a large dataset built with it: the top ~200 short-form vertical-drama TikTok
accounts, each fully scraped, merged into one giant JSON.

**Why "short-form vertical drama".** A booming TikTok genre: serialized, vertical, 1-3 minute
"episodes" (often AI-generated or micro-budget live action), organized into playlists/series
(e.g. the test account @aidramalabs_anime2's "The Erased Seven"). These creators are the dataset
target.

## Glossary
- **Dump** — this self-contained, portable project folder under `~/CleanCode/Dumps/`. Must never depend on its absolute path.
- **Episode** — one TikTok video, usually part of a serialized drama playlist. The user calls videos "episodes".
- **Playlist / mix** — TikTok's series grouping. API calls it a "mix" (`mixId`). The endpoint `/api/mix/item_list/` lists a mix's videos.
- **Rehydration JSON** — the `__UNIVERSAL_DATA_FOR_REHYDRATION__` `<script>` blob TikTok embeds in every page's HTML; contains full profile and (on a video page) per-video stats.
- **ttwid** — a TikTok web cookie issued on any plain GET of a profile page; sufficient auth for the playlist/mix/video-page routes (no signing needed).
- **Signing (X-Bogus / a_bogus / X-Gnarly)** — TikTok's web request signatures. NOT needed for the routes we use.
- **ticket-guard** — Akamai CDN edge IP-reputation gate that empties `/api/post/item_list/` for low-reputation IPs. The real reason the main feed is blocked (not signing).
- **WARP** — Cloudflare's free SOCKS5 proxy (`warp-cli`); swaps egress IP to dodge datacenter soft-blocks. Exposed via rp's `download_youtube_video(proxy=True)` / `_ensure_warp_proxy_running()`.
- **Frenzy** — launching N parallel subagents on diversified angles (per global CLAUDE.md).

## The scraper: scrape_tiktok.py

Single-file, PEP 723 inline deps (`requests`, `yt-dlp`, `fire`, `pysocks`, `rp`). Pure functional
helpers + thin command glue. Every function CQS-labeled and doctested.

**Usage**
```
python scrape_tiktok.py aidramalabs_anime2                 # one account -> tiktok_<user>.json
python scrape_tiktok.py user_a user_b user_c               # many accounts
python scrape_tiktok.py --usernames_csv=a,b,c --proxy      # via flag + WARP proxy
```

**Pipeline (the winning "no-browser hybrid", discovered by a 10-agent frenzy)**
1. `GET /@username` HTML → parse rehydration → ttwid cookie + secUid + profile stats.
2. `GET /api/user/playlist/?secUid=…` → playlists (name, mixId, claimed count). No signing.
3. `GET /api/mix/item_list/?mixId=…` (paged) → playlist ("episode") video IDs. No signing, not ticket-guarded.
4. `yt-dlp --flat-playlist @username` → ALL public video IDs incl. standalones (substitutes for the bot-walled `/api/post/item_list`).
5. `GET /@username/video/<id>` HTML → rehydration → full per-video stats incl. shareCount.

**Output schema** (`tiktok_<username>.json`): `{scraped_at_utc, profile{…}, playlists[…], videos_public_count, videos[{id,url,caption,playlist,upload_date,createTime,views,likes,comments,shares,saves}]}`.

## Key constraints / lessons (see concerns.md for full history)
- Only **publicly visible** videos are reachable. Deleted / unpublished / follower-only posts appear as empty mix-cursor slots and are invisible to anyone not logged in as a follower. (Test account: 14 playlist posts claimed, 6 public.)
- The main-feed block is **IP reputation (Akamai ticket-guard)**, NOT signing — proven by agent 6. Fix = better egress IP. `--proxy` (free Cloudflare WARP via rp) is the free lever; rotating residential proxies are the scale answer.
- `share_count` is absent from yt-dlp's flat feed; we get it from the per-video page (step 5).
- yt-dlp's built-in TikTok *collection* extractor is broken (2026-06); we call `/api/mix/item_list/` directly instead.

## Portability / WOM
- **Portable.** Pure Python, pip-installable deps. No hardcoded absolute paths. `yt-dlp` binary detected on PATH.
- **Platform boundary:** the `--proxy` (WARP) path auto-installs only on Linux (Debian/Ubuntu); on macOS it needs `warp-cli` already present. Core scraping is cross-platform.
- A fresh machine needs: `pip install requests yt-dlp fire pysocks rp` (or run via `uv run scrape_tiktok.py`).

## Dataset build (Phase 2-3)
- Phase 2: research frenzy compiles `drama_accounts.json` — top ~200 short-form vertical-drama TikTok usernames.
- Phase 3: run `scrape_tiktok.py` over all 200, merge per-account JSONs into `dramas_top200.json`.
- Risk: scraping 200 accounts may trip IP soft-blocks; mitigate with pacing + `--proxy`/residential proxies. Log any accounts that fail (no silent drops).

## File structure
- `scrape_tiktok.py` — the scraper (the project's core).
- `tiktok_aidramalabs_anime2.json` — verified sample output.
- `drama_accounts.json` — (Phase 2) the top-200 username list + metadata.
- `dramas_top200.json` — (Phase 3) the giant merged dataset.
- `.frenzy/scratchpad_10/` — origin of the winning approach (kept for reference).
- `claude_instructions.md` (this), `concerns.md` (history), `.claude_todo.md` (task tracking).

## Success criteria
- Scraper returns every public video + all stats for any public account (✓ verified on test account).
- Top-200 dataset assembled with per-creator stats + per-episode stats, failures logged not hidden.

## Backburner
- Add residential-proxy rotation + worker pool for true high-volume scaling.
- Optional: managed-API fallback (Apify apidojo ~$0.30/1k, TikHub ~$0.001/req) when self-host route breaks.
- Optional: also download episode mp4s via rp.download_tiktok_video for archival.
