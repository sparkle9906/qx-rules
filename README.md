# qx-rules

Personal proxy rules, rewrites/plugins/modules, and redacted configuration templates for **Quantumult X**, **Loon**, and **Shadowrocket**, hosted on GitHub and delivered via jsDelivr CDN with automatic cache purging.

## Multi-Client Layout

`QuantumultX/*.list` is the **single source of truth**. Run `python3 scripts/sync_clients.py` after any rule edit to regenerate `Loon/*.list` and `Shadowrocket/*.list` identically.

| Client | Config Template | Rule Lists (32) | iRingo WeatherKit (US EPA) | iRingo Siri |
| :--- | :--- | :--- | :--- | :--- |
| **Quantumult X** | Local `default.conf` | `QuantumultX/<Name>.list` | `QuantumultX/Rewrite/WeatherKit.snippet` | `QuantumultX/Rewrite/Siri.snippet` |
| **Loon** | `Loon/Loon.conf` | `Loon/<Name>.list` | `Loon/Plugin/WeatherKit.lpx` | `Loon/Plugin/Siri.plugin` |
| **Shadowrocket** | `Shadowrocket/Shadowrocket.conf` | `Shadowrocket/<Name>.list` | `Shadowrocket/Module/WeatherKit.sgmodule` | `Shadowrocket/Module/Siri.sgmodule` |

### Quick Import URLs (jsDelivr `@main`)

**Loon**
- Config template: `https://cdn.jsdelivr.net/gh/sparkle9906/qx-rules@main/Loon/Loon.conf`
- WeatherKit plugin: `https://cdn.jsdelivr.net/gh/sparkle9906/qx-rules@main/Loon/Plugin/WeatherKit.lpx`
- Siri plugin: `https://cdn.jsdelivr.net/gh/sparkle9906/qx-rules@main/Loon/Plugin/Siri.plugin`

**Shadowrocket**
- Config template: `https://cdn.jsdelivr.net/gh/sparkle9906/qx-rules@main/Shadowrocket/Shadowrocket.conf`
- WeatherKit module: `https://cdn.jsdelivr.net/gh/sparkle9906/qx-rules@main/Shadowrocket/Module/WeatherKit.sgmodule`
- Siri module: `https://cdn.jsdelivr.net/gh/sparkle9906/qx-rules@main/Shadowrocket/Module/Siri.sgmodule`

**Quantumult X**
```ini
[filter_remote]
https://cdn.jsdelivr.net/gh/sparkle9906/qx-rules@main/QuantumultX/<Filename>.list, tag=<Tag>, force-policy=<Policy>, update-interval=86400, opt-parser=false, enabled=true
```
- Remember to also add `host, weather-analytics-events.apple.com, reject`, `host-suffix, tthr.apple.com, reject`, and `host, tether.edge.apple, reject` to local `[filter_local]` (Quantumult X does not auto-load `#[filter_local]` from remote rewrite snippets).

## Synchronization & Automation

```bash
# Edit QuantumultX/*.list, then sync Loon and Shadowrocket:
python3 scripts/sync_clients.py

# Verify all 3 clients are in sync, duplicate-free, wildcard-safe for Shadowrocket, and secret-free:
python3 scripts/sync_clients.py --check
```

- **Rule syntax mapping**:
  - `host` → `DOMAIN` | `host-suffix` → `DOMAIN-SUFFIX` | `host-keyword` → `DOMAIN-KEYWORD`
  - `user-agent` → `USER-AGENT` | `ip-cidr` → `IP-CIDR,...,no-resolve` | `ip6-cidr` → `IP-CIDR6,...,no-resolve` | `ip-asn` → `IP-ASN,...,no-resolve` | `geoip` → `GEOIP,<CC>`
  - `host-wildcard` → `DOMAIN-WILDCARD` (Loon) / deterministically expanded `DOMAIN` & `DOMAIN-SUFFIX` (Shadowrocket)
- **GitHub Actions (`.github/workflows/purge-jsdelivr.yml`)**:
  - Runs `scripts/sync_clients.py --check` on every push to `main` touching `QuantumultX/**`, `Loon/**`, `Shadowrocket/**`, or `scripts/sync_clients.py`.
  - Automatically purges changed files on `purge.jsdelivr.net/gh/sparkle9906/qx-rules@main/<path>`.
  - Supports manual `workflow_dispatch` with `all: true` to purge all client files.

## Notes on Redacted Templates & Client Syntax Differences

- `Loon/Loon.conf` and `Shadowrocket/Shadowrocket.conf` contain **no** proxy subscriptions, private domains, or MitM certificate keys. After importing, add your subscription and enable/trust your MitM CA certificate in the client app.
- **Loon**: uses `ipasn-url` for GeoLite2-ASN.mmdb, separates `[Remote Filter]` (`filter_*`) from visible region `[Proxy Group]` entries for clean 2-tier nesting, uses explicit LAN `IP-CIDR,...,DIRECT,no-resolve` rules instead of `GEOIP,LAN`, and includes `tag=` on `[Plugin]` entries.
- **Shadowrocket**: renames `proxy`/`Final` to `🚀 节点选择`/`🐟 漏网之鱼` to avoid colliding with reserved keywords `PROXY`/`FINAL`, avoids spaces inside `policy-regex-filter` (uses `Hong.Kong` / `United.States`), disables `dns-direct-fallback-proxy`, and expands `host-wildcard` rules into explicit `DOMAIN`/`DOMAIN-SUFFIX` entries for maximum compatibility.
