# CodeWithAN5H.github.io

> **Student • Builder • Gamer** — Project showcase for DSA, ML, Linux & Game Dev

This is the source for my GitHub Pages portfolio site: **[codewithan5h.github.io](https://codewithan5h.github.io)**

Built with **Jekyll** + **Chirpy theme** — dark mode first, gamer aesthetic (cyan/green accents).

---

## Structure

```
├── _config.yml              # Site configuration
├── _data/
│   └── projects.yml         # Project data (single source of truth)
├── _projects/               # Project collection pages
├── _posts/                  # Blog posts (future)
├── assets/
│   ├── css/custom.css       # Custom theme overrides
│   ├── js/custom.js         # Custom JavaScript
│   └── images/              # Avatars, thumbnails, OG image
├── index.html               # Home page
├── projects.html            # Filterable project grid
├── about.html               # Timeline, skills radar, roadmap
├── contact.html             # Contact form + links
└── DEPLOYMENT.md            # Deployment guide
```

---

## Quick Start

### Local Development

```bash
# Prerequisites: Ruby 3.1+, Bundler
gem install bundler jekyll

# Install dependencies
bundle install

# Serve locally with live reload
bundle exec jekyll serve --livereload
# → http://localhost:4000
```

### With Docker

```bash
docker run --rm -v "$PWD:/srv/jekyll" -p 4000:4000 jekyll/jekyll:4 jekyll serve --livereload
```

---

## Adding Projects

1. **Add entry to `_data/projects.yml`** — follow the existing schema
2. **Create `_projects/your-slug.md`** — front matter matches YAML entry
3. **Add thumbnail** to `assets/images/your-slug.png` (600×375 recommended)
4. **Set `featured: true`** for up to 3 projects on home page

---

## Customization

### Colors

Edit CSS custom properties in `assets/css/custom.css`:

```css
:root {
  --accent-cyan: #00d4ff;
  --accent-green: #00ff88;
  /* ... */
}
```

### Content

- **Home hero**: Edit `index.html` front matter / hero section
- **About page**: Edit `about.html` — timeline, radar data, roadmap
- **Contact form**: Update Formspree endpoint in `contact.html`

---

## Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for full instructions.

**TL;DR:**

```bash
# Push to CodeWithAN5H.github.io repo
git push origin main

# Enable Pages in Settings → Pages → "Deploy from branch" → main
# Site lives at https://codewithan5h.github.io
```

---

## Tech Stack

- **Framework**: Jekyll (native GitHub Pages)
- **Theme**: [Chirpy](https://github.com/cotes2020/jekyll-theme-chirpy) v7
- **Styling**: Custom CSS with CSS variables, glassmorphism, gamer accents
- **JS**: Vanilla ES6 modules, IntersectionObserver, Chart.js (radar)
- **Deploy**: GitHub Actions (built-in)

---

## License

MIT License — feel free to fork and customize for your own portfolio.

---

## Connect

- **GitHub**: [@CodeWithAN5H](https://github.com/CodeWithAN5H)
- **Portfolio**: [codewithan5h.github.io](https://codewithan5h.github.io)
- **Email**: anshsingh411k@gmail.com