#!/usr/bin/env python3
"""Safe local helper to obtain a read-only Spotify refresh token.

Run this ONLY on your own computer — never paste client secrets or tokens in chat.
Scopes requested:
  - user-read-currently-playing
  - user-read-recently-played
"""

from __future__ import annotations

import base64
import getpass
import json
import urllib.parse
import urllib.request

REDIRECT_URI = "http://127.0.0.1:8888/callback"
SCOPES = "user-read-currently-playing user-read-recently-played"


def main() -> None:
    print("=== Spotify Refresh Token Helper (read-only scopes) ===")
    print("In Spotify Developer Dashboard, add this Redirect URI:")
    print(f"  {REDIRECT_URI}\n")

    client_id = input("Spotify Client ID: ").strip()
    client_secret = getpass.getpass("Spotify Client Secret (hidden): ").strip()

    auth_params = urllib.parse.urlencode(
        {
            "client_id": client_id,
            "response_type": "code",
            "redirect_uri": REDIRECT_URI,
            "scope": SCOPES,
        }
    )
    print("\n1. Open this URL in your browser and authorize:")
    print(f"   https://accounts.spotify.com/authorize?{auth_params}")
    print("\n2. After redirect, copy the FULL URL from your browser address bar")
    print("   (it starts with http://127.0.0.1:8888/callback?code=...)")
    redirected = input("\nPaste redirected URL (or just the code): ").strip()

    if redirected.startswith("http"):
        parsed = urllib.parse.urlparse(redirected)
        code = urllib.parse.parse_qs(parsed.query).get("code", [""])[0]
    else:
        code = redirected

    if not code:
        raise SystemExit("No authorization code found.")

    basic = base64.b64encode(f"{client_id}:{client_secret}".encode("utf-8")).decode("ascii")
    body = urllib.parse.urlencode(
        {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": REDIRECT_URI,
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        "https://accounts.spotify.com/api/token",
        data=body,
        headers={
            "Authorization": f"Basic {basic}",
            "Content-Type": "application/x-www-form-urlencoded",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        tokens = json.loads(resp.read().decode("utf-8"))

    refresh_token = tokens.get("refresh_token")
    if not refresh_token:
        raise SystemExit(f"Unexpected response: {tokens}")

    print("\nSUCCESS! Copy this value straight into GitHub Secrets or Vercel Env Vars")
    print("as SPOTIFY_REFRESH_TOKEN (do NOT commit it to git):")
    print(f"\n  {refresh_token}\n")


if __name__ == "__main__":
    main()
