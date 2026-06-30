# Deepdive 9 — Research Notes

Batch swarm deep-dive on 10 TikTok short-form-drama accounts. Researched via 5 parallel sub-agents (one per pair), web search + source fetching. All 10 produced solid profiles.

## Headline taxonomy

The 10 accounts split cleanly into three business models:

| Type | Accounts | Notes |
|---|---|---|
| **Platform/app official channels** | vigloo_official, snackshort_official, joyreels, altatvapp | Promotional TikTok arms of freemium pay-per-episode micro-drama apps. All but Vigloo are Chinese-origin. |
| **Solo human creators** | itscamsworld, heyfreesamples, raeganlynchh, markellyfc, dalceneya | Individual people; live-action; creator-economy monetization. |
| **Studio** | tbonmnl | Filipino human-acted short-film studio with sub-brands. |

## Per-account highlights

### vigloo_official — Vigloo (HIGH confidence) — STANDOUT
- Owned by **SpoonLabs** (Seoul), founded by Neil Choi, launched July 2024.
- **$86M equity investment from Krafton** (gaming giant, PUBG) Sept 2024 — the most heavily capitalized entity in this batch.
- ~200 original vertical dramas in 2025 (300+ titles total). Content team = Disney + CJ ENM veterans.
- Genuine **AI pioneer**: first fully AI-visualized vertical originals in Korea (Met a Savior in Hell, Seoul: 2053, Sept 2025); "racing drama in 6 weeks with AI" (June 2026). Hence `is_ai_generated: partial`.
- Freemium (subs + IAP); US ~50% of revenue; #3 free entertainment iOS app in Korea (Jan 2026).

### itscamsworld — Cameron Porras (MEDIUM)
- Solo US actor; male lead (Caleb Hawthorne) in **DramaWave's** hit werewolf-romance "Marked By My Alpha Stepbrother" (#1 on platform).
- Account is a personal/actor brand, NOT a company. The *platform* DramaWave is owned by Chinese **Kunlun Tech** (via Inkeverse/Inke), ~10M+ MAU, ~$120–240M ARR 2025.
- Caveat: exact DramaWave corporate subsidiary chain ambiguous; left stock_ticker null. Porras's personal bio thin.

### snackshort_official — SnackShort (MEDIUM)
- Chinese-origin live-action micro-drama app. App Store dev of record: **Nanjing Menglu Culture Media Co., Ltd.**; originals produced by **Kujiang Network Technology PTE. LTD.** (Singapore); Windows build co-published by Miracle Games Inc.
- Freemium coin-unlock + VIP ($9.99–$39.99). Not AI. Corporate funding/team/revenue not disclosed.

### heyfreesamples — Rachel Samples (HIGH)
- LA comedian/director/host; fully independent, self-funded. Went full-time summer 2023 (former ad-agency creative director).
- Writes/directs/edits ensemble sketch comedy ("Women," "The Parents," "Hey Cool Car"). Recurring cast incl. partner Ali Saarela, Aliki, Emma Pope.
- Monetizes via branded sketch deals, affiliate, platform bonuses. Not AI.

### raeganlynchh — Raegan Lynch (HIGH) — STANDOUT (trend exemplar)
- Solo US creator (b. 1997, Philadelphia), relocated to UK. Cinematic serialized "Day X of starting over my whole entire life" web series.
- **Cited by TechCrunch (May 7, 2025)** as the lead example of the "web series is back, now as TikToks" trend. Not AI.
- Monetization not disclosed — left unknown rather than guessing.

### joyreels — JoyReels (MEDIUM)
- Freemium micro-drama app. Dev of record: **UREELS PTE. LTD.** (Singapore, inc. 2023; "© 2026 JoyReels Inc."). Affiliated with **URead Global Pte. Ltd.** (Singapore webnovel publisher, director Cai Hongjie).
- Coin-unlock + weekly VIP; ~2.5M+ downloads, 4.5 stars, many billing-complaint reviews. Chinese parent strongly implied but not conclusively named.

### markellyfc — Markelly Oliveira Fã clube (HIGH) — STANDOUT (regional pioneer)
- @markellyfc is a **fan-club** account; the real creator is **Markelly Oliveira** (@markellyoliveiraa), pioneer Brazilian "novelinhas" creator.
- Best known on **Kwai** (not TikTok-native), nicknamed "Rainha do Kwai" / "Fernanda Montenegro do Kwai." Former Domingão do Faustão dancer. Won Best Actress at Prêmio Kwai.
- Writes/directs/edits/stars herself; partial scripts/financing from **agência Renoir**. Has a pt.wikipedia page. Not AI.

### altatvapp — AltaTV (MEDIUM) — interesting AI angle
- English-language Chinese-backed micro-drama app. Operated by **Alta Talent Inc. (DBA MFLIX)**, Pleasanton CA — a US front for **Hangzhou Melot Star Technology Group** (米络星, operator of KK Live).
- Concrete Melot link: Android package `com.melotmobile.kkshort`, support email `@melot.cn`. Also branded **"StarlitShorts."** CEO listed: Qiong Liu.
- Sister product **MFLIX (mflix.ai)** is a generative-AI short-drama creation tool → `is_ai_generated: partial`. Freemium coins + VIP. 18+ rated.

### tbonmnl — TBON Manila (MEDIUM)
- TikTok face of **TBON / "The BillOut Night" (TBONX)**, a Manila-based human-acted Tagalog short-drama studio. Not AI.
- Sub-brands: TBON Extended, Teens, Cinematik (Sine Matik), Production. Crew: EP Mike Nerpiol, director Nathaniel Franz.
- tbonx.com had SSL cert errors (couldn't fetch) → corporate structure/founding/funding unknown.

### dalceneya — Dalceneya (MEDIUM)
- Solo Brooklyn creator (b. 2001). Breakout: **"The Mean Nurse"** serialized POV hospital/nursing-school skit series.
- Featured by **Girls United (Essence)** as a leading social-media mini-series. Human-acted, not AI. Creator-economy monetization, specifics not public.

## AI-generation breakdown
- **partial**: vigloo_official (real AI originals), altatvapp (AI sister tool MFLIX)
- **no**: all 8 others (live-action human content)

## Cross-cutting observations
- **Chinese capital dominates the platform/app tier**: SnackShort (Nanjing Menglu/Kujiang), JoyReels (UREELS/URead), AltaTV (Melot), and DramaWave behind Cameron Porras (Kunlun Tech) are all Chinese-origin. Vigloo is the lone non-Chinese platform (Korean, Krafton-backed).
- **Singapore as the offshore-registration layer**: Kujiang (SnackShort) and UREELS/URead (JoyReels) both register in Singapore — a common structure for Chinese short-drama firms going overseas.
- **Solo creators are organic & human**: every individual-creator account is live-action, self-produced, creator-economy-monetized. The "drama" is narrative/comedic, not the billionaire-CEO app trope.
- **Regional pioneers**: Markelly (Brazil/Kwai novelinhas), TBON (Philippines/Tagalog), Raegan Lynch (Anglo "TikTok web series" trend) each anchor a distinct regional/format movement.

## Data gaps / low-confidence items (NOT fabricated)
- DramaWave's exact corporate subsidiary under Kunlun Tech — left stock_ticker null.
- JoyReels' definitive Chinese parent — implied, not named.
- AltaTV possible HK-listed affiliate (MELCOLOT, 8198.HK) — unconfirmed, ticker null.
- TBONX company details — site unreachable (SSL).
- Founding years, team sizes, and revenue figures for most app/studio entities — not publicly disclosed.
- Raegan Lynch monetization specifics — none disclosed.
