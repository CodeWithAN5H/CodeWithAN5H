/**
 * Vercel Serverless Function — Real-time Cosmic Dark/Light Spotify Now Playing SVG.
 *
 * Environment variables required on Vercel (never commit secrets!):
 *   SPOTIFY_CLIENT_ID
 *   SPOTIFY_CLIENT_SECRET
 *   SPOTIFY_REFRESH_TOKEN
 *
 * Query params:
 *   ?theme=dark|light  (defaults to dark)
 */

const PALETTES = {
  dark: {
    card: "#0b1220",
    border: "#1e324a",
    fg: "#e6f1fb",
    muted: "#7b93ad",
    accent: "#38bdf8",
    spotify: "#1DB954",
    track: "#17253a",
    glowOp: "0.22",
  },
  light: {
    card: "#ffffff",
    border: "#cbd8e6",
    fg: "#0f172a",
    muted: "#64748b",
    accent: "#0284c7",
    spotify: "#16a34a",
    track: "#e2e8f0",
    glowOp: "0.14",
  },
};

function esc(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function clip(value, maxLen) {
  const s = String(value ?? "").replace(/\s+/g, " ").trim();
  return s.length <= maxLen ? s : s.slice(0, maxLen - 1).trimEnd() + "…";
}

async function getAccessToken() {
  const cid = process.env.SPOTIFY_CLIENT_ID;
  const csec = process.env.SPOTIFY_CLIENT_SECRET;
  const rtok = process.env.SPOTIFY_REFRESH_TOKEN;
  if (!cid || !csec || !rtok) return null;

  const basic = Buffer.from(`${cid}:${csec}`).toString("base64");
  const resp = await fetch("https://accounts.spotify.com/api/token", {
    method: "POST",
    headers: {
      Authorization: `Basic ${basic}`,
      "Content-Type": "application/x-www-form-urlencoded",
    },
    body: new URLSearchParams({
      grant_type: "refresh_token",
      refresh_token: rtok,
    }),
  });
  if (!resp.ok) return null;
  const data = await resp.json();
  return data.access_token || null;
}

async function toDataUri(url) {
  if (!url) return null;
  try {
    const resp = await fetch(url);
    if (!resp.ok) return null;
    const ctype = (resp.headers.get("content-type") || "image/jpeg").split(";")[0];
    const buf = Buffer.from(await resp.arrayBuffer());
    return `data:${ctype};base64,${buf.toString("base64")}`;
  } catch {
    return null;
  }
}

async function fetchTrack(token) {
  if (!token) {
    return {
      live: false,
      playing: false,
      title: "Connect Spotify env vars on Vercel",
      artist: "SPOTIFY_CLIENT_ID · SECRET · REFRESH_TOKEN",
      progress: 1,
      artUri: null,
    };
  }
  const headers = { Authorization: `Bearer ${token}` };

  const nowResp = await fetch("https://api.spotify.com/v1/me/player/currently-playing", { headers });
  if (nowResp.status === 200) {
    const data = await nowResp.json();
    const item = data?.item;
    if (item) {
      const artists = (item.artists || []).map((a) => a.name).join(", ") || "Unknown Artist";
      const images = item.album?.images || [];
      const artUrl = images[images.length - 1]?.url || images[0]?.url;
      const dur = Math.max(1, item.duration_ms || 1);
      const prog = Math.min(1, Math.max(0.05, (data.progress_ms || 0) / dur));
      return {
        live: true,
        playing: Boolean(data.is_playing),
        title: item.name || "Unknown Track",
        artist: artists,
        progress: prog,
        artUri: await toDataUri(artUrl),
      };
    }
  }

  const recResp = await fetch("https://api.spotify.com/v1/me/player/recently-played?limit=1", { headers });
  if (recResp.ok) {
    const data = await recResp.json();
    const item = data?.items?.[0]?.track;
    if (item) {
      const artists = (item.artists || []).map((a) => a.name).join(", ") || "Unknown Artist";
      const images = item.album?.images || [];
      const artUrl = images[images.length - 1]?.url || images[0]?.url;
      return {
        live: true,
        playing: false,
        title: item.name || "Recently Played",
        artist: artists,
        progress: 1,
        artUri: await toDataUri(artUrl),
      };
    }
  }

  return {
    live: false,
    playing: false,
    title: "Nothing playing right now",
    artist: "Listening radar standing by",
    progress: 1,
    artUri: null,
  };
}

function renderSvg(track, theme) {
  const p = PALETTES[theme === "light" ? "light" : "dark"];
  const active = track.live && track.playing;
  const accent = active ? p.spotify : p.muted;
  const status = active
    ? "NOW PLAYING ON SPOTIFY"
    : track.live
      ? "LAST PLAYED ON SPOTIFY"
      : "SPOTIFY · STANDBY";
  const rightLabel = active ? "LIVE" : track.live ? "RECENT" : "IDLE";

  const eq = Array.from({ length: 16 }, (_, i) => {
    const h = active ? 10 + ((i * 13) % 18) : 5;
    const dur = [1.2, 0.9, 1.4, 1.05, 1.3][i % 5];
    const delay = [0.0, 0.2, 0.45, 0.1, 0.35][i % 5];
    const anim = active
      ? `style="transform-box:fill-box;transform-origin:center bottom;animation:eqb ${dur}s ease-in-out infinite ${delay}s"`
      : "";
    return `<rect x="${608 + i * 11}" y="${86 - h}" width="5.5" height="${h}" rx="2.75" fill="${accent}" opacity="${active ? "0.92" : "0.45"}" ${anim}/>`;
  }).join("");

  const disc = track.artUri
    ? `<clipPath id="spArt_${theme}"><circle cx="68" cy="66" r="42"/></clipPath>
       <circle cx="68" cy="66" r="44" fill="none" stroke="${accent}" stroke-width="2" stroke-opacity="0.75"/>
       <g class="${active ? "vspin" : ""}">
         <image href="${track.artUri}" x="26" y="24" width="84" height="84" clip-path="url(#spArt_${theme})" preserveAspectRatio="xMidYMid slice"/>
         <circle cx="68" cy="66" r="8" fill="${p.card}"/>
       </g>`
    : `<g transform="translate(68,66)"><g class="${active ? "vspin" : ""}">
         <circle r="44" fill="url(#dgrad_${theme})" stroke="${accent}" stroke-width="1.8" stroke-opacity="0.75"/>
         <circle r="34" fill="none" stroke="${p.accent}" stroke-opacity="0.24" stroke-width="1"/>
         <circle r="24" fill="none" stroke="${p.accent}" stroke-opacity="0.24" stroke-width="1"/>
         <circle r="15" fill="${accent}" fill-opacity="0.9"/>
         <line x1="0" y1="-44" x2="0" y2="-32" stroke="#ffffff" stroke-opacity="0.45" stroke-width="1.5"/>
         <circle r="5" fill="${p.card}"/>
       </g></g>`;

  const prog = Number(track.progress || 0.3).toFixed(2);
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 132" width="820" height="132" role="img" aria-label="Spotify status">
  <defs>
    <radialGradient id="spg_${theme}" cx="12%" cy="50%" r="40%">
      <stop offset="0%" stop-color="${active ? p.spotify : p.accent}" stop-opacity="${p.glowOp}"/>
      <stop offset="100%" stop-color="${p.card}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="dgrad_${theme}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0f172a"/><stop offset="50%" stop-color="#1e293b"/><stop offset="100%" stop-color="${p.accent}"/>
    </linearGradient>
    <clipPath id="spc_${theme}"><rect width="820" height="132" rx="12"/></clipPath>
    <style>
      @keyframes vspin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
      @keyframes eqb { 0%, 100% { transform: scaleY(.32); } 50% { transform: scaleY(1); } }
      @keyframes pld { 0%, 100% { transform: scale(1); opacity: 1; } 50% { transform: scale(1.65); opacity: .4; } }
      @keyframes prog { 0% { transform: scaleX(${prog}); } 100% { transform: scaleX(0.98); } }
      .vspin { animation: vspin 8s linear infinite; transform-box: fill-box; transform-origin: center; }
      .ld { animation: pld 2s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
      .pf { animation: prog 22s linear infinite; transform-box: fill-box; transform-origin: left center; }
      @media (prefers-reduced-motion: reduce) { * { animation: none !important; } }
    </style>
  </defs>
  <g clip-path="url(#spc_${theme})">
    <rect width="820" height="132" fill="${p.card}"/>
    <rect width="820" height="132" fill="url(#spg_${theme})"/>
    ${disc}
    <circle cx="136" cy="34" r="3.5" fill="${accent}" class="${active ? "ld" : ""}"/>
    <circle cx="136" cy="34" r="3" fill="${accent}"/>
    <text x="148" y="38" fill="${accent}" font-size="11" font-weight="700" letter-spacing="1.4" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">${status}</text>
    <text x="786" y="38" text-anchor="end" fill="${p.muted}" font-size="11" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">${rightLabel}</text>
    <text x="132" y="68" fill="${p.fg}" font-size="19" font-weight="700" font-family="ui-sans-serif, system-ui, -apple-system, sans-serif">${esc(clip(track.title, 36))}</text>
    <text x="132" y="90" fill="${p.muted}" font-size="12.5" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">${esc(clip(track.artist, 46))}</text>
    ${eq}
    <rect x="132" y="106" width="654" height="5" rx="2.5" fill="${p.track}"/>
    <rect x="132" y="106" width="654" height="5" rx="2.5" fill="${accent}" opacity="${active ? "0.95" : "0.45"}" class="${active ? "pf" : ""}" style="${active ? "" : `transform:scaleX(${prog});transform-origin:left center;`}"/>
    <rect x="0.5" y="0.5" width="819" height="131" rx="11.5" fill="none" stroke="${p.border}"/>
  </g>
</svg>`;
}

export default async function handler(req, res) {
  const theme = req.query?.theme === "light" ? "light" : "dark";
  try {
    const token = await getAccessToken();
    const track = await fetchTrack(token);
    res.setHeader("Content-Type", "image/svg+xml; charset=utf-8");
    res.setHeader("Cache-Control", "s-maxage=15, stale-while-revalidate=30");
    return res.status(200).send(renderSvg(track, theme));
  } catch {
    res.setHeader("Content-Type", "image/svg+xml; charset=utf-8");
    res.setHeader("Cache-Control", "no-store");
    return res.status(200).send(
      renderSvg(
        {
          live: false,
          playing: false,
          title: "Spotify temporarily unavailable",
          artist: "Retrying shortly",
          progress: 1,
          artUri: null,
        },
        theme
      )
    );
  }
}
