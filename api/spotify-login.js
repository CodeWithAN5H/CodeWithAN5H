/**
 * Vercel Serverless Function — Browser-only Spotify OAuth start (zero local PC/terminal).
 *
 * Security:
 *   - Automatically disables itself once SPOTIFY_REFRESH_TOKEN is configured.
 *   - Requests read-only playback scopes only.
 *   - Sets a random HttpOnly CSRF state cookie verified in /api/spotify-callback.
 */

import crypto from "node:crypto";

const SCOPES = "user-read-currently-playing user-read-recently-played";

function htmlPage(title, bodyHtml) {
  return `<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>${title}</title>
  <style>
    body { margin: 0; min-height: 100vh; display: grid; place-items: center; background: #050a14; color: #e6f1fb; font-family: ui-sans-serif, system-ui, -apple-system, sans-serif; padding: 24px; }
    .card { max-width: 560px; width: 100%; background: #0b1220; border: 1px solid #1e324a; border-radius: 16px; padding: 28px; box-sizing: border-box; }
    h1 { margin: 0 0 10px; font-size: 20px; color: #38bdf8; }
    p, li { color: #9ab3cc; font-size: 14px; line-height: 1.6; }
    code { background: #111b2e; color: #bae6fd; padding: 2px 6px; border-radius: 6px; font-size: 13px; }
  </style>
</head>
<body><main class="card">${bodyHtml}</main></body>
</html>`;
}

function getBaseUrl(req) {
  const host = req.headers["x-forwarded-host"] || req.headers.host || "localhost:3000";
  const protoHeader = req.headers["x-forwarded-proto"];
  const proto = protoHeader ? String(protoHeader).split(",")[0].trim() : host.startsWith("localhost") || host.startsWith("127.0.0.1") ? "http" : "https";
  return `${proto}://${host}`;
}

export default function handler(req, res) {
  res.setHeader("Cache-Control", "no-store");

  if (process.env.SPOTIFY_REFRESH_TOKEN) {
    res.setHeader("Content-Type", "text/html; charset=utf-8");
    return res.status(403).send(
      htmlPage(
        "Spotify Already Configured",
        "<h1>Already connected ✓</h1><p><code>SPOTIFY_REFRESH_TOKEN</code> is already set on Vercel, so this setup endpoint is locked for security.</p><p>To reconnect, remove <code>SPOTIFY_REFRESH_TOKEN</code> in Vercel Environment Variables and redeploy.</p>"
      )
    );
  }

  const clientId = process.env.SPOTIFY_CLIENT_ID;
  const clientSecret = process.env.SPOTIFY_CLIENT_SECRET;
  if (!clientId || !clientSecret) {
    res.setHeader("Content-Type", "text/html; charset=utf-8");
    return res.status(500).send(
      htmlPage(
        "Missing Spotify Env Vars",
        "<h1>Missing Environment Variables</h1><p>Add both <code>SPOTIFY_CLIENT_ID</code> and <code>SPOTIFY_CLIENT_SECRET</code> in Vercel → <strong>Settings → Environment Variables</strong>, then redeploy and open this page again.</p>"
      )
    );
  }

  const baseUrl = getBaseUrl(req);
  const redirectUri = `${baseUrl}/api/spotify-callback`;
  const state = crypto.randomBytes(16).toString("hex");
  const isSecure = baseUrl.startsWith("https://");

  res.setHeader(
    "Set-Cookie",
    `spotify_oauth_state=${state}; HttpOnly; SameSite=Lax; Path=/api/spotify-callback; Max-Age=600${isSecure ? "; Secure" : ""}`
  );

  const authUrl = new URL("https://accounts.spotify.com/authorize");
  authUrl.searchParams.set("client_id", clientId);
  authUrl.searchParams.set("response_type", "code");
  authUrl.searchParams.set("redirect_uri", redirectUri);
  authUrl.searchParams.set("scope", SCOPES);
  authUrl.searchParams.set("state", state);

  res.setHeader("Location", authUrl.toString());
  return res.status(302).end();
}
