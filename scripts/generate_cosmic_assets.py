#!/usr/bin/env python3
"""Generate animated Cosmic Dark/Light SVG assets for CodeWithAN5H profile README.

Pure Python 3.12 standard library — zero pip dependencies required.
Reads configuration from profile_config.json and enriches SVGs with live data from:
  - GitHub REST API (profile stats, top repos, language mix, recent events)
  - YouTube public RSS feed (latest upload thumbnail + title, no API key needed)
  - Spotify Web API (optional Option B scheduled sync via env vars)

Falls back gracefully when running offline or without credentials.
"""

from __future__ import annotations

import base64
import datetime as dt
import html
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "profile_config.json"
ASSETS_DIR = ROOT / "assets"

LANG_COLORS = {
    "Python": "#3572A5",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "HTML": "#e34c26",
    "CSS": "#563d7c",
    "Shell": "#89e051",
    "C++": "#f34b7d",
    "C": "#555555",
    "Jupyter Notebook": "#DA5B0B",
    "Go": "#00ADD8",
    "Dart": "#00B4AB",
    "Rust": "#dea584",
    "Java": "#b07219",
    "Markdown": "#083fa1",
}

PALETTES = {
    "dark": {
        "bg": "#050a14",
        "card": "#0b1220",
        "chrome": "#0f192b",
        "lane": "#111b2e",
        "footer_bg": "#070d18",
        "border": "#1e324a",
        "text": "#f0f8ff",
        "fg": "#e6f1fb",
        "muted": "#7b93ad",
        "sub": "#7dd3fc",
        "accent": "#38bdf8",
        "accent2": "#818cf8",
        "success": "#34d399",
        "danger": "#f43f5e",
        "spotify": "#1DB954",
        "track": "#17253a",
        "pill_bg": "#0b1728cc",
        "star": "#dbeafe",
        "beam_op": "0.48",
        "beam_mid": "0.18",
        "neb_a": "0.35",
        "neb_b": "0.14",
        "orbit_op": "0.34",
        "wave_a": "0.28",
        "wave_b": "0.22",
        "thumb_a": "#0f1b2e",
        "thumb_b": "#132946",
        "glow_op": "0.22",
    },
    "light": {
        "bg": "#eef6fd",
        "card": "#ffffff",
        "chrome": "#eef4fb",
        "lane": "#f1f5f9",
        "footer_bg": "#eef6fd",
        "border": "#cbd8e6",
        "text": "#0f172a",
        "fg": "#0f172a",
        "muted": "#64748b",
        "sub": "#0369a1",
        "accent": "#0284c7",
        "accent2": "#4f46e5",
        "success": "#059669",
        "danger": "#e11d48",
        "spotify": "#16a34a",
        "track": "#e2e8f0",
        "pill_bg": "#ffffffcc",
        "star": "#0284c7",
        "beam_op": "0.26",
        "beam_mid": "0.10",
        "neb_a": "0.22",
        "neb_b": "0.08",
        "orbit_op": "0.28",
        "wave_a": "0.24",
        "wave_b": "0.18",
        "thumb_a": "#e2eef9",
        "thumb_b": "#c7e0f7",
        "glow_op": "0.14",
    },
}


def esc(text: str) -> str:
    """Safely escape text for SVG XML nodes/attributes."""
    return html.escape(str(text), quote=True)


def clip_text(text: str, max_len: int) -> str:
    """Truncate text cleanly to keep SVG layout tidy."""
    clean = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(clean) <= max_len:
        return clean
    return clean[: max(0, max_len - 1)].rstrip() + "…"


def http_get_json(url: str, headers: dict[str, str] | None = None, timeout: int = 12):
    req = urllib.request.Request(url, headers=headers or {})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def http_get_bytes(url: str, headers: dict[str, str] | None = None, timeout: int = 12) -> bytes:
    req = urllib.request.Request(url, headers=headers or {})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def fetch_image_data_uri(url: str, max_bytes: int = 450_000) -> str | None:
    """Download an image and return it as a base64 data URI for camo-safe SVG embedding."""
    if not url:
        return None
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "CodeWithAN5H-ProfileBot/1.0"})
        with urllib.request.urlopen(req, timeout=12) as resp:
            ctype = resp.headers.get("Content-Type", "image/jpeg").split(";")[0].strip()
            if not ctype.startswith("image/"):
                return None
            data = resp.read(max_bytes + 1)
            if len(data) > max_bytes or not data:
                return None
            b64 = base64.b64encode(data).decode("ascii")
            return f"data:{ctype};base64,{b64}"
    except Exception:
        return None


def fetch_github_data(username: str, featured_overrides: list[str]) -> dict:
    """Fetch live GitHub user, repo, language, and event data with graceful fallback."""
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "CodeWithAN5H-ProfileBot/1.0",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"

    fallback = {
        "live": False,
        "public_repos": 31,
        "followers": 1,
        "following": 4,
        "total_stars": 0,
        "recent_commits": 0,
        "last_push": "synced via Actions",
        "repos": [
            {
                "name": "python-playground",
                "description": "Auto-populated from your live repositories once GitHub Actions runs.",
                "language": "Python",
                "stars": 0,
                "url": f"https://github.com/{username}",
                "badge": "PIN",
            },
            {
                "name": "linux-setup",
                "description": "Ubuntu dual-boot notes, configs & terminal experiments.",
                "language": "Shell",
                "stars": 0,
                "url": f"https://github.com/{username}",
                "badge": "PIN",
            },
            {
                "name": "creative-workflow",
                "description": "Helpers and assets for DaVinci Resolve & OBS Studio.",
                "language": "Python",
                "stars": 0,
                "url": f"https://github.com/{username}",
                "badge": "PIN",
            },
            {
                "name": username,
                "description": "Animated Cosmic Dark profile README with live SVGs & workflows.",
                "language": "Python",
                "stars": 0,
                "url": f"https://github.com/{username}/{username}",
                "badge": "LIVE",
            },
        ],
        "languages": [
            ("Python", 58, "#38bdf8"),
            ("HTML/CSS", 22, "#818cf8"),
            ("Shell", 12, "#34d399"),
            ("Other", 8, "#7b93ad"),
        ],
        "events": [
            ("PUSH", f"{username}/{username}", "refresh cosmic profile SVGs", "today", "accent"),
            ("REPO", f"{username}", "awaiting live GitHub API sync", "auto", "accent2"),
            ("SYNC", "youtube + spotify", "ready for channel_id & token", "idle", "success"),
        ],
    }

    try:
        user = http_get_json(f"https://api.github.com/users/{urllib.parse.quote(username)}", headers=headers)
        repos_raw = http_get_json(
            f"https://api.github.com/users/{urllib.parse.quote(username)}/repos?per_page=100&sort=updated",
            headers=headers,
        )
        events_raw = http_get_json(
            f"https://api.github.com/users/{urllib.parse.quote(username)}/events/public?per_page=30",
            headers=headers,
        )
    except Exception as exc:
        print(f"[warn] GitHub API unavailable ({exc}); using fallback placeholders.")
        return fallback

    non_fork = [r for r in repos_raw if not r.get("fork")]
    total_stars = sum(int(r.get("stargazers_count", 0)) for r in repos_raw)

    # Pick featured repos: explicit overrides first, then top by stars + recency
    repo_by_name = {r["name"].lower(): r for r in repos_raw if "name" in r}
    selected = []
    for name in featured_overrides:
        match = repo_by_name.get(name.strip().lower())
        if match and match not in selected:
            selected.append(match)
    candidates = sorted(
        non_fork or repos_raw,
        key=lambda r: (int(r.get("stargazers_count", 0)), r.get("pushed_at") or ""),
        reverse=True,
    )
    for r in candidates:
        if len(selected) >= 4:
            break
        if r not in selected:
            selected.append(r)

    repo_cards = []
    for r in selected[:4]:
        lang = r.get("language") or "Markdown"
        repo_cards.append(
            {
                "name": r.get("name", "repo"),
                "description": r.get("description") or "No description yet — explore the code on GitHub.",
                "language": lang,
                "stars": int(r.get("stargazers_count", 0)),
                "url": r.get("html_url") or f"https://github.com/{username}",
                "badge": "PIN" if r.get("name", "").lower() in {n.lower() for n in featured_overrides} else "TOP",
            }
        )
    while len(repo_cards) < 4:
        repo_cards.append(fallback["repos"][len(repo_cards)])

    # Language counts by repo primary language (fast & avoids 31+ extra API calls)
    lang_counts: dict[str, int] = {}
    for r in non_fork or repos_raw:
        lang = r.get("language")
        if lang:
            lang_counts[lang] = lang_counts.get(lang, 0) + 1
    total_lang = sum(lang_counts.values()) or 1
    top_langs = sorted(lang_counts.items(), key=lambda kv: kv[1], reverse=True)[:4]
    languages = []
    used_pct = 0
    fallback_palette = ["#38bdf8", "#818cf8", "#34d399", "#f59e0b"]
    for idx, (lang, cnt) in enumerate(top_langs):
        pct = round((cnt / total_lang) * 100)
        if idx == len(top_langs) - 1:
            pct = max(0, 100 - used_pct)
        used_pct += pct
        languages.append((lang, pct, LANG_COLORS.get(lang, fallback_palette[idx % len(fallback_palette)])))
    if not languages:
        languages = fallback["languages"]

    # Parse recent public events for Transmission Log (aggregate repeated pushes per repo)
    recent_commits = 0
    seen_push: dict[str, list] = {}
    events_out = []
    now = dt.datetime.now(dt.timezone.utc)
    for ev in events_raw:
        etype = ev.get("type", "")
        repo_name = (ev.get("repo") or {}).get("name", username)
        created = ev.get("created_at", "")
        age = "recent"
        if created:
            try:
                ts = dt.datetime.fromisoformat(created.replace("Z", "+00:00"))
                delta = now - ts
                if delta.days >= 1:
                    age = f"{delta.days}d ago"
                elif delta.seconds >= 3600:
                    age = f"{delta.seconds // 3600}h ago"
                else:
                    age = f"{max(1, delta.seconds // 60)}m ago"
            except Exception:
                pass
        if etype == "PushEvent":
            cnt = int((ev.get("payload") or {}).get("size", 1))
            recent_commits += cnt
            if repo_name in seen_push:
                seen_push[repo_name][0] += cnt
                idx = seen_push[repo_name][1]
                total_cnt = seen_push[repo_name][0]
                old_age = events_out[idx][3]
                events_out[idx] = ("PUSH", repo_name, f"pushed {total_cnt} commit(s)", old_age, "accent")
            elif len(events_out) < 3:
                seen_push[repo_name] = [cnt, len(events_out)]
                events_out.append(("PUSH", repo_name, f"pushed {cnt} commit(s)", age, "accent"))
        elif etype == "WatchEvent" and len(events_out) < 3:
            entry = ("STAR", repo_name, "starred repository", age, "success")
            if all(e[1] != repo_name or e[0] != "STAR" for e in events_out):
                events_out.append(entry)
        elif etype == "CreateEvent" and len(events_out) < 3:
            ref_type = (ev.get("payload") or {}).get("ref_type", "repo")
            entry = ("NEW", repo_name, f"created {ref_type}", age, "accent2")
            if all(e[1] != repo_name or e[0] != "NEW" for e in events_out):
                events_out.append(entry)
        elif etype == "PullRequestEvent" and len(events_out) < 3:
            action = (ev.get("payload") or {}).get("action", "updated")
            events_out.append(("PR", repo_name, f"{action} pull request", age, "accent2"))
    while len(events_out) < 3:
        events_out.append(fallback["events"][len(events_out)])

    pushed_dates = [r.get("pushed_at") for r in repos_raw if r.get("pushed_at")]
    last_push = max(pushed_dates)[:10] if pushed_dates else "unknown"

    return {
        "live": True,
        "public_repos": int(user.get("public_repos", len(repos_raw))),
        "followers": int(user.get("followers", 0)),
        "following": int(user.get("following", 0)),
        "total_stars": total_stars,
        "recent_commits": recent_commits,
        "last_push": last_push,
        "repos": repo_cards,
        "languages": languages,
        "events": events_out,
    }


def fetch_youtube_latest(yt_cfg: dict) -> dict:
    """Fetch the latest upload from a public YouTube RSS feed (no API key needed)."""
    channel_id = str(yt_cfg.get("channel_id") or "").strip()
    channel_url = str(yt_cfg.get("channel_url") or "https://www.youtube.com/").strip()
    fallback = {
        "live": False,
        "title": yt_cfg.get("fallback_title") or "Latest YouTube Upload",
        "subtitle": yt_cfg.get("fallback_subtitle") or "Edited in DaVinci Resolve · Recorded with OBS Studio",
        "url": channel_url,
        "date": "RSS · no API key",
        "thumb_uri": None,
    }
    if not channel_id:
        return fallback

    rss_url = f"https://www.youtube.com/feeds/videos.xml?channel_id={urllib.parse.quote(channel_id)}"
    try:
        xml_bytes = http_get_bytes(rss_url, headers={"User-Agent": "CodeWithAN5H-ProfileBot/1.0"})
        root = ET.fromstring(xml_bytes)
        ns = {
            "atom": "http://www.w3.org/2005/Atom",
            "yt": "http://www.youtube.com/xml/schemas/2015",
            "media": "http://search.yahoo.com/mrss/",
        }
        entry = root.find("atom:entry", ns)
        if entry is None:
            return fallback
        title_el = entry.find("atom:title", ns)
        link_el = entry.find("atom:link", ns)
        pub_el = entry.find("atom:published", ns)
        vid_el = entry.find("yt:videoId", ns)
        title = title_el.text.strip() if title_el is not None and title_el.text else "Latest Video"
        video_id = vid_el.text.strip() if vid_el is not None and vid_el.text else ""
        href = link_el.attrib.get("href") if link_el is not None else channel_url
        pub_date = (pub_el.text[:10] if pub_el is not None and pub_el.text else "recent")
        thumb_url = f"https://i.ytimg.com/vi/{video_id}/mqdefault.jpg" if video_id else ""
        thumb_uri = fetch_image_data_uri(thumb_url) if thumb_url else None
        return {
            "live": True,
            "title": title,
            "subtitle": "Edited in DaVinci Resolve · Recorded with OBS Studio",
            "url": href,
            "date": f"Published {pub_date}",
            "thumb_uri": thumb_uri,
        }
    except Exception as exc:
        print(f"[warn] YouTube RSS fetch failed ({exc}); using fallback.")
        return fallback


def fetch_spotify_track(sp_cfg: dict) -> dict:
    """Optional Option B Spotify fetcher using GitHub Actions secrets."""
    cid = os.environ.get("SPOTIFY_CLIENT_ID", "").strip()
    csec = os.environ.get("SPOTIFY_CLIENT_SECRET", "").strip()
    rtok = os.environ.get("SPOTIFY_REFRESH_TOKEN", "").strip()
    fallback = {
        "live": False,
        "playing": False,
        "title": sp_cfg.get("idle_title") or "Connect Spotify to show live tracks",
        "artist": sp_cfg.get("idle_subtitle") or "Run scripts/get_spotify_token.py locally — see SETUP.md",
        "url": sp_cfg.get("profile_url") or "https://open.spotify.com/",
        "art_uri": None,
        "progress": 1.0,
    }
    if not (cid and csec and rtok):
        return fallback

    try:
        auth_b64 = base64.b64encode(f"{cid}:{csec}".encode("utf-8")).decode("ascii")
        data = urllib.parse.urlencode({"grant_type": "refresh_token", "refresh_token": rtok}).encode("utf-8")
        tok_req = urllib.request.Request(
            "https://accounts.spotify.com/api/token",
            data=data,
            headers={
                "Authorization": f"Basic {auth_b64}",
                "Content-Type": "application/x-www-form-urlencoded",
            },
            method="POST",
        )
        with urllib.request.urlopen(tok_req, timeout=12) as resp:
            access_token = json.loads(resp.read().decode("utf-8"))["access_token"]

        sp_headers = {"Authorization": f"Bearer {access_token}"}
        req_now = urllib.request.Request("https://api.spotify.com/v1/me/player/currently-playing", headers=sp_headers)
        with urllib.request.urlopen(req_now, timeout=12) as resp:
            if resp.status == 200:
                payload = json.loads(resp.read().decode("utf-8"))
                item = payload.get("item")
                if item:
                    artists = ", ".join(a["name"] for a in item.get("artists", [])) or "Unknown Artist"
                    images = (item.get("album") or {}).get("images") or []
                    art_url = images[-1]["url"] if images else ""
                    dur = max(1, int(item.get("duration_ms") or 1))
                    prog = min(1.0, max(0.05, int(payload.get("progress_ms") or 0) / dur))
                    return {
                        "live": True,
                        "playing": bool(payload.get("is_playing")),
                        "title": item.get("name", "Unknown Track"),
                        "artist": artists,
                        "url": (item.get("external_urls") or {}).get("spotify", fallback["url"]),
                        "art_uri": fetch_image_data_uri(art_url),
                        "progress": prog,
                    }

        # Fallback to recently played
        recent = http_get_json("https://api.spotify.com/v1/me/player/recently-played?limit=1", headers=sp_headers)
        items = recent.get("items") or []
        if items:
            item = items[0].get("track") or {}
            artists = ", ".join(a["name"] for a in item.get("artists", [])) or "Unknown Artist"
            images = (item.get("album") or {}).get("images") or []
            art_url = images[-1]["url"] if images else ""
            return {
                "live": True,
                "playing": False,
                "title": item.get("name", "Recently Played"),
                "artist": artists,
                "url": (item.get("external_urls") or {}).get("spotify", fallback["url"]),
                "art_uri": fetch_image_data_uri(art_url),
                "progress": 1.0,
            }
    except Exception as exc:
        print(f"[warn] Spotify fetch skipped/failed ({exc}); using standby card.")
    return fallback


# ======================== SVG BUILDERS ========================

def make_header_svg(cfg: dict, gh: dict, theme: str) -> str:
    p = PALETTES[theme]
    roles = (cfg.get("hero_roles") or ["▸ Python Learner", "▸ Linux Explorer", "▸ Video Creator", "▸ Aspiring AI/ML"])[:4]
    while len(roles) < 4:
        roles.append(roles[-1])
    status = esc(cfg.get("badge_status", "STILL LEARNING"))
    name = esc(cfg.get("name", "Ansh Singh").upper())
    subtitle = esc(cfg.get("subtitle", f"@{cfg.get('username', 'CodeWithAN5H')}"))
    footer_tag = f"@{esc(cfg.get('username', 'CodeWithAN5H'))} · {gh['public_repos']} REPOS · LIVE PROFILE"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 230" width="820" height="230" role="img" aria-label="{name} Cosmic Header">
  <defs>
    <radialGradient id="neb_{theme}" cx="50%" cy="90%" r="65%">
      <stop offset="0%" stop-color="{p['accent']}" stop-opacity="{p['neb_a']}"/>
      <stop offset="55%" stop-color="{p['accent2']}" stop-opacity="{p['neb_b']}"/>
      <stop offset="100%" stop-color="{p['bg']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="beam_{theme}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{p['accent']}" stop-opacity="{p['beam_op']}"/>
      <stop offset="65%" stop-color="{p['accent']}" stop-opacity="{p['beam_mid']}"/>
      <stop offset="100%" stop-color="{p['bg']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="met_{theme}" x1="0" y1="0" x2="1" y2="0.3">
      <stop offset="0%" stop-color="{p['accent']}" stop-opacity="0"/>
      <stop offset="100%" stop-color="{p['text']}" stop-opacity="0.95"/>
    </linearGradient>
    <clipPath id="hc_{theme}"><rect width="820" height="230" rx="14"/></clipPath>
    <style>
      @keyframes twinkle {{ 0%, 100% {{ opacity: .2; transform: scale(.9); }} 50% {{ opacity: 1; transform: scale(1.25); }} }}
      @keyframes shoot {{ 0% {{ transform: translate(-180px,-60px); opacity: 0; }} 6% {{ opacity: 1; }} 22%, 100% {{ transform: translate(520px,145px); opacity: 0; }} }}
      @keyframes beamBreathe {{ 0%, 100% {{ opacity: .55; transform: scaleX(.95); }} 50% {{ opacity: .92; transform: scaleX(1.06); }} }}
      @keyframes floatUp {{ 0% {{ transform: translateY(0); opacity: 0; }} 15% {{ opacity: .9; }} 85% {{ opacity: .7; }} 100% {{ transform: translateY(-150px); opacity: 0; }} }}
      @keyframes orbitSpin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
      @keyframes roleCycle {{ 0%, 21% {{ opacity: 1; transform: translateY(0); }} 25%, 96% {{ opacity: 0; transform: translateY(-8px); }} 100% {{ opacity: 0; transform: translateY(8px); }} }}
      @keyframes pulseDot {{ 0%, 100% {{ transform: scale(1); opacity: 1; }} 50% {{ transform: scale(1.6); opacity: .45; }} }}
      .sa {{ animation: twinkle 3.1s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
      .sb {{ animation: twinkle 4.4s ease-in-out infinite .9s; transform-box: fill-box; transform-origin: center; }}
      .sc {{ animation: twinkle 5.2s ease-in-out infinite 1.8s; transform-box: fill-box; transform-origin: center; }}
      .m1 {{ animation: shoot 6.8s ease-out infinite; }}
      .m2 {{ animation: shoot 9.5s ease-out infinite 3.7s; }}
      .bc {{ animation: beamBreathe 4.6s ease-in-out infinite; transform-box: fill-box; transform-origin: center bottom; }}
      .mo1 {{ animation: floatUp 5.2s linear infinite; }}
      .mo2 {{ animation: floatUp 6.7s linear infinite 1.4s; }}
      .mo3 {{ animation: floatUp 4.8s linear infinite 2.5s; }}
      .mo4 {{ animation: floatUp 7.1s linear infinite .7s; }}
      .mo5 {{ animation: floatUp 5.9s linear infinite 3.2s; }}
      .ocw {{ animation: orbitSpin 18s linear infinite; transform-origin: 0 0; }}
      .occw {{ animation: orbitSpin 12s linear infinite reverse; transform-origin: 0 0; }}
      .r1 {{ animation: roleCycle 12s ease-in-out infinite 0s; opacity: 0; }}
      .r2 {{ animation: roleCycle 12s ease-in-out infinite 3s; opacity: 0; }}
      .r3 {{ animation: roleCycle 12s ease-in-out infinite 6s; opacity: 0; }}
      .r4 {{ animation: roleCycle 12s ease-in-out infinite 9s; opacity: 0; }}
      .pd {{ animation: pulseDot 2s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
      @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} .r1 {{ opacity: 1 !important; }} }}
    </style>
  </defs>
  <g clip-path="url(#hc_{theme})">
    <rect width="820" height="230" fill="{p['bg']}"/>
    <rect width="820" height="230" fill="url(#neb_{theme})"/>
    <g fill="{p['star']}">
      <circle cx="62" cy="36" r="1.5" class="sa"/><circle cx="128" cy="78" r="1.1" class="sb"/>
      <circle cx="195" cy="28" r="1.7" class="sc"/><circle cx="268" cy="64" r="1" class="sa"/>
      <circle cx="315" cy="22" r="1.3" class="sb"/><circle cx="520" cy="32" r="1.5" class="sc"/>
      <circle cx="590" cy="62" r="1.1" class="sa"/><circle cx="645" cy="24" r="1.6" class="sb"/>
      <circle cx="718" cy="58" r="1.2" class="sc"/><circle cx="768" cy="96" r="1.5" class="sa"/>
      <circle cx="92" cy="144" r="1.2" class="sc"/><circle cx="732" cy="148" r="1.3" class="sb"/>
      <circle cx="220" cy="130" r="1" class="sb"/><circle cx="610" cy="126" r="1" class="sa"/>
    </g>
    <g class="m1"><line x1="0" y1="0" x2="88" y2="25" stroke="url(#met_{theme})" stroke-width="2" stroke-linecap="round"/><circle cx="88" cy="25" r="2.2" fill="{p['text']}"/></g>
    <g class="m2"><line x1="220" y1="-10" x2="296" y2="12" stroke="url(#met_{theme})" stroke-width="1.6" stroke-linecap="round"/><circle cx="296" cy="12" r="1.8" fill="{p['accent']}"/></g>
    <g transform="translate(410, 128)" opacity="{p['orbit_op']}">
      <ellipse rx="215" ry="52" fill="none" stroke="{p['accent']}" stroke-width="1" stroke-dasharray="6 10" class="ocw"/>
      <ellipse rx="270" ry="70" fill="none" stroke="{p['accent2']}" stroke-width=".9" stroke-dasharray="3 12" class="occw"/>
    </g>
    <polygon points="355,0 465,0 535,230 285,230" fill="url(#beam_{theme})" class="bc"/>
    <line x1="410" y1="0" x2="410" y2="195" stroke="{p['accent']}" stroke-opacity="0.22" stroke-width="1"/>
    <g fill="{p['sub']}">
      <circle cx="378" cy="205" r="2" class="mo1"/><circle cx="436" cy="212" r="1.6" class="mo2"/>
      <circle cx="404" cy="218" r="2.2" class="mo3"/><circle cx="456" cy="206" r="1.4" class="mo4"/>
      <circle cx="358" cy="214" r="1.5" class="mo5"/>
    </g>
    <g transform="translate(322, 26)">
      <rect width="176" height="24" rx="12" fill="{p['pill_bg']}" stroke="{p['accent']}" stroke-opacity="0.45"/>
      <circle cx="18" cy="12" r="3.5" fill="{p['accent']}" class="pd"/>
      <circle cx="18" cy="12" r="3" fill="{p['accent']}"/>
      <text x="30" y="16" fill="{p['sub']}" font-size="11" font-weight="600" letter-spacing="1.2" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{status}</text>
    </g>
    <text x="410" y="106" text-anchor="middle" fill="{p['text']}" font-size="40" font-weight="800" letter-spacing="8" font-family="ui-sans-serif, system-ui, -apple-system, sans-serif">{name}</text>
    <g font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="15" font-weight="500" text-anchor="middle">
      <text x="410" y="140" fill="{p['sub']}" class="r1">{esc(roles[0])}</text>
      <text x="410" y="140" fill="{p['sub']}" class="r2">{esc(roles[1])}</text>
      <text x="410" y="140" fill="{p['sub']}" class="r3">{esc(roles[2])}</text>
      <text x="410" y="140" fill="{p['sub']}" class="r4">{esc(roles[3])}</text>
    </g>
    <line x1="0" y1="184" x2="820" y2="184" stroke="{p['accent']}" stroke-opacity="0.32" stroke-width="1"/>
    <text x="410" y="210" text-anchor="middle" fill="{p['muted']}" font-size="11.5" letter-spacing="1.8" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{footer_tag}</text>
    <rect x="0.5" y="0.5" width="819" height="229" rx="13.5" fill="none" stroke="{p['border']}"/>
  </g>
</svg>
"""


def make_divider_svg(theme: str, slow: bool = False) -> str:
    p = PALETTES[theme]
    dur = "5.4s" if slow else "3.8s"
    delay = "1.5s" if slow else "0s"
    gid = f"dg_{'s' if slow else 'f'}_{theme}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 12" width="820" height="12" aria-hidden="true">
  <defs>
    <linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{p['accent']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{p['accent']}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{p['accent']}" stop-opacity="0"/>
    </linearGradient>
    <style>
      @keyframes bt {{ 0% {{ transform: translateX(-220px); }} 100% {{ transform: translateX(920px); }} }}
      .dp {{ animation: bt {dur} linear infinite {delay}; }}
      @media (prefers-reduced-motion: reduce) {{ .dp {{ animation: none !important; opacity: 0.4; }} }}
    </style>
  </defs>
  <line x1="0" y1="6" x2="820" y2="6" stroke="{p['border']}" stroke-width="1"/>
  <rect x="0" y="4.5" width="180" height="3" rx="1.5" fill="url(#{gid})" class="dp"/>
</svg>
"""


def make_neofetch_svg(cfg: dict, gh: dict, theme: str) -> str:
    p = PALETTES[theme]
    nf = cfg.get("neofetch", {})
    username = esc(cfg.get("username", "CodeWithAN5H"))
    bars = nf.get("bars", [])[:3]
    color_map = {"accent": p["accent"], "accent2": p["accent2"], "success": p["success"]}
    bar_svg = []
    bar_xs = [(220, 278), (412, 460), (595, 642)]
    for idx, b in enumerate(bars):
        lx, rx = bar_xs[idx]
        pct = max(5, min(100, int(b.get("percent", 50))))
        fill_w = round(108 * (pct / 100))
        col = color_map.get(b.get("color", "accent"), p["accent"])
        bar_svg.append(
            f'<text x="{lx}" y="202" fill="{p["muted"]}" font-size="11">{esc(b.get("label", "SKILL"))}</text>'
            f'<rect x="{rx}" y="193" width="108" height="8" rx="4" fill="{p["track"]}"/>'
            f'<rect x="{rx}" y="193" width="{fill_w}" height="8" rx="4" fill="{col}" class="bf"/>'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 228" width="820" height="228" role="img" aria-label="Cosmic Neofetch Telemetry Card">
  <defs>
    <clipPath id="nfc_{theme}"><rect width="820" height="228" rx="12"/></clipPath>
    <style>
      @keyframes ospin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
      @keyframes cur {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
      @keyframes pd {{ 0%, 100% {{ transform: scale(1); opacity: 1; }} 50% {{ transform: scale(1.6); opacity: .45; }} }}
      @keyframes bb {{ 0%, 100% {{ transform: scaleX(.95); }} 50% {{ transform: scaleX(1); }} }}
      .ocw {{ animation: ospin 18s linear infinite; transform-origin: 0 0; }}
      .occw {{ animation: ospin 12s linear infinite reverse; transform-origin: 0 0; }}
      .cu {{ animation: cur 1.05s steps(1) infinite; }}
      .ld {{ animation: pd 2s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
      .bf {{ animation: bb 3.4s ease-in-out infinite; transform-box: fill-box; transform-origin: left center; }}
      @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
    </style>
  </defs>
  <g clip-path="url(#nfc_{theme})">
    <rect width="820" height="228" fill="{p['card']}"/>
    <rect width="820" height="34" fill="{p['chrome']}"/>
    <circle cx="20" cy="17" r="4.5" fill="#f87171"/><circle cx="36" cy="17" r="4.5" fill="#fbbf24"/><circle cx="52" cy="17" r="4.5" fill="#34d399"/>
    <text x="410" y="21" text-anchor="middle" fill="{p['muted']}" font-size="12" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">ansh@{username} — cosmic-fetch --live</text>
    <circle cx="766" cy="17" r="3" fill="{p['success']}" class="ld"/><circle cx="766" cy="17" r="2.5" fill="{p['success']}"/>
    <text x="790" y="21" text-anchor="middle" fill="{p['muted']}" font-size="10.5" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">LIVE</text>
    <g transform="translate(110, 130)">
      <circle r="60" fill="none" stroke="{p['accent']}" stroke-opacity="0.22" stroke-width="1"/>
      <g class="ocw"><ellipse rx="56" ry="22" fill="none" stroke="{p['accent']}" stroke-opacity="0.8" stroke-width="1.4"/><circle cx="56" cy="0" r="3.8" fill="{p['accent']}"/></g>
      <g class="occw"><ellipse rx="46" ry="46" fill="none" stroke="{p['accent2']}" stroke-opacity="0.55" stroke-width="1.2" stroke-dasharray="4 7"/><circle cx="0" cy="-46" r="3" fill="{p['accent2']}"/></g>
      <polygon points="0,-24 21,14 -21,14" fill="none" stroke="{p['fg']}" stroke-width="1.8"/>
      <circle cx="0" cy="0" r="4" fill="{p['accent']}"/>
    </g>
    <g font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="13">
      <text x="220" y="68" fill="{p['accent']}" font-weight="700">ansh@{username}</text>
      <text x="368" y="68" fill="{p['muted']}">─────────────────────</text>
      <rect x="546" y="56" width="8" height="14" fill="{p['accent']}" class="cu"/>
      <text x="220" y="96" fill="{p['accent']}">os</text><text x="310" y="96" fill="{p['muted']}">:</text><text x="326" y="96" fill="{p['fg']}">{esc(clip_text(nf.get("os", "Ubuntu Linux"), 48))}</text>
      <text x="220" y="120" fill="{p['accent']}">status</text><text x="310" y="120" fill="{p['muted']}">:</text><text x="326" y="120" fill="{p['fg']}">{esc(clip_text(nf.get("status", "Still learning"), 48))}</text>
      <text x="220" y="144" fill="{p['accent']}">tools</text><text x="310" y="144" fill="{p['muted']}">:</text><text x="326" y="144" fill="{p['fg']}">{esc(clip_text(nf.get("tools", "Python · Git · DaVinci Resolve · OBS"), 48))}</text>
      <text x="220" y="168" fill="{p['accent']}">sync</text><text x="310" y="168" fill="{p['muted']}">:</text><text x="326" y="168" fill="{p['fg']}">{gh['public_repos']} repos · {gh['total_stars']} stars · last push {esc(gh['last_push'])}</text>
      {''.join(bar_svg)}
    </g>
    <rect x="0.5" y="0.5" width="819" height="227" rx="11.5" fill="none" stroke="{p['border']}"/>
  </g>
</svg>
"""


def make_spotify_svg(sp: dict, theme: str) -> str:
    p = PALETTES[theme]
    playing = bool(sp.get("playing"))
    active = bool(sp.get("live")) and playing
    accent = p["spotify"] if active else p["muted"]
    status_label = "NOW PLAYING ON SPOTIFY" if active else ("LAST PLAYED ON SPOTIFY" if sp.get("live") else "SPOTIFY · STANDBY")
    right_label = "LIVE" if active else ("RECENT" if sp.get("live") else "SETUP")
    title = esc(clip_text(sp.get("title", "No track playing"), 36))
    artist = esc(clip_text(sp.get("artist", "Connect Spotify — see SETUP.md"), 46))
    prog = float(sp.get("progress", 1.0 if not active else 0.35))

    eq_bars = []
    for i in range(16):
        h = (10 + ((i * 13) % 18)) if active else 5
        dur = [1.2, 0.9, 1.4, 1.05, 1.3][i % 5]
        delay = [0.0, 0.2, 0.45, 0.1, 0.35][i % 5]
        cls = f'style="transform-box:fill-box;transform-origin:center bottom;animation:eqb {dur}s ease-in-out infinite {delay}s"' if active else ""
        eq_bars.append(f'<rect x="{608 + i * 11}" y="{86 - h}" width="5.5" height="{h}" rx="2.75" fill="{accent}" opacity="{"0.92" if active else "0.45"}" {cls}/>')

    art_uri = sp.get("art_uri")
    if art_uri:
        disc_inner = (
            f'<clipPath id="spArt_{theme}"><circle cx="68" cy="66" r="42"/></clipPath>'
            f'<circle cx="68" cy="66" r="44" fill="none" stroke="{accent}" stroke-width="2" stroke-opacity="0.75"/>'
            f'<g class="{"vspin" if active else ""}"><image href="{art_uri}" x="26" y="24" width="84" height="84" clip-path="url(#spArt_{theme})" preserveAspectRatio="xMidYMid slice"/><circle cx="68" cy="66" r="8" fill="{p["card"]}"/></g>'
        )
    else:
        disc_inner = (
            f'<g transform="translate(68,66)"><g class="{"vspin" if active else ""}">'
            f'<circle r="44" fill="url(#dgrad_{theme})" stroke="{accent}" stroke-width="1.8" stroke-opacity="0.75"/>'
            f'<circle r="34" fill="none" stroke="{p["accent"]}" stroke-opacity="0.24" stroke-width="1"/>'
            f'<circle r="24" fill="none" stroke="{p["accent"]}" stroke-opacity="0.24" stroke-width="1"/>'
            f'<circle r="15" fill="{accent}" fill-opacity="0.9"/>'
            f'<line x1="0" y1="-44" x2="0" y2="-32" stroke="#ffffff" stroke-opacity="0.45" stroke-width="1.5"/>'
            f'<circle r="5" fill="{p["card"]}"/></g></g>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 132" width="820" height="132" role="img" aria-label="Spotify status card">
  <defs>
    <radialGradient id="spg_{theme}" cx="12%" cy="50%" r="40%">
      <stop offset="0%" stop-color="{p['spotify'] if active else p['accent']}" stop-opacity="{p['glow_op']}"/>
      <stop offset="100%" stop-color="{p['card']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="dgrad_{theme}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0f172a"/><stop offset="50%" stop-color="#1e293b"/><stop offset="100%" stop-color="{p['accent']}"/>
    </linearGradient>
    <clipPath id="spc_{theme}"><rect width="820" height="132" rx="12"/></clipPath>
    <style>
      @keyframes vspin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
      @keyframes eqb {{ 0%, 100% {{ transform: scaleY(.32); }} 50% {{ transform: scaleY(1); }} }}
      @keyframes pld {{ 0%, 100% {{ transform: scale(1); opacity: 1; }} 50% {{ transform: scale(1.65); opacity: .4; }} }}
      @keyframes prog {{ 0% {{ transform: scaleX({prog:.2f}); }} 100% {{ transform: scaleX(0.98); }} }}
      .vspin {{ animation: vspin 8s linear infinite; transform-box: fill-box; transform-origin: center; }}
      .ld {{ animation: pld 2s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
      .pf {{ animation: prog 22s linear infinite; transform-box: fill-box; transform-origin: left center; }}
      @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
    </style>
  </defs>
  <g clip-path="url(#spc_{theme})">
    <rect width="820" height="132" fill="{p['card']}"/>
    <rect width="820" height="132" fill="url(#spg_{theme})"/>
    {disc_inner}
    <circle cx="136" cy="34" r="3.5" fill="{accent}" class="{"ld" if active else ""}"/>
    <circle cx="136" cy="34" r="3" fill="{accent}"/>
    <text x="148" y="38" fill="{accent}" font-size="11" font-weight="700" letter-spacing="1.4" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{status_label}</text>
    <text x="786" y="38" text-anchor="end" fill="{p['muted']}" font-size="11" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{right_label}</text>
    <text x="132" y="68" fill="{p['fg']}" font-size="19" font-weight="700" font-family="ui-sans-serif, system-ui, -apple-system, sans-serif">{title}</text>
    <text x="132" y="90" fill="{p['muted']}" font-size="12.5" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{artist}</text>
    {''.join(eq_bars)}
    <rect x="132" y="106" width="654" height="5" rx="2.5" fill="{p['track']}"/>
    <rect x="132" y="106" width="654" height="5" rx="2.5" fill="{accent}" opacity="{"0.95" if active else "0.45"}" class="{"pf" if active else ""}" style="{'' if active else f'transform:scaleX({prog:.2f});transform-origin:left center;'}"/>
    <rect x="0.5" y="0.5" width="819" height="131" rx="11.5" fill="none" stroke="{p['border']}"/>
  </g>
</svg>
"""


def make_roadmap_svg(cfg: dict, theme: str) -> str:
    p = PALETTES[theme]
    nodes = (cfg.get("roadmap_nodes") or [])[:5]
    coords = [(95, 74), (255, 58), (415, 82), (575, 60), (725, 76)]
    lines = []
    dots = []
    for i in range(len(nodes)):
        x, y = coords[i]
        st = nodes[i].get("status", "next")
        label = esc(clip_text(nodes[i].get("label", ""), 18))
        if i + 1 < len(nodes):
            nx, ny = coords[i + 1]
            nst = nodes[i + 1].get("status", "next")
            col = p["accent"] if st in ("done", "active") and nst != "next" else p["muted"]
            dash = "" if st == "done" and nst in ("done", "active") else 'stroke-dasharray="5 5"'
            op = "0.78" if col == p["accent"] else "0.48"
            lines.append(f'<line x1="{x}" y1="{y}" x2="{nx}" y2="{ny}" stroke="{col}" stroke-width="2" {dash} stroke-opacity="{op}"/>')
        ly = y + 32
        if st == "done":
            dots.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{p["success"]}"/><text x="{x}" y="{ly}" text-anchor="middle" fill="{p["fg"]}" font-size="12" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{label}</text>')
        elif st == "active":
            c = p["accent"] if i % 2 == 1 else p["accent2"]
            dots.append(f'<circle cx="{x}" cy="{y}" r="7" fill="{c}" class="rp"/><circle cx="{x}" cy="{y}" r="5.5" fill="{c}"/><text x="{x}" y="{ly}" text-anchor="middle" fill="{c}" font-size="12" font-weight="700" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{label}</text>')
        else:
            dots.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{p["card"]}" stroke="{p["muted"]}" stroke-width="2"/><text x="{x}" y="{ly}" text-anchor="middle" fill="{p["muted"]}" font-size="12" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{label}</text>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 132" width="820" height="132" role="img" aria-label="Learning Constellation Roadmap">
  <defs>
    <style>
      @keyframes rp {{ 0%, 100% {{ transform: scale(1); opacity: .9; }} 50% {{ transform: scale(1.6); opacity: .3; }} }}
      .rp {{ animation: rp 2.2s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
      @media (prefers-reduced-motion: reduce) {{ .rp {{ animation: none !important; opacity: 0.4; }} }}
    </style>
  </defs>
  <rect width="820" height="132" rx="12" fill="{p['card']}" stroke="{p['border']}"/>
  <text x="24" y="28" fill="{p['fg']}" font-size="13" font-weight="700" font-family="ui-sans-serif, system-ui, -apple-system, sans-serif">Learning Constellation — Journey to AI / ML</text>
  <g font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11" fill="{p['muted']}">
    <circle cx="628" cy="24" r="4" fill="{p['success']}"/><text x="637" y="28">Done</text>
    <circle cx="684" cy="24" r="4" fill="{p['accent']}"/><text x="693" y="28">Active</text>
    <circle cx="752" cy="24" r="4" fill="{p['card']}" stroke="{p['muted']}" stroke-width="1.5"/><text x="761" y="28">Next</text>
  </g>
  {''.join(lines)}
  {''.join(dots)}
</svg>
"""


def make_repos_svg(gh: dict, theme: str) -> str:
    p = PALETTES[theme]
    cards = []
    positions = [(0, 0), (418, 0), (0, 126), (418, 126)]
    for idx, repo in enumerate(gh["repos"][:4]):
        x, y = positions[idx]
        name = esc(clip_text(repo["name"], 28))
        desc = clip_text(repo["description"], 54)
        desc_line1 = esc(desc[:54])
        lang = esc(repo["language"])
        lcol = LANG_COLORS.get(repo["language"], p["accent2"])
        stars = repo["stars"]
        badge = esc(repo.get("badge", "PIN"))
        gid = f"rs_{idx}_{theme}"
        cards.append(f"""
  <g transform="translate({x}, {y})">
    <defs>
      <linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0%" stop-color="{p['accent']}" stop-opacity="0"/>
        <stop offset="50%" stop-color="{p['accent']}" stop-opacity="0.9"/>
        <stop offset="100%" stop-color="{p['accent']}" stop-opacity="0"/>
      </linearGradient>
      <clipPath id="rc_{idx}_{theme}"><rect width="402" height="112" rx="12"/></clipPath>
    </defs>
    <g clip-path="url(#rc_{idx}_{theme})">
      <rect width="402" height="112" fill="{p['card']}"/>
      <rect x="0" y="0" width="160" height="2.5" fill="url(#{gid})" class="shimmer"/>
      <text x="20" y="34" fill="{p['accent']}" font-size="14.5" font-weight="700" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{name}</text>
      <rect x="342" y="18" width="40" height="19" rx="5" fill="{p['lane']}" stroke="{p['border']}"/>
      <text x="362" y="31" text-anchor="middle" fill="{p['muted']}" font-size="10" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{badge}</text>
      <text x="20" y="62" fill="{p['muted']}" font-size="12" font-family="ui-sans-serif, system-ui, -apple-system, sans-serif">{desc_line1}</text>
      <circle cx="25" cy="91" r="4.5" fill="{lcol}"/>
      <text x="36" y="95" fill="{p['muted']}" font-size="11.5" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{lang}</text>
      <text x="382" y="95" text-anchor="end" fill="{p['muted']}" font-size="11.5" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">★ {stars}</text>
      <rect x="0.5" y="0.5" width="401" height="111" rx="11.5" fill="none" stroke="{p['border']}"/>
    </g>
  </g>""")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 238" width="820" height="238" role="img" aria-label="Featured Repositories">
  <defs>
    <style>
      @keyframes sh {{ 0% {{ transform: translateX(-160px); }} 100% {{ transform: translateX(460px); }} }}
      .shimmer {{ animation: sh 5s linear infinite; }}
      @media (prefers-reduced-motion: reduce) {{ .shimmer {{ animation: none !important; opacity: 0.4; }} }}
    </style>
  </defs>
  {''.join(cards)}
</svg>
"""


def make_creative_svg(cfg: dict, theme: str) -> str:
    p = PALETTES[theme]
    cr = cfg.get("creative", {})
    eq_bars = []
    for i in range(24):
        h = 8 + ((i * 17) % 18)
        dur = [1.2, 0.9, 1.4, 1.05, 1.3][i % 5]
        delay = [0.0, 0.2, 0.45, 0.1, 0.35][i % 5]
        col = p["accent2"] if i % 3 == 0 else p["accent"]
        eq_bars.append(
            f'<rect x="{28 + i * 21}" y="{138 - h}" width="11" height="{h}" rx="3" fill="{col}" opacity="0.74" '
            f'style="transform-box:fill-box;transform-origin:center bottom;animation:eqc {dur}s ease-in-out infinite {delay}s"/>'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 176" width="820" height="176" role="img" aria-label="Animated Creative Corner Timeline">
  <defs>
    <clipPath id="tlc_{theme}"><rect x="20" y="66" width="540" height="86" rx="8"/></clipPath>
    <style>
      @keyframes scrub {{ 0% {{ transform: translateX(0); }} 100% {{ transform: translateX(520px); }} }}
      @keyframes eqc {{ 0%, 100% {{ transform: scaleY(.32); }} 50% {{ transform: scaleY(1); }} }}
      @keyframes rd {{ 0%, 100% {{ transform: scale(1); opacity: 1; }} 50% {{ transform: scale(1.6); opacity: .45; }} }}
      .ph {{ animation: scrub 6.5s linear infinite; }}
      .rd {{ animation: rd 2s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
      @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
    </style>
  </defs>
  <rect width="820" height="176" rx="12" fill="{p['card']}" stroke="{p['border']}"/>
  <text x="24" y="34" fill="{p['fg']}" font-size="14" font-weight="700" font-family="ui-sans-serif, system-ui, -apple-system, sans-serif">{esc(cr.get("title", "Creative Corner — Editing & Capture Pipeline"))}</text>
  <text x="24" y="52" fill="{p['muted']}" font-size="11.5" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{esc(cr.get("subtitle", "DaVinci Resolve + OBS Studio"))}</text>
  <rect x="20" y="66" width="540" height="86" rx="8" fill="{p['lane']}" stroke="{p['border']}"/>
  <g clip-path="url(#tlc_{theme})">
    <rect x="28" y="76" width="138" height="22" rx="4" fill="{p['accent']}" fill-opacity="0.24" stroke="{p['accent']}"/>
    <text x="38" y="91" fill="{p['fg']}" font-size="10.5" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">INTRO.mkv</text>
    <rect x="174" y="76" width="212" height="22" rx="4" fill="{p['accent2']}" fill-opacity="0.24" stroke="{p['accent2']}"/>
    <text x="184" y="91" fill="{p['fg']}" font-size="10.5" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">screen_capture_obs.mp4</text>
    <rect x="394" y="76" width="154" height="22" rx="4" fill="{p['success']}" fill-opacity="0.2" stroke="{p['success']}"/>
    <text x="404" y="91" fill="{p['fg']}" font-size="10.5" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">color_grade.drp</text>
    {''.join(eq_bars)}
    <g class="ph"><line x1="26" y1="64" x2="26" y2="154" stroke="{p['danger']}" stroke-width="2"/><polygon points="21,64 31,64 26,72" fill="{p['danger']}"/></g>
  </g>
  <rect x="578" y="66" width="222" height="86" rx="8" fill="{p['lane']}" stroke="{p['border']}"/>
  <circle cx="598" cy="88" r="4" fill="{p['danger']}" class="rd"/><circle cx="598" cy="88" r="3.5" fill="{p['danger']}"/>
  <text x="612" y="92" fill="{p['fg']}" font-size="12" font-weight="600" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{esc(cr.get("rec_label", "OBS REC READY"))}</text>
  <text x="594" y="116" fill="{p['muted']}" font-size="11.5" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">Suite  : {esc(cr.get("suite", "DaVinci Resolve"))}</text>
  <text x="594" y="136" fill="{p['muted']}" font-size="11.5" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">Focus  : {esc(cr.get("focus", "Clean tech visuals"))}</text>
</svg>
"""


def make_youtube_svg(yt: dict, theme: str) -> str:
    p = PALETTES[theme]
    title = esc(clip_text(yt["title"], 46))
    sub = esc(clip_text(yt["subtitle"], 62))
    date_label = esc(yt["date"])
    thumb_uri = yt.get("thumb_uri")
    if thumb_uri:
        thumb_inner = (
            f'<clipPath id="ytimg_{theme}"><rect x="18" y="18" width="164" height="92" rx="8"/></clipPath>'
            f'<image href="{thumb_uri}" x="18" y="18" width="164" height="92" clip-path="url(#ytimg_{theme})" preserveAspectRatio="xMidYMid slice"/>'
            f'<rect x="18" y="18" width="164" height="92" rx="8" fill="none" stroke="{p["border"]}"/>'
            f'<circle cx="100" cy="64" r="16" fill="{p["danger"]}" fill-opacity="0.92"/><polygon points="95,55 110,64 95,73" fill="#ffffff"/>'
        )
    else:
        thumb_inner = (
            f'<rect x="18" y="18" width="164" height="92" rx="8" fill="url(#ytt_{theme})" stroke="{p["border"]}"/>'
            f'<circle cx="100" cy="64" r="19" fill="{p["danger"]}" fill-opacity="0.18" stroke="{p["danger"]}" stroke-opacity="0.7" class="yd"/>'
            f'<circle cx="100" cy="64" r="15" fill="{p["danger"]}"/><polygon points="95,55 110,64 95,73" fill="#ffffff"/>'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 128" width="820" height="128" role="img" aria-label="Latest YouTube upload card">
  <defs>
    <linearGradient id="ytt_{theme}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{p['thumb_a']}"/><stop offset="100%" stop-color="{p['thumb_b']}"/>
    </linearGradient>
    <style>
      @keyframes yp {{ 0%, 100% {{ transform: scale(1); opacity: .9; }} 50% {{ transform: scale(1.22); opacity: .45; }} }}
      .yd {{ animation: yp 2.4s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
      @media (prefers-reduced-motion: reduce) {{ .yd {{ animation: none !important; }} }}
    </style>
  </defs>
  <rect width="820" height="128" rx="12" fill="{p['card']}" stroke="{p['border']}"/>
  {thumb_inner}
  <rect x="202" y="22" width="112" height="19" rx="9.5" fill="{p['danger']}" fill-opacity="0.14" stroke="{p['danger']}" stroke-opacity="0.5"/>
  <text x="258" y="35" text-anchor="middle" fill="{p['danger']}" font-size="10" font-weight="700" letter-spacing="1" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">LATEST UPLOAD</text>
  <text x="798" y="35" text-anchor="end" fill="{p['muted']}" font-size="11" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{date_label}</text>
  <text x="202" y="68" fill="{p['fg']}" font-size="18" font-weight="700" font-family="ui-sans-serif, system-ui, -apple-system, sans-serif">{title}</text>
  <text x="202" y="92" fill="{p['muted']}" font-size="12" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{sub}</text>
  <rect x="202" y="102" width="160" height="4" rx="2" fill="{p['accent']}" fill-opacity="0.5"/>
  <rect x="368" y="102" width="90" height="4" rx="2" fill="{p['accent2']}" fill-opacity="0.35"/>
</svg>
"""


def make_activity_svg(gh: dict, theme: str) -> str:
    p = PALETTES[theme]
    cmap = {"accent": p["accent"], "accent2": p["accent2"], "success": p["success"]}
    rows = []
    for idx, (etype, repo, msg, age, cname) in enumerate(gh["events"][:3]):
        y = 58 + idx * 28
        col = cmap.get(cname, p["accent"])
        rows.append(
            f'<rect x="24" y="{y - 12}" width="46" height="17" rx="4" fill="{col}" fill-opacity="0.16" stroke="{col}" stroke-opacity="0.5"/>'
            f'<text x="47" y="{y}" text-anchor="middle" fill="{col}" font-size="10.5" font-weight="700" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{esc(etype)}</text>'
            f'<text x="84" y="{y}" fill="{p["fg"]}" font-size="12" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{esc(clip_text(repo, 30))}</text>'
            f'<text x="348" y="{y}" fill="{p["muted"]}" font-size="12" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">— {esc(clip_text(msg, 34))}</text>'
            f'<text x="796" y="{y}" text-anchor="end" fill="{p["muted"]}" font-size="11" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{esc(age)}</text>'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 132" width="820" height="132" role="img" aria-label="Recent GitHub Activity Transmission Log">
  <rect width="820" height="132" rx="12" fill="{p['card']}" stroke="{p['border']}"/>
  <text x="24" y="28" fill="{p['fg']}" font-size="13" font-weight="700" font-family="ui-sans-serif, system-ui, -apple-system, sans-serif">Transmission Log — Recent GitHub Activity</text>
  <text x="796" y="28" text-anchor="end" fill="{p['muted']}" font-size="11" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">IST · auto-synced</text>
  {''.join(rows)}
</svg>
"""


def make_stats_svg(gh: dict, theme: str) -> str:
    p = PALETTES[theme]
    segs = []
    legend = []
    cursor_x = 0.0
    total_w = 222.0
    for idx, (lang, pct, col) in enumerate(gh["languages"][:4]):
        w = max(0.0, total_w * (pct / 100.0))
        if idx == len(gh["languages"][:4]) - 1:
            w = max(0.0, total_w - cursor_x)
        segs.append(f'<rect x="{578 + cursor_x:.1f}" y="62" width="{w:.1f}" height="10" fill="{col}"/>')
        cursor_x += w
        lx = 578 + (idx % 2) * 116
        ly = 96 + (idx // 2) * 20
        legend.append(f'<circle cx="{lx + 4}" cy="{ly - 4}" r="3.5" fill="{col}"/><text x="{lx + 14}" y="{ly}" fill="{p["muted"]}" font-size="11" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{esc(clip_text(lang, 10))} {pct}%</text>')

    updated = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 144" width="820" height="144" role="img" aria-label="GitHub Telemetry and Language Radar">
  <defs>
    <clipPath id="lbar_{theme}"><rect x="578" y="62" width="222" height="10" rx="5"/></clipPath>
  </defs>
  <!-- Panel 1: Stats -->
  <rect x="0.5" y="0.5" width="262" height="143" rx="12" fill="{p['card']}" stroke="{p['border']}"/>
  <text x="20" y="30" fill="{p['accent']}" font-size="12.5" font-weight="700" font-family="ui-sans-serif, system-ui, -apple-system, sans-serif">GitHub Telemetry</text>
  <g font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12">
    <text x="20" y="58" fill="{p['muted']}">Public Repos</text><text x="242" y="58" text-anchor="end" fill="{p['fg']}">{gh['public_repos']}</text>
    <text x="20" y="80" fill="{p['muted']}">Total Stars</text><text x="242" y="80" text-anchor="end" fill="{p['fg']}">{gh['total_stars']}</text>
    <text x="20" y="102" fill="{p['muted']}">Followers</text><text x="242" y="102" text-anchor="end" fill="{p['fg']}">{gh['followers']}</text>
    <text x="20" y="124" fill="{p['muted']}">Recent Commits</text><text x="242" y="124" text-anchor="end" fill="{p['fg']}">{gh['recent_commits']}</text>
  </g>
  <!-- Panel 2: Sync Status -->
  <rect x="279.5" y="0.5" width="261" height="143" rx="12" fill="{p['card']}" stroke="{p['border']}"/>
  <text x="410" y="30" text-anchor="middle" fill="{p['accent2']}" font-size="12.5" font-weight="700" font-family="ui-sans-serif, system-ui, -apple-system, sans-serif">Live Profile Engine</text>
  <text x="410" y="76" text-anchor="middle" fill="{p['accent']}" font-size="24" font-weight="800" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{"SYNCED" if gh["live"] else "READY"}</text>
  <text x="410" y="102" text-anchor="middle" fill="{p['muted']}" font-size="11.5" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">Updated {updated} UTC</text>
  <text x="410" y="122" text-anchor="middle" fill="{p['muted']}" font-size="11" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">Self-hosted · zero downtime</text>
  <!-- Panel 3: Language Radar -->
  <rect x="558.5" y="0.5" width="261" height="143" rx="12" fill="{p['card']}" stroke="{p['border']}"/>
  <text x="578" y="30" fill="{p['accent']}" font-size="12.5" font-weight="700" font-family="ui-sans-serif, system-ui, -apple-system, sans-serif">Language Radar</text>
  <rect x="578" y="62" width="222" height="10" rx="5" fill="{p['track']}"/>
  <g clip-path="url(#lbar_{theme})">{''.join(segs)}</g>
  {''.join(legend)}
</svg>
"""


def make_footer_svg(cfg: dict, theme: str) -> str:
    p = PALETTES[theme]
    quotes = cfg.get("daily_quotes") or ["Small daily commits compound into extraordinary systems."]
    day_idx = dt.datetime.now(dt.timezone.utc).timetuple().tm_yday % len(quotes)
    quote = esc(f'"{clip_text(quotes[day_idx], 74)}"')
    tagline = esc(cfg.get("footer_tagline", "THANKS FOR VISITING · KEEP LEARNING & SHIPPING"))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 112" width="820" height="112" role="img" aria-label="Drifting Cosmic Footer Wave">
  <defs>
    <clipPath id="ftc_{theme}"><rect width="820" height="112" rx="12"/></clipPath>
    <style>
      @keyframes wd {{ 0% {{ transform: translateX(0); }} 100% {{ transform: translateX(-410px); }} }}
      .w1 {{ animation: wd 10s linear infinite; }}
      .w2 {{ animation: wd 15s linear infinite reverse; }}
      @media (prefers-reduced-motion: reduce) {{ .w1, .w2 {{ animation: none !important; }} }}
    </style>
  </defs>
  <g clip-path="url(#ftc_{theme})">
    <rect width="820" height="112" fill="{p['footer_bg']}"/>
    <g class="w1" opacity="{p['wave_a']}"><path d="M0,58 C102,28 205,88 308,58 C410,28 512,88 615,58 C718,28 820,88 922,58 C1025,28 1128,88 1230,58 L1230,112 L0,112 Z" fill="{p['accent']}"/></g>
    <g class="w2" opacity="{p['wave_b']}"><path d="M0,68 C102,92 205,38 308,68 C410,92 512,38 615,68 C718,92 820,38 922,68 C1025,92 1128,38 1230,68 L1230,112 L0,112 Z" fill="{p['accent2']}"/></g>
    <text x="410" y="34" text-anchor="middle" fill="{p['fg']}" font-size="13" font-style="italic" font-family="ui-sans-serif, system-ui, -apple-system, sans-serif">{quote}</text>
    <text x="410" y="54" text-anchor="middle" fill="{p['accent']}" font-size="10.5" letter-spacing="1.6" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">DAILY COSMIC BYTE · ROTATES VIA GITHUB ACTIONS</text>
    <text x="410" y="92" text-anchor="middle" fill="{p['muted']}" font-size="11" letter-spacing="2" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{tagline}</text>
    <rect x="0.5" y="0.5" width="819" height="111" rx="11.5" fill="none" stroke="{p['border']}"/>
  </g>
</svg>
"""


def main() -> None:
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    username = os.environ.get("GITHUB_USERNAME") or cfg.get("username", "CodeWithAN5H")
    cfg["username"] = username

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    gh = fetch_github_data(username, cfg.get("featured_repos") or [])
    yt = fetch_youtube_latest(cfg.get("youtube") or {})
    sp = fetch_spotify_track(cfg.get("spotify") or {})

    for theme in ("dark", "light"):
        (ASSETS_DIR / f"header-{theme}.svg").write_text(make_header_svg(cfg, gh, theme), encoding="utf-8")
        (ASSETS_DIR / f"divider-{theme}.svg").write_text(make_divider_svg(theme, slow=False), encoding="utf-8")
        (ASSETS_DIR / f"divider-slow-{theme}.svg").write_text(make_divider_svg(theme, slow=True), encoding="utf-8")
        (ASSETS_DIR / f"neofetch-{theme}.svg").write_text(make_neofetch_svg(cfg, gh, theme), encoding="utf-8")
        (ASSETS_DIR / f"spotify-{theme}.svg").write_text(make_spotify_svg(sp, theme), encoding="utf-8")
        (ASSETS_DIR / f"roadmap-{theme}.svg").write_text(make_roadmap_svg(cfg, theme), encoding="utf-8")
        (ASSETS_DIR / f"repos-{theme}.svg").write_text(make_repos_svg(gh, theme), encoding="utf-8")
        (ASSETS_DIR / f"creative-{theme}.svg").write_text(make_creative_svg(cfg, theme), encoding="utf-8")
        (ASSETS_DIR / f"youtube-{theme}.svg").write_text(make_youtube_svg(yt, theme), encoding="utf-8")
        (ASSETS_DIR / f"activity-{theme}.svg").write_text(make_activity_svg(gh, theme), encoding="utf-8")
        (ASSETS_DIR / f"stats-{theme}.svg").write_text(make_stats_svg(gh, theme), encoding="utf-8")
        (ASSETS_DIR / f"footer-{theme}.svg").write_text(make_footer_svg(cfg, theme), encoding="utf-8")

    meta = {
        "updated_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "github_live": gh["live"],
        "youtube_live": yt["live"],
        "youtube_url": yt["url"],
        "spotify_live": sp["live"],
        "spotify_url": sp["url"],
    }
    (ASSETS_DIR / "latest_meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(f"Generated 24 SVG assets + latest_meta.json (github_live={gh['live']}, yt_live={yt['live']}, sp_live={sp['live']})")


if __name__ == "__main__":
    main()
