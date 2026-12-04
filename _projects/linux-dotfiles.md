---
title: "Linux Dotfiles & Rice"
slug: linux-dotfiles
date: 2025-06-20
category: "Linux/Tools"
tags: [Hyprland, Waybar, Rofi, Neovim, Fish, Lua, Bash]
featured: true
status: "completed"
github: "https://github.com/CodeWithAN5H/dotfiles"
video: "https://youtube.com/@anshsteller"
thumbnail: "/assets/images/project-placeholder.svg"
---

My daily-driver Linux configuration managed with GNU Stow. A keyboard-centric Hyprland setup with custom Waybar, Rofi, and a full Neovim IDE.

## Overview

After distro-hopping through Ubuntu → Arch → NixOS → back to Arch, I settled on a Hyprland-based Wayland setup that balances aesthetics, performance, and maintainability. Everything is version-controlled and deployable with a single command.

## Components

### Window Manager: Hyprland
- **Dynamic workspaces** — auto-create/destroy, workspace rules per app
- **Animations** — bezier curves for open/close, move, resize, workspace switch
- **Window rules** — floating for dialogs, pinned for scratchpads, opacity for inactive
- **Keybindings** — vim-style navigation, gaps toggle, fullscreen, screenshot, clipboard history

### Status Bar: Waybar
Custom JSONC config with modules:
- **Workspaces** — numbered, shows occupied/active, click to switch
- **System** — CPU (per-core), RAM, GPU temp, disk, network up/down
- **Media** — playerctl integration (Spotify, mpv, browser), scroll to seek
- **Battery** — percentage, status, time remaining, low-battery warning
- **Bluetooth** — connected device, battery level, quick disconnect
- **Updates** — pacman/AUR count, click to open terminal update
- **Clock** — locale-aware, calendar on click (calcurse integration)

### Launcher: Rofi
- **Drun** — application launcher with icons, recent/frequent sorting
- **Run** — command executor with history
- **Window switcher** — vim-navigable, shows workspace
- **Calculator** — `=` prefix for math (bc backend)
- **Emoji picker** — search, copy to clipboard
- **Clipboard history** — `cliphist` integration, 1000 entry limit
- **Power menu** — lock, logout, suspend, hibernate, reboot, shutdown

### Editor: Neovim
Full IDE configuration with `lazy.nvim`:
- **LSP** — pyright, rust_analyzer, lua_ls, clangd, gopls, tsserver, html, css, json, yaml, docker, bash
- **DAP** — debugpy (Python), codelldb (Rust/C++), node2 (JS/TS)
- **Treesitter** — highlighting, indentation, textobjects, playground
- **Completion** — nvim-cmp with LSP, snippets (LuaSnip), buffer, path, cmdline
- **Git** — gitsigns, fugitive, diffview, blame, conflict resolver
- **UI** — noice (cmdline), telescope (fuzzy finder), trouble (diagnostics), which-key
- **Languages** — Python (venv auto-detect), Rust (rustaceanvim), Lua, C++, Go, JS/TS, Web

### Shell: Fish + Starship
- **Starship prompt** — git status, cmd duration, dir truncation, python/node/rust versions
- **Aliases/functions** — 100+ for git, docker, k8s, dotfiles, system, navigation
- **Completions** — fzf integration, carapace for rich completions
- **History** — atuin for sync'd, searchable history across machines

## Management

**GNU Stow** for symlink management:
```bash
cd ~/dotfiles
stow hyprland waybar rofi nvim fish scripts
```

**Profiles** for different machines:
```
dotfiles/
├── common/          # Shared configs
├── laptop/          # Hyprland + battery + brightness
├── desktop/         # Hyprland + multi-monitor + GPU
└── server/          # Minimal: fish + nvim + tmux
```

**Bootstrap script** handles:
- Package installation (pacman + yay)
- Stow deployment per profile
- Systemd user services (waybar, hypridle, hyprlock)
- Flatpak/appimage setup

## Screenshots

| Clean Desktop | Busy Coding | Rofi Launcher |
|---------------|-------------|---------------|
| ![clean](/assets/images/dotfiles-clean.png) | ![busy](/assets/images/dotfiles-busy.png) | ![rofi](/assets/images/dotfiles-rofi.png) |

## What I Learned

- Wayland protocol nuances (layer-shell, xdg-shell, foreign-toplevel)
- Hyprland's IPC for custom scripting (workspace events, window rules)
- JSONC for config with comments — huge QoL over plain JSON
- Neovim Lua API — migrated from 2000-line init.vim to modular Lua
- Fish shell scripting — cleaner syntax than bash for interactive use

## Roadmap

- [ ] NixOS flake for reproducible builds
- [ ] Hyprland plugin for dynamic gaps based on window count
- [ ] Waybar module for Kubernetes context (kubectl)
- [ ] Dotfile sync via Git bare repo + chezmoi evaluation
- [ ] Document migration guide: i3/sway → Hyprland

## Tech Stack

`Hyprland` `Waybar` `Rofi` `Neovim` `Fish` `Lua` `Bash` `Starship` `GNU Stow` `cliphist` `playerctl` `fzf` `atuin`