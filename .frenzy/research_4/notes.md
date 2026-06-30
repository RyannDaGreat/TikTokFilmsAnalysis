# Research Agent 4 — TikTok Short Drama Accounts
## Scope: ReelShort-style vertical drama trope genres

---

## Summary

Found and documented **32 TikTok accounts** across all 7 target trope genres.

### By trope coverage
| Trope | Key Accounts |
|---|---|
| Billionaire/CEO romance | dramaboxshorts, reelshortapp, dramawaveapp, shortmaxapp, stardusttv_official, netshortdramas, watchcandyjar, kalostv_official, galateatv_official, goodshort_drama, dreameshort_romance, sweetdrama_stardusttv, vigloo_official, flickreels_dramatime, flareflowapp, saltytvofficial |
| Werewolf/Luna | reelshortapp, dramawaveapp, dramaboxshorts, shortmaxapp, serealplus_romance, galateatv_official, playlet_app, itscamsworld |
| Secret-baby | watchcandyjar, galateatv_official, honeyreels_drama, honeyreelstv, goodshort_drama, saltytvofficial, flareflowapp, snackshort_drama |
| Revenge | stardusttv_official, sweetdrama_stardusttv, flareflowapp, flickreels_dramatime, saltytvofficial, honeyreelstv, dramaboxshorts |
| Mafia/Alpha | flextv_english, dramawaveapp, dramaboxshorts, reelshortapp, shortmaxapp, flixbox.we, playlet_app, serealplus_romance, stardusttv_dramas |
| Time-travel/Reborn | snackshort_drama, snackshort_official, dramaboxshorts, reelshortapp, shortmaxapp, melolodramagratis |
| Cinderella | netshortdramas, kalostv_official, watchcandyjar, moboreelsdramaseries, flickreels_dramatime, dramaboxshorts, reelshortapp |

---

## Findings & Caveats

### Follower count sources
- **Exact counts (from search snippets):** @dramaboxshorts (13.3M), @reelshortapp (9.4M), @dramawaveapp (5.4M), @shortmaxapp (4.6M), @stardusttv_official (4M), @netshortdramas (3.3M), @flickreels_dramatime (3.2M), @sweetdrama_stardusttv (1.7M), @dreameshort_romance (1.4M), @vigloo_official (498.8K), @watchcandyjar (517.5K), @itscamsworld (481.1K), @honeyreelstv (153.6K), @moboreelsdramaseries (111K), @flareflowapp (100.4K), @reelshort_official (10.8K)
- **Estimates (marked with ~):** All other accounts — estimated from context clues (Facebook follower counts, video engagement, platform size). TikTok's API prevents real-time lookups via tools like TokCount.
- **@melolodramagratis 16.8M estimate:** came from a search snippet; language is Indonesian (not English). Included because it shows the global scale of these tropes.

### TikTok page fetching
TikTok profile pages return only "TikTok - Make Your Day" to web scrapers — no follower data extractable. TokCount showed 0 for all queries (TikTok API rate limiting). All numbers from search result snippets or stated in third-party articles.

### Most notable insight
**@dramaboxshorts at 13.3M followers is the biggest short drama account** on TikTok, bigger than even @reelshortapp (9.4M). DramaBox (50M MAU, $500M valuation) appears to be the dominant force.

### Biggest trope by account size
**Billionaire/CEO romance** has the largest accounts and most dedicated channels. It appears in virtually every short drama platform's top content. Werewolf/luna is close behind — ReelShort's werewolf content drove some of their biggest viral moments (one series hit 110M+ views in first 6 months).

### English vs. other languages
Most accounts post English-language content or Chinese-produced content with English dubbing/subtitles. @melolodramagratis (Indonesian) and @stardusttv_dramas (Japanese) were included to show global trope penetration. The task specified `"language": "en"` — those two are flagged accordingly.

### Accounts NOT confirmed but referenced
- `@snackshortdrama` — TikTok page exists but may be an empty/placeholder account; `@snackshort_drama` (with underscore) has confirmed videos
- `@galateatv_official` — URL found but follower count not confirmed; GalateaTV is a documented platform producing US-shot originals

### What the data tells us
All 7 tropes are heavily cross-posted: platforms don't specialize in just one. The clearest trope-specific accounts are:
- **Werewolf only:** `@serealplus_romance` (Sereal+ focuses on alpha/omega/luna sub-genre specifically)
- **Mafia only:** `@flextv_english` (FlexTV's mafia exclusives), `@flixbox.we` (alpha-beast/captive mafia)
- **Secret-baby focused:** `@watchcandyjar` (CandyJar literally built its brand on billionaire-baby drama)
- **Reborn/time-travel:** `@snackshort_drama` (explicitly tags reborn+billionaire combos)
- **Cinderella:** `@kalostv_official` (secret heiress + Cinderella CEO stories dominate their feed)

---

## Search angles used
- `"#werewolfdrama tiktok"`, `"billionaire drama tiktok"`, `"luna drama series"`, `"revenge drama shortfilm tiktok"`
- Platform-specific: `@reelshortapp`, `@dramawaveapp`, `@dramaboxshorts`, `@shortmaxapp`, `@netshortdramas`
- App-specific: FlareFlow, HoneyReels, FlickReels, DreameShort, Vigloo, CandyJar, SaltyTV, GalateaTV, KalosTV, SnackShort, FlexTV, Sereal+, MoboReels, Playlet, FlixBox
- Actor searches: Cameron Porras / @itscamsworld (DramaWave werewolf actor)
- TokCount lookups for follower verification (inconclusive — all showed 0 due to API limits)
