/**
 * Vercel Serverless Function — Browser-only Spotify OAuth callback.
 *
 * Exchanges the authorization code for a SPOTIFY_REFRESH_TOKEN and displays it
 * privately in the browser (no-store, never logged). Automatically disables
 * itself once SPOTIFY_REFRESH_TOKEN is set in Vercel.
 */

import crypto from "node:crypto";

function esc(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function htmlPage(title, bodyHtml) {
  return `<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>${title}</title>
  <style>
    body { margin: 0; min-height: 100vh; display: grid; place-items: center; background: #050a14; color: #e6f1fb; font-family: ui-sans-serif, system-ui, -apple-system, sans-serif; padding: 24px; }
    .card { max-width: 600px; width: 100%; background: #0b1220; border: 1px solid #1e324a; border-radius: 16px; padding: 28px; box-sizing: border-box; }
    h1 { margin: 0 0 10px; font-size: 20px; color: #38bdf8; }
    .ok { color: #34d399; }
    .err { color: #f43f5e; }
    p, li { color: #9ab3cc; font-size: 14px; line-height: 1.6; }
    code { background: #111b2e; color: #bae6fd; padding: 2px 6px; border-radius: 6px; font-size: 13px; }
    textarea { width: 100%; box-sizing: border-box; min-height: 88px; margin: 12px 0; padding: 12px; border-radius: 10px; border: 1px solid #253a56; background: #070d18; color: #e0f2fe; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 13px; resize: vertical; }
    button { background: #0284c7; color: #fff; border: 0; border-radius: 8px; padding: 9px 16px; font-size: 13px; font-weight: 600; cursor: pointer; }
    button:hover { background: #0369a1; }
    ol { padding-left: 20px; margin: 16px 0 0; }
  </style>
</head>
<body><main class="card">${bodyHtml}</main></body>
</html>`;
}

function parseCookies(header) {
  const out = {};
  if (!header) return out;
  for (const part of String(header).split(";")) {
    const idx = part.indexOf("=");
    if (idx === -1) continue;
    const key = part.slice(0, idx).trim();
    const val = part.slice(idx + 1).trim();
    out[key] = decodeURIComponent(val);
  }
  return out;
}

function safeEqual(a, b) {
  const bufA = Buffer.from(String(a || ""));
  const bufB = Buffer.from(String(b || ""));
  if (bufA.length !== bufB.length || bufA.length === 0) return false;
  return crypto.timingSafeEqual(bufA, bufB);
}

function getBaseUrl(req) {
  const host = req.headers["x-forwarded-host"] || req.headers.host || "localhost:3000";
  const protoHeader = req.headers["x-forwarded-proto"];
  const proto = protoHeader ? String(protoHeader).split(",")[0].trim() : host.startsWith("localhost") || host.startsWith("127.0.0.1") ? "http" : "https";
  return `${proto}://${host}`;
}

export default async function handler(req, res) {
  res.setHeader("Cache-Control", "no-store");
  res.setHeader("Content-Type", "text/html; charset=utf-8");

  if (process.env.SPOTIFY_REFRESH_TOKEN) {
    return res.status(403).send(
      htmlPage(
        "Spotify Already Configured",
        "<h1 class=\"ok\">Already connected ✓</h1><p><code>SPOTIFY_REFRESH_TOKEN</code> is already configured, so this callback endpoint is disabled for security.</p>"
      )
    );
  }

  const clientId = process.env.SPOTIFY_CLIENT_ID;
  const clientSecret = process.env.SPOTIFY_CLIENT_SECRET;
  if (!clientId || !clientSecret) {
    return res.status(500).send(
      htmlPage(
        "Missing Spotify Env Vars",
        "<h1 class=\"err\">Missing Environment Variables</h1><p>Set <code>SPOTIFY_CLIENT_ID</code> and <code>SPOTIFY_CLIENT_SECRET</code> in Vercel and redeploy.</p>"
      )
    );
  }

  const cookies = parseCookies(req.headers.cookie);
  const queryState = req.query?.state;
  const code = req.query?.code;
  const oauthError = req.query?.error;

  const baseUrl = getBaseUrl(req);
  const isSecure = baseUrl.startsWith("https://");
  res.setHeader(
    "Set-Cookie",
    `spotify_oauth_state=; HttpOnly; SameSite=Lax; Path=/api/spotify-callback; Max-Age=0${isSecure ? "; Secure" : ""}`
  );

  if (oauthError) {
    return res.status(400).send(
      htmlPage(
        "Spotify Authorization Cancelled",
        `<h1 class="err">Authorization failed</h1><p>Spotify returned: <code>${esc(oauthError)}</code>. Close this tab or retry <code>/api/spotify-login</code>.</p>`
      )
    );
  }

  if (!code || !safeEqual(queryState, cookies.spotify_oauth_state)) {
    return res.status(400).send(
      htmlPage(
        "Invalid OAuth State",
        "<h1 class=\"err\">Invalid or expired session</h1><p>Start fresh from <code>/api/spotify-login</code> in the same browser tab.</p>"
      )
    );
  }

  const redirectUri = `${baseUrl}/api/spotify-callback`;
  const basic = Buffer.from(`${clientId}:${clientSecret}`).toString("base64");

  try {
    const tokenResp = await fetch("https://accounts.spotify.com/api/token", {
      method: "POST",
      headers: {
        Authorization: `Basic ${basic}`,
        "Content-Type": "application/x-www-form-urlencoded",
      },
      body: new URLSearchParams({
        grant_type: "authorization_code",
        code: String(code),
        redirect_uri: redirectUri,
      }),
    });

    const data = await tokenResp.json();
    if (!tokenResp.ok || !data.refresh_token) {
      return res.status(400).send(
        htmlPage(
          "Spotify Token Exchange Failed",
          `<h1 class="err">Could not get refresh token</h1><p>Check that your Spotify Redirect URI matches exactly: <code>${esc(redirectUri)}</code></p><p>Spotify error: <code>${esc(data.error_description || data.error || "unknown")}</code></p>`
        )
      );
    }

    const safeToken = esc(data.refresh_token);
    return res.status(200).send(
      htmlPage(
        "Spotify Connected!",
        `<h1 class="ok">Spotify token ready ✓</h1>
         <p>Copy the value below and add it to Vercel as <code>SPOTIFY_REFRESH_TOKEN</code> (do not paste it in chat or commit it to GitHub):</p>
         <textarea id="tok" readonly>${safeToken}</textarea>
         <button type="button" onclick="navigator.clipboard.writeText(document.getElementById('tok').value);this.textContent='Copied ✓';">Copy token</button>
         <ol>
           <li>Open your Vercel project → <strong>Settings → Environment Variables</strong>.</li>
           <li>Add <code>SPOTIFY_REFRESH_TOKEN</code> with the copied value → click <strong>Save</strong>.</li>
           <li>Go to <strong>Deployments</strong> → click <strong>Redeploy</strong> (this also locks this setup page automatically).</li>
           <li>Share only your public Vercel URL (e.g. <code>https://your-app.vercel.app</code>) to wire it into <code>README.md</code>.</li>
         </ol>`
      )
    );
  } catch {
    return res.status(502).send(
      htmlPage(
        "Network Error",
        "<h1 class=\"err\">Could not reach Spotify</h1><p>Please try <code>/api/spotify-login</code> again in a moment.</p>"
      )
    );
  }
}
