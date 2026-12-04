# GitHub Profile + Pages Portfolio — Build Plan

**Goal:** Build from scratch a professional project showcase for a student/learner (gamer aesthetic, dark-mode-first) with:
1. **Profile README** — `CodeWithAN5H/CodeWithAN5H` repo
2. **GitHub Pages site** — `CodeWithAN5H.github.io` via Jekyll + Chirpy theme

---

## 1. Repository Setup

| Repo | Purpose | Visibility |
|------|---------|------------|
| `CodeWithAN5H/CodeWithAN5H` | Profile README only | Public |
| `CodeWithAN5H/CodeWithAN5H.github.io` | Jekyll site source | Public |

> **Note:** GitHub Pages sites live in `<username>.github.io` repo. The profile README lives in `<username>/<username>`.

---

## 2. Profile README (`CodeWithAN5H/CodeWithAN5H/README.md`)

**Structure:**
- Hero: Name + "Student • Builder • Gamer" + typing tagline (DSA, ML, Linux, Game Dev)
- **3 Pinned Projects** (cards with: name, 1-line desc, tech badges, link)
- Tech Stack: grouped badges (Languages, Frameworks, Tools, Learning)
- GitHub Stats: contributions graph + streak (compact)
- Footer: Links (GitHub, Discord, Email, YouTube/Twitch if applicable)

**Style:** Dark, compact, gamer-accent (neon green/cyan), terminal-flair optional.

---

## 3. Jekyll Site (`CodeWithAN5H.github.io`)

### Theme: Chirpy (v7.x)
- Dark mode default, clean light toggle
- Built-in: categories, tags, search, TOC, related posts, comments (Giscus/Utterances)
- Project layout support via collections

### Site Structure
```
├── _config.yml           # Site config
├── _data/
│   └── projects.yml      # Project metadata (source of truth)
├── _projects/            # Collection: individual project pages
├── _posts/               # Blog posts (optional, for later)
├── assets/
│   ├── images/           # Project screenshots, og:image
│   └── css/              # Custom overrides
├── index.html            # Home: hero + 3 featured projects + latest post
├── projects.html         # Filterable grid (all projects)
├── about.html            # Timeline, skills radar, learning roadmap
├── contact.html          # Links + email form (Formspree)
└── 404.html              # Custom 404
```

### Project Schema (`_data/projects.yml`)
```yaml
- slug: project-slug
  title: "Project Name"
  tagline: "One-liner for cards"
  description: "Longer description for project page"
  thumbnail: "/assets/images/project-slug.png"
  tech: [Python, PyTorch, Linux]
  category: "ML"  # ML | DSA | Linux | GameDev | Tools
  featured: true   # Shows on home page
  links:
    github: "https://github.com/CodeWithAN5H/..."
    demo: "https://..."
    video: "https://youtube.com/..."
  status: "completed"  # completed | in-progress | archived
  date: 2025-01-15
```

### Categories for Filtering
- **ML/AI** — models, experiments, kaggle
- **DSA/Algo** — visualizers, solvers, CP templates
- **Linux/Tools** — dotfiles, scripts, configs
- **Game Dev** — Unity/Godot prototypes, mods
- **Utilities** — CLI tools, automation

---

## 4. Design Customizations (Chirpy Overrides)

| Element | Customization |
|---------|---------------|
| **Color palette** | Dark bg `#0d1117`, accent `#00ff88` (gamer green) or `#00d4ff` (cyber cyan) |
| **Typography** | `JetBrains Mono` for code/headings, `Inter` for body |
| **Hero** | Subtle animated gradient border, particle/canvas bg (lightweight) |
| **Project cards** | Hover: glow accent border, thumbnail zoom |
| **Navbar** | Glassmorphism, blur backdrop |
| **Footer** | Minimal: copyright + links |

> Custom CSS in `assets/css/style.scss` (imported after theme).

---

## 5. Content to Create (Placeholder → Replace)

| File | Status |
|------|--------|
| `_config.yml` | Configure: title, description, avatar, social links, theme options |
| `_data/projects.yml` | Add 3-5 real projects (or placeholder entries) |
| `_projects/*.md` | One per project (auto-generated from projects.yml via script or manual) |
| `index.html` | Hero + featured projects grid |
| `projects.html` | Filterable grid with category tabs |
| `about.html` | Timeline (Class 10→12), skills radar (Chart.js), roadmap |
| `assets/images/` | Project thumbnails, og:image, avatar |
| `README.md` (profile repo) | Compact profile version |

---

## 6. Deployment

| Step | Command/Action |
|------|----------------|
| 1 | Create `CodeWithAN5H.github.io` repo locally |
| 2 | Add Chirpy theme as `remote_theme` in `_config.yml` |
| 3 | Push to `main` branch |
| 4 | Settings → Pages → Source: "Deploy from branch" → `main` / `/ (root)` |
| 5 | Enable Actions workflow (Chirpy includes one) |
| 6 | Verify at `https://codewithan5h.github.io` |
| 7 | Profile README: push to `CodeWithAN5H/CodeWithAN5H` |

---

## 7. Validation Checklist

- [ ] Profile README renders on github.com/CodeWithAN5H
- [ ] Pages site loads at codewithan5h.github.io
- [ ] Dark mode default, toggle works
- [ ] Project filtering works (JS or Jekyll liquid)
- [ ] Mobile responsive
- [ ] SEO: meta tags, og:image, sitemap.xml
- [ ] Analytics (Plausible/GA) optional
- [ ] Custom domain ready (CNAME file)

---

## 8. Future Enhancements (Out of Scope)

- Blog posts (DSA patterns, Linux tips, ML notes)
- Giscus comments on project pages
- Interactive DSA visualizer page
- Game dev showcase with WebGL builds
- RSS feed, newsletter signup

---

## Next Action

**Approve plan → I'll scaffold both repos with:**
1. Chirpy-based Jekyll site in `/workspace/app` (rename to `CodeWithAN5H.github.io`)
2. Profile README template in separate folder
3. `_data/projects.yml` with 3 placeholder projects
4. Custom CSS for gamer accent theme
5. Deployment instructions