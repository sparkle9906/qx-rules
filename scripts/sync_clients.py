#!/usr/bin/env python3
"""Synchronize QuantumultX/*.list (single source of truth) into Loon/*.list and Shadowrocket/*.list.

Usage:
  python3 scripts/sync_clients.py          # Generate/update Loon and Shadowrocket rule lists
  python3 scripts/sync_clients.py --check  # Verify all 3 clients are in sync and valid (no writes)
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QX_DIR = ROOT / "QuantumultX"
LOON_DIR = ROOT / "Loon"
SR_DIR = ROOT / "Shadowrocket"

SECRET_PATTERNS = [
    "em.mesl.cloud",
    "meslcloud",
    "rlose.com",
    "aws-agent",
    "p12 =",
    "passphrase =",
    "IEPL",
    "default.conf",
]

# Shadowrocket does not support DOMAIN-WILDCARD; expand the 6 wildcards deterministically.
SR_WILDCARD_EXPANSIONS: dict[str, list[str]] = {
    "apple.*": [
        "DOMAIN-SUFFIX,apple.jp",
        "DOMAIN-SUFFIX,apple.co.jp",
        "DOMAIN-SUFFIX,apple.co.uk",
        "DOMAIN-SUFFIX,apple.tw",
        "DOMAIN-SUFFIX,apple.hk",
        "DOMAIN-SUFFIX,apple.sg",
        "DOMAIN-SUFFIX,apple.kr",
        "DOMAIN-SUFFIX,apple.de",
        "DOMAIN-SUFFIX,apple.fr",
        "DOMAIN-SUFFIX,apple.ca",
        "DOMAIN-SUFFIX,apple.au",
    ],
    "apple.com.*": [
        "DOMAIN-SUFFIX,apple.com.hk",
        "DOMAIN-SUFFIX,apple.com.tw",
        "DOMAIN-SUFFIX,apple.com.sg",
        "DOMAIN-SUFFIX,apple.com.au",
    ],
    "init*.push-apple.com.akadns.net": [
        "DOMAIN-SUFFIX,push-apple.com.akadns.net",
    ],
    "cp*.cloudflare.com": [f"DOMAIN,cp{i}.cloudflare.com" for i in range(1, 21)],
    "ohttp-relay*.cloudflare.com": [
        f"DOMAIN,ohttp-relay{i}.cloudflare.com" for i in range(1, 11)
    ],
    "ohttp-relay*.fastly-edge.com": [
        f"DOMAIN,ohttp-relay{i}.fastly-edge.com" for i in range(1, 11)
    ],
}

VALID_QX_TYPES = {
    "host",
    "host-suffix",
    "host-keyword",
    "host-wildcard",
    "user-agent",
    "ip-cidr",
    "ip6-cidr",
    "ip-asn",
    "geoip",
}


def convert_rule(rtype: str, val: str, target: str) -> list[str]:
    if rtype == "host":
        return [f"DOMAIN,{val}"]
    if rtype == "host-suffix":
        return [f"DOMAIN-SUFFIX,{val}"]
    if rtype == "host-keyword":
        return [f"DOMAIN-KEYWORD,{val}"]
    if rtype == "host-wildcard":
        if target == "loon":
            return [f"DOMAIN-WILDCARD,{val}"]
        expanded = SR_WILDCARD_EXPANSIONS.get(val.lower())
        if not expanded:
            raise ValueError(
                f"No Shadowrocket expansion defined for host-wildcard: {val}"
            )
        return list(expanded)
    if rtype == "user-agent":
        return [f"USER-AGENT,{val}"]
    if rtype == "ip-cidr":
        return [f"IP-CIDR,{val},no-resolve"]
    if rtype == "ip6-cidr":
        return [f"IP-CIDR6,{val},no-resolve"]
    if rtype == "ip-asn":
        return [f"IP-ASN,{val},no-resolve"]
    if rtype == "geoip":
        return [f"GEOIP,{val.upper()}"]
    raise ValueError(f"Unsupported QX rule type: {rtype}")


def parse_qx_file(path: Path) -> list[tuple[str, str, str]]:
    rules: list[tuple[str, str, str]] = []
    with path.open("r", encoding="utf-8") as f:
        for lineno, raw in enumerate(f, 1):
            line = raw.strip()
            if not line or line.startswith("#") or line.startswith(";"):
                continue
            parts = [p.strip() for p in line.split(",")]
            if len(parts) < 3 or not parts[1] or not parts[2]:
                raise ValueError(f"Invalid rule syntax in {path.name}:{lineno}: {line}")
            rtype = parts[0].lower()
            if rtype not in VALID_QX_TYPES:
                raise ValueError(
                    f"Unsupported rule type in {path.name}:{lineno}: {line}"
                )
            rules.append((rtype, parts[1], parts[2]))
    return rules


def render_client_list(name: str, rules: list[tuple[str, str, str]], target: str) -> tuple[str, list[str]]:
    seen_local: set[str] = set()
    lines: list[str] = []
    for rtype, val, _pol in rules:
        for out in convert_rule(rtype, val, target):
            key = out.lower()
            if key in seen_local:
                continue
            seen_local.add(key)
            lines.append(out)
    header = [
        f"# Auto-generated from QuantumultX/{name} by scripts/sync_clients.py",
        f"# Rules: {len(lines)}",
    ]
    return "\n".join(header + lines) + "\n", lines


def check_secrets(target_files: list[Path]) -> list[str]:
    hits: list[str] = []
    for p in target_files:
        text = p.read_text(encoding="utf-8")
        for pat in SECRET_PATTERNS:
            if pat in text:
                hits.append(f"{p.relative_to(ROOT)} contains '{pat}'")
    return hits


def validate_generated(
    generated: dict[str, list[str]], label: str, forbid_wildcard: bool
) -> list[str]:
    errs: list[str] = []
    seen_global: dict[str, str] = {}
    for name, lines in sorted(generated.items()):
        for line in lines:
            if forbid_wildcard and line.startswith("DOMAIN-WILDCARD,"):
                errs.append(f"[{label}] {name}: forbidden DOMAIN-WILDCARD -> {line}")
            key = line.lower()
            if key in seen_global:
                errs.append(
                    f"[{label}] duplicate rule '{line}' in {seen_global[key]} and {name}"
                )
            else:
                seen_global[key] = name
    return errs


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify Loon and Shadowrocket lists match QuantumultX without writing",
    )
    args = parser.parse_args()

    qx_files = sorted(p for p in QX_DIR.iterdir() if p.is_file() and p.suffix == ".list")
    if not qx_files:
        print("ERROR: No .list files found in QuantumultX/", file=sys.stderr)
        return 1

    # Validate QX source rules & cross-file duplicates
    qx_seen: dict[tuple[str, str], str] = {}
    qx_errs: list[str] = []
    parsed_map: dict[str, list[tuple[str, str, str]]] = {}
    for p in qx_files:
        rules = parse_qx_file(p)
        parsed_map[p.name] = rules
        for rtype, val, _pol in rules:
            k = (rtype, val.lower())
            if k in qx_seen:
                qx_errs.append(f"[QX] duplicate {k} in {qx_seen[k]} and {p.name}")
            else:
                qx_seen[k] = p.name

    loon_rendered: dict[str, str] = {}
    loon_lines_map: dict[str, list[str]] = {}
    sr_rendered: dict[str, str] = {}
    sr_lines_map: dict[str, list[str]] = {}

    for p in qx_files:
        l_txt, l_lines = render_client_list(p.name, parsed_map[p.name], "loon")
        s_txt, s_lines = render_client_list(p.name, parsed_map[p.name], "shadowrocket")
        loon_rendered[p.name] = l_txt
        loon_lines_map[p.name] = l_lines
        sr_rendered[p.name] = s_txt
        sr_lines_map[p.name] = s_lines

    all_errs = (
        qx_errs
        + validate_generated(loon_lines_map, "Loon", forbid_wildcard=False)
        + validate_generated(sr_lines_map, "Shadowrocket", forbid_wildcard=True)
    )
    if all_errs:
        print("VALIDATION FAILED:", file=sys.stderr)
        for e in all_errs:
            print(f"  - {e}", file=sys.stderr)
        return 1

    if args.check:
        drift: list[str] = []
        for label, out_dir, rendered in (
            ("Loon", LOON_DIR, loon_rendered),
            ("Shadowrocket", SR_DIR, sr_rendered),
        ):
            if not out_dir.exists():
                drift.append(f"Missing directory: {label}/")
                continue
            existing = {
                p.name for p in out_dir.iterdir() if p.is_file() and p.suffix == ".list"
            }
            expected = set(rendered.keys())
            for extra in sorted(existing - expected):
                drift.append(f"Extra file: {label}/{extra}")
            for name in sorted(expected):
                fp = out_dir / name
                if not fp.exists():
                    drift.append(f"Missing file: {label}/{name}")
                elif fp.read_text(encoding="utf-8") != rendered[name]:
                    drift.append(f"Out of sync: {label}/{name}")
        if drift:
            print("SYNC CHECK FAILED:", file=sys.stderr)
            for d in drift:
                print(f"  - {d}", file=sys.stderr)
            print("Run: python3 scripts/sync_clients.py", file=sys.stderr)
            return 1

        # Secret scan across all rule & config files
        scan_targets: list[Path] = []
        for base in (QX_DIR, LOON_DIR, SR_DIR):
            if not base.exists():
                continue
            for p in base.rglob("*"):
                if p.is_file() and p.suffix in {
                    ".list",
                    ".conf",
                    ".snippet",
                    ".plugin",
                    ".lpx",
                    ".sgmodule",
                }:
                    scan_targets.append(p)
        sec_hits = check_secrets(scan_targets)
        if sec_hits:
            print("SECRET SCAN FAILED:", file=sys.stderr)
            for h in sec_hits:
                print(f"  - {h}", file=sys.stderr)
            return 1

        qx_tot = sum(len(v) for v in parsed_map.values())
        loon_tot = sum(len(v) for v in loon_lines_map.values())
        sr_tot = sum(len(v) for v in sr_lines_map.values())
        print(
            f"SYNC CHECK OK: {len(qx_files)} lists | QX={qx_tot} | Loon={loon_tot} | Shadowrocket={sr_tot} | 0 dups | 0 wildcards in SR | 0 secrets"
        )
        return 0

    # Write mode
    LOON_DIR.mkdir(parents=True, exist_ok=True)
    SR_DIR.mkdir(parents=True, exist_ok=True)

    for out_dir, rendered in ((LOON_DIR, loon_rendered), (SR_DIR, sr_rendered)):
        expected = set(rendered.keys())
        for p in list(out_dir.iterdir()):
            if p.is_file() and p.suffix == ".list" and p.name not in expected:
                p.unlink()
        for name, txt in sorted(rendered.items()):
            (out_dir / name).write_text(txt, encoding="utf-8")

    qx_tot = sum(len(v) for v in parsed_map.values())
    loon_tot = sum(len(v) for v in loon_lines_map.values())
    sr_tot = sum(len(v) for v in sr_lines_map.values())
    print(
        f"SYNCED {len(qx_files)} lists | QX={qx_tot} | Loon={loon_tot} | Shadowrocket={sr_tot}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
