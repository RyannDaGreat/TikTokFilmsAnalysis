# Concerns — Historical Record (append-only)

## 2026-06-27 — Origin: scraping @aidramalabs_anime2

### Initial attempts & failures
- **WebFetch**: returns only "TikTok - Make Your Day" title — TikTok is JS-rendered, WebFetch can't see content. FAILED.
- **Plain curl of profile HTML**: SUCCESS for profile-level data. The `__UNIVERSAL_DATA_FOR_REHYDRATION__` script blob contains followers/likes/videoCount/bio/secUid. But `itemList` (videos) is EMPTY — TikTok loads videos via a separate API call.
- **Headless Chrome (puppeteer-core, then +stealth)**: profile renders fine, but `/api/post/item_list/` responds with NO itemList (empty body). This is bot detection. Initial dead end that triggered the frenzy.

### The 10-agent frenzy (headless-only, per user's machine-in-use constraint)
User constraints learned the hard way (rejected several launches): **HEADLESS ONLY, never open visible windows** (saved to memory), and **all agents must be sonnet**, run in background.

Results — all converged on the same ground truth:
- **6 publicly accessible videos** for the test account (5 in playlist "The Erased Seven" + 1 standalone), 1,691,000 total views.
- Playlist claims 14 posts; 9 are deleted/unpublished/follower-only — unreachable by anyone not logged in as a follower. NOT a scraping gap (proven 4 independent ways).

Per-agent:
1. yt-dlp `--flat-playlist -J`: WORKS, all feed videos + stats, no auth, auto-paginates. Built-in *collection* extractor broken.
2. yt-dlp scale: ~20 vid/s, no cap to 600 videos, no 429s, 3 concurrent processes fine. Missing only share_count (web feed never returns it).
3. TikTokApi (Playwright headless): 5 playlist via mix; `user.videos()` (post_list) blocked.
4. puppeteer-extra stealth: 5 playlist via in-page fetch; post_list empty even with persistent profile.
5. Playwright stealth: 5 playlist; post_list HTTP 400, `botType:"others"` set at IP/fingerprint level.
6. **Direct signing — the decisive finding**: X-Bogus/X-Gnarly signers ARE correct (got statusCode:0 once). The block on `/api/post/item_list/` is **Akamai `tt-ticket-guard` IP-reputation at the CDN edge** (`Content-Length:0` for low-rep IPs), NOT signing. Bypass = residential proxy / better egress IP. `mix/item_list` is NOT ticket-guarded → always works.
7. Mix enumeration: clean 2-call flow `/api/user/playlist/` → `/api/mix/item_list/`; cursor is an episode index, public accts get all in one `cursor=0&count=50` call.
8. Evil0ctal/Douyin_TikTok_Download_API: pure-Python X-Bogus, no browser; mix endpoint returned 5 episodes w/ full stats. Best free self-host (must refresh its config.yaml cookie periodically).
9. Managed APIs: all need signup (no free demo key). Scale options: Apify apidojo ~$0.30/1k results, TikHub ~$0.001/req, ScrapeCreators 1000 free credits.
10. **No-browser hybrid — THE WINNER**: ttwid cookie + playlist/mix API + yt-dlp ID discovery + per-video-page rehydration. Only method to capture all 6 (incl. standalone) with full stats, zero browser. Hardened into `scrape_tiktok.py`.

Dead ends: mobile app API (needs native X-Argus signer via libsscronet.so — not feasible pure-HTTP). `/api/post/item_list/` (ticket-guarded on every browser approach).

### Scaling research
- TikTok blocks by multi-signal fraud scoring (IP rep + TLS/JA3 + device fingerprint + cookies + timing), not a fixed per-IP counter. Datacenter IPs die fast; a warm residential IP is safe ~100-200 fetches before rotating. A 429 = quarantine that identity immediately.
- Residential rotating proxies mandatory at scale (~$1.75-$5.88/GB). JSON path ~$0.35-1.00/1000 profiles; headless path 5-10× more.
- Architecture: Redis queue → workers each pinned to ONE identity bundle {sticky residential IP + cookie jar + fingerprint + signer}; rotate bundle as a unit; exponential backoff + jitter; ~<$2/day for 1000 profiles on JSON path.

### Housekeeping
- Stray Node signer server (carcabot/tiktok-signature) left running on port 8765 by agent 6 — killed.
- WIP root scratch files (scratchpad.py/.js, .claude_tiktok_*.{html,png,json}) removed.

### The "proxy thingy" (user pointer)
rp's `download_youtube_video(proxy=True)` → `_ensure_warp_proxy_running()` (r.py:56909): idempotent free Cloudflare WARP SOCKS5 proxy at `socks5h://127.0.0.1:49876` to dodge datacenter "are you a bot" blocks. Wired into scrape_tiktok.py as opt-in `--proxy`. CAVEAT: auto-install Linux-only; one shared egress (not rotation). Directly addresses the Akamai IP-reputation wall from agent 6. Proxy path labeled `untested` on macOS.

## 2026-06-30 — Top-200 dataset + catalog report built
- Discovery frenzy (10 agents) -> 298 raw -> 206 unique -> top 200 (drama_accounts.json).
- Scrape: switched to scrape_account_fast (yt-dlp --flat-playlist -J = all videos+stats+thumbs in ONE call; per-video-page path was O(videos), fatal for reelshort=6928 vids). 170/200 scraped; 30 platform sub-accounts have IP-ticket-guard-blocked feeds + no public mix -> 0 videos (kept via discovery+deepdive). Bug fixed: yt-dlp prints literal `null` for blocked/empty feeds -> json.loads None -> .get crash; now guarded + falls back to mix/item_list (full stats, not ticket-guarded).
- Deep-dive batch swarm: FIRST attempt failed — prompt header "BATCH SWARM AGENT" made each agent self-spawn ~5 sub-agents -> ~100 concurrent -> server rate-limit cascade + session limit. FIX: "single researcher, do NOT use Agent tool", run in waves of 5. 200/200 deep-dive coverage achieved.
- Revenue model: est TikTok Creator-Rewards payout = qualified_views(>=60s) * RPM/1000 (default $0.50/1k, adjustable). Funnel accounts (platform_app/broadcaster) flagged — real revenue is app IAP, not this.
- Deliverables: dataset/catalog.json (160M, full per-episode), catalog.json.gz (26M, committed), report/index.html (sortable/drill-down/RPM-slider catalog), registered with Report Catalog as vertical_drama_200 (port 49889). Catalog GitHub push needs user's git auth.
- Totals: 200 accounts, 83.9B episode views, ~$19.7M est TikTok payout @ $0.50 RPM.
