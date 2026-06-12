#!/usr/bin/env python3
"""Sync Kong JWT public key from auth-service keys into kong.yml."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUBLIC_KEY = ROOT / "auth-service" / "configs" / "keys" / "public.pem"
KONG_YML = ROOT / "kong" / "kong.yml"
KONG_PEM = ROOT / "kong" / "public.pem"

MARKER_START = "        rsa_public_key: |"
MARKER_END = "          -----END PUBLIC KEY-----"


def main() -> int:
    if not PUBLIC_KEY.exists():
        print(f"Missing {PUBLIC_KEY}")
        return 1

    pem = PUBLIC_KEY.read_text(encoding="utf-8").strip()
    KONG_PEM.write_text(pem + "\n", encoding="utf-8")

    text = KONG_YML.read_text(encoding="utf-8")
    start = text.index(MARKER_START)
    end = text.index(MARKER_END, start) + len(MARKER_END)
    indented = "\n".join(f"          {line}" if line else "" for line in pem.splitlines())
    block = f"{MARKER_START}\n{indented}"
    KONG_YML.write_text(text[:start] + block + text[end:], encoding="utf-8")
    print(f"Synced JWT public key → {KONG_YML}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
