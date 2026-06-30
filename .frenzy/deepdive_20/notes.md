# Deepdive 20 — Research Notes

## Batch Overview

All 10 accounts in this chunk are **small-to-mid TikTok solo creators** in the anime/manhwa recap and analysis niche (English and Thai). None have Wikipedia pages, Crunchbase entries, or LinkedIn profiles. None are companies or studios. Follower counts are generally unavailable via web search because TikTok profiles require JavaScript to render, and most third-party stat-tracker sites block WebFetch (403/404). Stats sourced from Google search snippet metadata where available.

---

## Data Quality by Account

| Username | Confidence | Key Finding |
|---|---|---|
| cozywulfe | medium | Instagram confirmed (@cozywulfereading, ~1.7K followers); TikTok count unknown |
| mumupia702 | low | Thai-language creator; minimal English-language web presence |
| aniclimax0 | medium | Original account (Aug 2023); newer @aniclimax_ has 81.3K followers confirmed via Google snippet |
| akielrunesx2 | medium | Videos hit 146K-150K likes; no total follower count found; very active through June 2026 |
| yahello | low | YouTube channel confirmed (youtube.com/@Yahello); no sub/follower counts; mentioned in community rec lists |
| animestorie001 | low | Zero meaningful web results; likely very small or new account |
| renrantsx | high | 273.6K-280K TikTok followers (confirmed via Google snippet + Instagram bio); 32.4M likes; has merch + biz email |
| kitotok2 | high | 157.2K followers, 12.7M likes (Google snippet); YouTube as "Kito Senpai" confirmed |
| marcustalksanime | medium | Display name "MarcusYellsAnime"; older account @marcusyellsanime (75.2K followers confirmed); X @hottakesanime; "Worst Take Podcast" |
| zanethecane | low | Account exists with ORV/SL content; "zanethecane660" found with 23.7K followers (may/may not be same person) |

---

## Key Research Blockers

1. **TikTok JavaScript requirement** — All direct TikTok profile pages return only "TikTok - Make Your Day" header via WebFetch. No follower/bio data extractable.
2. **Tracker site blocks** — SocialBlade, HypeAuditor, viralyft all return 403. NextCounts returns 404 for these usernames.
3. **tokcount.com** — Returns 0 for all stats (JavaScript-rendered, not extractable via WebFetch).
4. **Small account problem** — For cozywulfe, mumupia702, yahello, animestorie001, and zanethecane: accounts are small enough that they don't appear in any influencer databases or ranked lists.

---

## Notable Patterns

### AI-Generated Content Risk
- **@aniclimax0 / @aniclimax_**: The serialized fictional story format ("bullied orphan → SS-rank sniper at 16 dates master") is almost certainly AI-generated. This is a well-known format in the TikTok anime niche where AI writes fictional "manhwa-style" protagonist arcs and AI voiceover narrates them. Marked `partial` but likely `yes`.
- **@animestorie001**: The description "viral content journey" is consistent with AI-generated story content, but no content could be verified.
- **@akielrunesx2**: Content is human-curated actual manhwa recommendations (covers real titles like Aching, Ankle Breaker) — not AI-generated stories.

### Multi-Account Creators
- **aniclimax**: @aniclimax0 (older, Aug 2023) and @aniclimax_ (newer, Dec 2023, 81.3K followers) — same creator, two accounts. The input specifies @aniclimax0.
- **Marcus**: @marcustalksanime (current/primary, display name "MarcusYellsAnime") and @marcusyellsanime (older account, 75.2K followers confirmed). Both have same email domain in bio. X handle @hottakesanime and "Worst Take Podcast" tie both together.
- **zanethecane/zanethecane660**: Unclear if same person. The "660" suffix is suspicious — might be a different creator who happened to use a similar handle.

### Standout Accounts

**Strongest data (high confidence, large following):**
1. **renrantsx** — ~273K-280K followers, merchandise operation, confirmed business email, Instagram cross-presence. The most professionally operated account in this batch.
2. **kitotok2** — 157.2K followers, 12.7M likes, dual TikTok+YouTube platform.

**Most notable for engagement:**
3. **akielrunesx2** — No confirmed follower count, but individual videos hitting 146K-150K likes is exceptional and suggests viral-level reach. Very active through June 2026.

**Most obscure / minimal presence:**
4. **animestorie001** — Zero indexed web presence beyond TikTok platform pages.
5. **mumupia702** — Thai-language only; no English-language indexing.

---

## Sources Overview

All research conducted via WebSearch (Google) and WebFetch. Primary sources:
- Direct TikTok profile and video URLs (for confirming account existence and content)
- Google search snippet metadata (for follower counts where TikTok renders into snippets)
- Instagram cross-links (cozywulfe, renrantsx)
- YouTube cross-links (kitotok2 as "Kito Senpai", yahello as youtube.com/@Yahello)
- X/Twitter cross-link (marcustalksanime as @hottakesanime)
- TikTok discover/community pages (for renrantsx, yahello community mentions)

---

## Confidence Summary

- **High** (2/10): renrantsx, kitotok2
- **Medium** (4/10): cozywulfe, aniclimax0, akielrunesx2, marcustalksanime
- **Low** (4/10): mumupia702, yahello, animestorie001, zanethecane
