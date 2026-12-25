# qx-rules

Personal Quantumult X remote filter rules hosted on GitHub and delivered via jsDelivr CDN.

## Usage

Replace `<Filename>.list` with any file under `QuantumultX/`:

```ini
[filter_remote]
https://cdn.jsdelivr.net/gh/sparkle9906/qx-rules@main/QuantumultX/<Filename>.list, tag=<Tag>, force-policy=<Policy>, update-interval=86400, opt-parser=false, enabled=true
```

## Structure

- `QuantumultX/` — 42 standalone `.list` files matching Quantumult X filter syntax (`host`, `host-suffix`, `host-keyword`, `user-agent`, `ip-cidr`, `ip6-cidr`, `ip-asn`).
  - Reject lists (optional / disabled by default in local config): `Hijacking`, `Privacy`, `Advertising`
  - AI: `AppleIntelligence`, `OpenAI`, `Claude`, `Perplexity`, `Cursor`, `Ai_other`
  - Streaming & Media: `Bilibili`, `Netflix`, `PrimeVideo`, `Spotify`, `TikTok`, `Disney`, `Youtube`, `Abema`, `BBC`, `Bahamut`, `HBO`, `Twitch`, `Pornhub`
  - Social & Tools: `Facebook`, `Line`, `Linkedin`, `Whatsapp`, `Telegram`, `Reddit`, `Instagram`, `Twitter`, `Discord`, `Steam`, `Paypal`, `PikPak`, `Other`
  - Tech Giants & China Direct: `Apple_cn`, `Apple`, `Microsoft_cn`, `Microsoft`, `Google`, `Direct`, `China`

## Initial Cleanup & Maintenance Notes

- Migrated all 42 referenced lists into this repository with deterministic sorting and unified formatting.
- Removed exact intra-file duplicates and redundant subdomains covered by parent `host-suffix` entries in the same file.
- Removed cross-file exact duplicates across enabled lists following top-to-bottom priority (keeping `China.list` as the comprehensive direct list and `Direct.list` as a non-overlapping supplement).
- Removed misrouted/overly broad entries:
  - `Bahamut.list`: `digicert.com`, `gvt1.com`
  - `Disney.list` / `HBO.list`: shared AWS `execute-api.*.amazonaws.com`
  - `Netflix.list`: `onetrust.com`, `cookielaw.org`
  - `OpenAI.list`: generic third-party SaaS domains (`stripe.com`, `auth0.com`, `sentry.io`, `intercom.io`, `segment.io`, `algolia.net`, etc.)
  - `TikTok.list`: domestic-shared ByteDance domains (`snssdk.com`, `bytedapm.com`, `ttwebview.com`)
  - `Facebook.list`: `wa.me`, LINE IP range `119.235.236.0/23`, and overlapping Instagram domains
  - `Other.list`: conflicting Apple Push domains
  - `Apple.list`: `crashlytics.com` (kept in `Google.list`)
  - `Direct.list`: `licdn.com` (kept in `Linkedin.list`)
- Supplemented missing domains for AI services (`AppleIntelligence`, `OpenAI`, `Claude`, `Perplexity`, `Cursor`, `Ai_other`), `Bilibili`, `Netflix`, `Spotify`, `Telegram`, `Reddit`, `Discord`, `Steam`, `Twitch`, `PikPak`, `Apple_cn`, and developer services in `Other`.
