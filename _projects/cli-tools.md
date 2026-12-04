---
title: "CLI Productivity Tools"
slug: cli-tools
date: 2025-05-01
category: "Utilities"
tags: [Python, Rust, Click, Clap, Rich, Textual]
featured: false
status: "completed"
github: "https://github.com/CodeWithAN5H/cli-tools"
thumbnail: "/assets/images/project-placeholder.svg"
---

Small focused CLI tools written in Python/Rust to solve recurring friction in my workflow. Each tool does one thing well and composes with standard Unix pipes.

## Philosophy

> **"Do one thing well. Compose with pipes. Configure with files. Script with aliases."**

Every tool follows:
- Single binary / single entry point
- JSON output for scripting (`--json`)
- Man page + `--help` with examples
- Shell completions (bash, fish, zsh)
- Config file (XDG: `~/.config/<tool>/config.toml`)
- Zero external service dependencies (unless explicitly cloud)

## Tools

### 1. `gh-pr` — Interactive PR Creator
**Problem:** `gh pr create` is great but interactive mode lacks template selection and base branch detection.

**Features:**
- Fetches PR templates from `.github/PULL_REQUEST_TEMPLATE/` + `docs/`
- Detects base branch: `main` → `master` → `develop` → upstream default
- Draft toggle (`-d`), auto-assign (`-a`), label picker (`-l`)
- Body editor: `$EDITOR` or inline with template variables (`{{branch}}`, `{{commits}}`)
- `--dry-run` prints final PR payload without creating

```bash
gh-pr -t "feat: add user auth" -b main -l "feature,needs-review" -d
```

**Stack:** Python, `click`, `rich`, `PyGithub`, `gitpython`

---

### 2. `dsa-gen` — DSA Practice Problem Generator
**Problem:** LeetCode/CP practice needs varied constraints, starter code, and test cases.

**Features:**
- Categories: arrays, strings, trees, graphs, DP, greedy, backtracking, bit manipulation
- Difficulty: easy/medium/hard (affects constraints, edge cases)
- Output: problem statement (Markdown), starter code (Python/C++/Rust/Go), test harness
- Custom constraints: `n ≤ 10^5`, `values ∈ [-10^9, 10^9]`, `tree height ≤ 1000`
- `--interactive` mode: TUI with category/difficulty picker, preview, save to dated folder

```bash
dsa-gen graph medium --lang python --constraints "n<=2e5,m<=5e5" --output ./practice/
```

**Stack:** Python, `click`, `rich`, `jinja2`, `textual` (TUI)

---

### 3. `rice-mgr` — Dotfile Symlink Manager
**Problem:** `stow` is great but lacks profiles, dry-run preview, and rollback.

**Features:**
- Profiles: `laptop`, `desktop`, `server`, `wsl` — different package sets per machine
- `rice-mgr plan` — shows diff (new/changed/removed symlinks) without applying
- `rice-mgr apply --profile laptop` — deploys with backup of existing files
- `rice-mgr rollback` — restores pre-apply state from timestamped backup
- `rice-mgr verify` — checks all symlinks valid, reports broken/missing
- Config: TOML with `packages`, `ignores`, `hooks` (pre/post deploy scripts)

```toml
# ~/.config/rice-mgr/config.toml
[profiles.laptop]
packages = ["hyprland", "waybar", "rofi", "nvim", "fish"]
ignores = [".git", "README.md", "*.md"]
hooks.post = ["systemctl --user daemon-reload", "hyprctl reload"]
```

**Stack:** Rust, `clap`, `serde`, `toml`, `walkdir`, `colored`

---

### 4. `yt-dl-wrap` — yt-dlp Wrapper
**Problem:** yt-dlp has 200+ flags. I want sponsorblock, metadata embedding, and playlist handling by default.

**Features:**
- Smart defaults: `--sponsorblock-remove all`, `--embed-metadata`, `--embed-thumbnail`, `--embed-chapters`
- Playlist: `--playlist-reverse`, `--playlist-items 1:50`, auto-folder by uploader/playlist
- Format selector: interactive fzf menu for quality/codecs, or `--best-video+bestaudio`
- `--cookies-from-browser` auto-detect (Chrome/Firefox/Safari/Edge)
- `--simulate` prints final yt-dlp command without executing
- Config file for per-channel/playlist overrides

```bash
yt-dl-wrap "https://youtube.com/playlist?list=PL..." --best --folder ~/Videos/Tech
```

**Stack:** Python, `click`, `rich`, `yt-dlp` (as library), `fzf` (optional)

---

### 5. `commit-ai` — AI-Assisted Commit Messages
**Problem:** Writing conventional commits is tedious. AI can generate from staged diff.

**Features:**
- Reads `git diff --staged`, sends to local Ollama or API (OpenAI/Anthropic)
- Conventional commit format: `type(scope): subject` + body + footer
- Types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `chore`, `ci`, `build`
- `--dry-run` prints message without committing
- `--edit` opens `$EDITOR` with generated message
- Local-first: works offline with Ollama (`llama3.1:8b`, `qwen2.5-coder:7b`)
- Fallback: rule-based heuristic (file patterns + diff stats) when no AI available

```bash
git add -p
commit-ai --model llama3.1:8b --edit
```

**Stack:** Rust, `clap`, `reqwest`, `git2`, `tokio`, `serde_json`

## Installation

```bash
# Python tools (pipx recommended)
pipx install gh-pr dsa-gen yt-dl-wrap

# Rust tools (cargo)
cargo install rice-mgr commit-ai

# Or download binaries from GitHub Releases
```

## Shell Completions

```bash
# Generate and install
gh-pr completion fish > ~/.config/fish/completions/gh-pr.fish
rice-mgr completion zsh > ~/.zfunc/_rice-mgr
```

## What I Learned

- **CLI UX matters** — good defaults > configuration flags
- **Rust for CLIs** — fast startup, single binary, great ecosystem (clap, colored, indicatif)
- **Python for scripting** — rapid iteration, rich libraries (rich, textual, click)
- **Composability** — JSON output + pipes enables chaining: `dsa-gen | fzf | xargs code`
- **Testing CLIs** — `assert_cmd` (Rust), `click.testing.CliRunner` (Python)

## Roadmap

- [ ] `gh-pr`: Stacked PR support (dependent branches), review request automation
- [ ] `dsa-gen`: Company-specific tag filters (Google, Meta, Amazon patterns)
- [ ] `rice-mgr`: Chezmoi migration path, NixOS module generation
- [ ] `yt-dl-wrap`: SponsorBlock API v2, YouTube Music support, batch URL file
- [ ] `commit-ai`: Multi-commit session (group related changes), Jira/Ticket linking
- [ ] **New**: `proj-init` — project scaffolder (Python/Rust/Go/Node/Unity/Godot) with CI, pre-commit, docs

## Tech Stack

`Python` `Rust` `Click` `Clap` `Rich` `Textual` `yt-dlp` `Ollama` `Git` `fzf` `TOML`