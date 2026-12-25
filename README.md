# qx-rules

Personal Quantumult X remote filter rules hosted on GitHub and delivered via jsDelivr CDN.

## Usage

Replace `<Filename>.list` with any file under `QuantumultX/`:

```ini
[filter_remote]
https://cdn.jsdelivr.net/gh/sparkle9906/qx-rules@main/QuantumultX/<Filename>.list, tag=<Tag>, force-policy=<Policy>, update-interval=86400, opt-parser=false, enabled=true
```

## Structure

- `QuantumultX/Rewrite/WeatherKit.snippet` — Self-hosted Quantumult X rewrite snippet mirrored from `NSRingo/WeatherKit` `v3.3.2` (Apache-2.0, bundles under `QuantumultX/Rewrite/WeatherKit/`), served entirely via jsDelivr CDN with recommended zero-BoxJs defaults.
  - Remember to also add `host, weather-analytics-events.apple.com, reject`, `host-suffix, tthr.apple.com, reject`, and `host, tether.edge.apple, reject` to local `[filter_local]` (Quantumult X does not auto-load `#[filter_local]` from remote rewrite snippets).
- `QuantumultX/` — 33 standalone `.list` files matching Quantumult X filter syntax (`host`, `host-suffix`, `host-keyword`, `host-wildcard`, `user-agent`, `ip-cidr`, `ip6-cidr`, `ip-asn`).
  - Reject lists (optional / disabled by default in local config): `Hijacking`, `Privacy`, `Advertising`
  - AI: `AppleIntelligence`, `OpenAI`, `Claude`, `Cursor`, `GoogleAI`, `Grok`, `Ai_other`, `MetaAI` (standalone so Meta AI can follow the Meta residential IP policy)
  - Streaming & Media: `Bilibili`, `Netflix`, `TikTok`, `Youtube`, `Pornhub`, `FANZA`
  - Social & Meta Ecosystem: `Facebook`, `Line`, `Whatsapp`, `Telegram`, `Instagram` (includes Threads), `Twitter`
  - Tech Giants & General: `Apple_cn`, `Apple`, `Microsoft_cn`, `Microsoft`, `Google`, `Other` (consolidates `PrimeVideo`, `Spotify`, `Disney`, `Abema`, `BBC`, `HBO`, `Twitch`, `Discord`, `Steam`, `Paypal`, `PikPak`, `Linkedin`, `Reddit`, plus dev domains)
  - Standalone China Apps: `Xiaohongshu`, `Douyin`, `WeChat`
  - China Direct: `China` (includes custom direct additions and merged `Direct` rules)

## Changelog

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
