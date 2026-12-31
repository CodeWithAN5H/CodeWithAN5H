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

## 4. Connect Spotify Now Playing (pick Option A or Option B)

1. Go to [Spotify Developer Dashboard](https://developer.spotify.com/dashboard) → **Create App**.
2. Add Redirect URI: `http://127.0.0.1:8888/callback`.
3. Copy your **Client ID** and **Client Secret**.
4. Run this helper locally on your computer (never paste secrets in chat!):
   ```bash
   python3 scripts/get_spotify_token.py
   ```
5. Copy the printed `SPOTIFY_REFRESH_TOKEN`.

### Option A — True Real-Time Playback (Vercel, free)
1. Import this repo into [Vercel](https://vercel.com/).
2. Add Environment Variables: `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET`, `SPOTIFY_REFRESH_TOKEN`.
3. Deploy! In `README.md`, replace `./assets/spotify-dark.svg` and `./assets/spotify-light.svg` with:
   - `https://<your-app>.vercel.app/api/spotify?theme=dark`
   - `https://<your-app>.vercel.app/api/spotify?theme=light`

### Option B — Zero Hosting (GitHub Actions "Last Played")
1. Go to **Repo Settings → Secrets and variables → Actions**.
2. Add Repository Secrets: `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET`, `SPOTIFY_REFRESH_TOKEN`.
3. Re-run **Update Cosmic Profile SVGs** — `assets/spotify-*.svg` updates automatically!
