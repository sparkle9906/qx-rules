# qx-rules

Personal Quantumult X remote filter rules hosted on GitHub and delivered via jsDelivr CDN.

## Usage

Replace `<Filename>.list` with any file under `QuantumultX/`:

```ini
[filter_remote]
https://cdn.jsdelivr.net/gh/sparkle9906/qx-rules@main/QuantumultX/<Filename>.list, tag=<Tag>, force-policy=<Policy>, update-interval=86400, opt-parser=false, enabled=true
```

## Structure

- `QuantumultX/Rewrite/Siri.snippet` — Self-hosted Quantumult X rewrite snippet mirrored from `NSRingo/Siri` `v4.2.7` (Apache-2.0, bundle under `QuantumultX/Rewrite/Siri/`), served via jsDelivr CDN.
- `QuantumultX/Rewrite/WeatherKit.snippet` — Self-hosted Quantumult X rewrite snippet mirrored from `NSRingo/WeatherKit` `v3.3.2` (Apache-2.0, bundles under `QuantumultX/Rewrite/WeatherKit/`), served entirely via jsDelivr CDN with recommended zero-BoxJs defaults.
  - Remember to also add `host, weather-analytics-events.apple.com, reject`, `host-suffix, tthr.apple.com, reject`, and `host, tether.edge.apple, reject` to local `[filter_local]` (Quantumult X does not auto-load `#[filter_local]` from remote rewrite snippets).
- `QuantumultX/` — 32 standalone `.list` files matching Quantumult X filter syntax (`host`, `host-suffix`, `host-keyword`, `host-wildcard`, `user-agent`, `ip-cidr`, `ip6-cidr`, `ip-asn`).
  - AdBlock / Reject (enabled by default, consolidates and replaces legacy `Hijacking`/`Privacy`/`Advertising`): `AdBlock` (185 precise zero-false-positive rules, no stale `/32` IPs or overbroad keywords)
  - AI: `AppleIntelligence`, `OpenAI`, `Claude`, `Cursor`, `GoogleAI`, `Grok`, `Ai_other`, `MetaAI` (standalone so Meta AI can follow the Meta residential IP policy)
  - Streaming & Media: `Bilibili`, `Netflix`, `TikTok`, `Youtube`, `Pornhub`, `FANZA`
  - Social & Meta Ecosystem: `Facebook`, `Line`, `Whatsapp`, `Telegram`, `Instagram` (includes Threads), `Twitter`
  - Regional & K-pop: `Korea` (Weverse, Bubble/DearU, Lysn, Fromm, b.stage, Mnet Plus, Melon, Naver, Kakao, Coupang, Korean communities, plus `kr` TLD fallback)
  - Tech Giants & General: `Apple_cn`, `Apple`, `Microsoft_cn`, `Microsoft`, `Google`, `Other` (consolidates `PrimeVideo`, `Spotify`, `Disney`, `Abema`, `BBC`, `HBO`, `Twitch`, `Discord`, `Steam`, `Paypal`, `PikPak`, `Linkedin`, `Reddit`, plus dev domains)
  - Standalone China Apps: `Xiaohongshu`, `Douyin`, `WeChat`
  - China Direct: `China` (includes custom direct additions and merged `Direct` rules)

## Changelog

### Added Korea / K-pop Rule List
- Added `QuantumultX/Korea.list` (`155` rules) covering Weverse/HYBE/Naver Cloud (`ntruss.com`, `ncloud.com`, `vlive.tv`, `phoning.co`), Bubble/DearU/Lysn, K-pop agencies/voting/stores, Korean music/streaming (incl. Coupang Play), Naver, Kakao/Daum, Korean communities, Coupang/daily apps/airlines, Kakao/Naver ASNs (`10158`, `23576`, `38099`), `host-suffix, kr`, and `geoip, kr`. Default policy: `Korea` → `🇰🇷 韩国节点`.

### Consolidated Modern AdBlock List (3 → 1)
- Replaced legacy disabled `Hijacking.list` (228), `Privacy.list` (20), and `Advertising.list` (334) — which contained 199 stale `/32` cloud IPs and 196 overbroad `host-keyword` rules — with a single curated `AdBlock.list` (`185` precise `host-suffix` / `host-wildcard` rules covering CN splash/feed ad SDKs, overseas ad/attribution networks, and JP/APAC web ad networks).
- Removed 13 overlapping pure-ad entries from `Google.list` (8), `China.list` (4), and `Twitter.list` (1) for `0` cross-file duplicates across all 31 lists (`1,796` total rules).
- Verified against 12.5h live logs (`1,198` unique hosts): blocks `81` pure ad/tracking hosts (`382` requests) with `0` false positives on login, push, payment, AI, Meta, or WeatherKit traffic.

### Tier C China.list Pruning (Backed by Loyalsoldier GeoIP2)
- Pruned `China.list` from `3,646` to `418` rules (`-3,228` rules), retaining all user custom additions, all live-hit rules, mainstream domestic tech/cloud/finance/travel/CDN domains, `host-suffix, cn`, 6 `host-keyword`s, 9 IPv4 + 4 IPv6 CIDRs, and domestic app UAs; obscure domestic sites fall back cleanly to `geoip, cn, direct` (Loyalsoldier `Country.mmdb`).
- Total enabled rules across all 30 lists: **`1,624`** (down from `8,171`).
- Verified `0` syntax errors, `0` duplicates, `0` redundant `.cn` suffixes, and `0` mismatches in real-traffic log replay.

### Tier B Rule Pruning (Log-Verified)
- Pruned vanity typosquatting, deprecated, and keyword-shadowed entries across 7 lists (`8,171 → 4,852` enabled rules, `-3,319` rules):
  - `Apple.list`: `1,544 → 86`
  - `Google.list`: `728 → 122`
  - `Other.list`: `685 → 103`
  - `Facebook.list`: `483 → 57` (all 17 IPv4, 2 IPv6, and `ip-asn, 32934` preserved)
  - `Youtube.list`: `182 → 22`
  - `Instagram.list`: `75 → 10`
  - `China.list`: `3,668 → 3,646` (only 22 keyword-shadowed subdomains removed)
- Verified `0` syntax errors, `0` duplicates, and `0` mismatches replaying 901 TCP + 223 UDP unique real-traffic domain hits.

### Reorganization & Meta Leak Fix
- Removed `Bahamut.list`.
- Added standalone `MetaAI.list` (`meta.ai`, `meta-ai-realtime.facebook.com`, `metaaiusercontent.com`, `metaaivm.com`, `ai.meta.com`, `imagine.meta.com`, `llama.meta.com`) and removed them from `Ai_other.list` and `Facebook.list`.
- Added `threads.com` and `threads.net` to `Instagram.list`.
- Added `ip-asn, 32934`, full Meta IPv4/IPv6 CIDR blocks, `fbinfra.net`, and `fbpigeon.com` to `Facebook.list`.
- Removed misattributed LINE IPs (`119.235.224.0/24`, `119.235.232.0/24`) from `Facebook.list`, Apple IP (`17.252.156.0/23`) from `Whatsapp.list`, and overly broad `edgesuite.net` from `Microsoft.list`.
- Supplemented core domains in `Microsoft.list` and `TikTok.list`.
- Merged 12 low-frequency services into `Other.list`.
- Moved custom direct domains into `China.list` and removed duplicate LAN CIDRs from `Direct.list`.
- Deduplicated exact entries, redundant subdomains, redundant IP-CIDR subnets, and cross-file overlaps across all 30 lists.
