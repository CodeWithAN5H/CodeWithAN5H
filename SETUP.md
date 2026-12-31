# Quick Setup Guide — `CodeWithAN5H/CodeWithAN5H`

Everything in this repo is ready to push to `github.com/CodeWithAN5H/CodeWithAN5H`.

## 1. Push to GitHub
This branch is cleanly layered on top of your existing `main` commit (preserving your Jekyll site files: `_config.yml`, `index.html`, `about.html`, `projects.html`, `contact.html`, `_data`, `_projects`, and `assets/css|images|js`).
```bash
git push origin main
```

## 2. Enable GitHub Actions (required for live stats, YouTube RSS, daily quotes & cyan Snake)
1. Open **Repo Settings → Actions → General → Workflow permissions**.
2. Select **Read and write permissions** → click **Save**.
3. Open the **Actions** tab and run both workflows manually once:
   - **Update Cosmic Profile SVGs** (refreshes `assets/*.svg` every 6 hours)
   - **Generate Cosmic Contribution Snake** (creates the `output` branch daily)

## 3. Customize your info (one file!)
Edit [`profile_config.json`](profile_config.json):
- `name`, `badge_status`, `hero_roles` (4 cycling lines in the hero banner)
- `neofetch` (`os`, `status`, `tools`, `goal`, progress bars)
- `featured_repos`: add up to 4 exact repo names to pin them (leave `[]` to auto-pick your best repos)
- `youtube.channel_id`: paste your `UC...` channel ID so `#4` pulls your latest upload thumbnail & title automatically via RSS (no API key needed!)
- `daily_quotes`: edit or add lines that rotate daily in the footer wave (`#8`)
- Update the social badge URLs in `README.md` with your real YouTube / LinkedIn / X / Email / Portfolio links

## 4. Connect Live Spotify Now Playing (Zero PC / Browser-Only!)

### Recommended — Browser-Only Real-Time Setup (Vercel, free)
1. Go to [Vercel](https://vercel.com/) → **Add New → Project** → import **`CodeWithAN5H/CodeWithAN5H`** → click **Deploy** (note your URL, e.g. `https://your-app.vercel.app`).
2. Go to [Spotify Developer Dashboard](https://developer.spotify.com/dashboard) → **Create App**:
   - Name/description: anything (e.g. `CodeWithAN5H Profile`)
   - Redirect URI: **`https://your-app.vercel.app/api/spotify-callback`** *(exact match!)*
   - Tick **Web API** → click **Save** → copy **Client ID** and **Client Secret**.
3. Back in Vercel → **Settings → Environment Variables**, add:
   - `SPOTIFY_CLIENT_ID`
   - `SPOTIFY_CLIENT_SECRET`
   Then click **Deployments → Redeploy**.
4. Open **`https://your-app.vercel.app/api/spotify-login`** in your browser → click **Agree** → click **Copy token**.
5. Add **`SPOTIFY_REFRESH_TOKEN`** in Vercel → **Settings → Environment Variables** → **Redeploy** *(this automatically locks the login page too!)*.
6. Swap `./assets/spotify-dark.svg` & `./assets/spotify-light.svg` in `README.md` with:
   - `https://your-app.vercel.app/api/spotify?theme=dark`
   - `https://your-app.vercel.app/api/spotify?theme=light`

*(Optional alternative: if you prefer not to use Vercel, you can generate `SPOTIFY_REFRESH_TOKEN` locally with `python3 scripts/get_spotify_token.py` and store all 3 values as GitHub Repository Secrets for scheduled Actions updates.)*
