---
title: "DSA Visualizer"
slug: dsa-visualizer
date: 2025-08-15
category: "DSA/Algo"
tags: [Python, FastAPI, React, TypeScript, Tailwind, WebSocket]
featured: true
status: "in-progress"
github: "https://github.com/CodeWithAN5H/dsa-visualizer"
demo: "https://dsa-visualizer.vercel.app"
thumbnail: "/assets/images/project-placeholder.svg"
---

An interactive algorithm visualizer for sorting, searching & graph algorithms — built to strengthen my own DSA understanding and help others learn visually.

## Overview

This project started as a way to internalize DSA concepts by building the visualizations myself. It evolved into a full-stack application with a Python/FastAPI backend serving algorithm execution and a React/TypeScript frontend rendering smooth animations.

## Features

- **Step-through animation** with variable speed control (0.5x — 5x)
- **Code synchronization** — the executing line highlights in real-time
- **Complexity analysis panel** showing time/space complexity per algorithm
- **Custom inputs** — draw arrays, build graphs, set start/end nodes
- **Keyboard shortcuts** — space to play/pause, arrows to step, `r` to reset
- **Dark/light theme** with system preference detection
- **Responsive design** — works on mobile and desktop

## Algorithms Implemented

| Category | Algorithms |
|----------|------------|
| **Sorting** | Bubble, Selection, Insertion, Merge, Quick, Heap, Radix, Counting |
| **Searching** | Linear, Binary, Jump, Exponential, Interpolation |
| **Graph** | BFS, DFS, Dijkstra, A*, Bellman-Ford, Floyd-Warshall, Prim, Kruskal, Topological Sort |
| **Tree** | Inorder/Preorder/Postorder, Level Order, BST operations |
| **Dynamic Programming** | Fibonacci, Knapsack, LCS, Edit Distance, Coin Change |

## Architecture

```
┌─────────────────┐     WebSocket      ┌──────────────────┐
│   React Frontend│ ◄─────────────────► │  FastAPI Backend │
│                 │   Algorithm Steps   │                  │
│  - Canvas/React │                     │  - Algorithm     │
│    rendering    │                     │    execution     │
│  - State mgmt   │                     │  - Step generator│
│  - Theme        │                     │  - Complexity    │
└─────────────────┘                     └──────────────────┘
```

**Backend:** FastAPI with async algorithm generators yielding step-by-step state changes. Each algorithm is a pure Python generator function.

**Frontend:** React 18 + TypeScript + Tailwind CSS. Canvas-based rendering for performance (60fps target). Zustand for state management.

## Technical Challenges

1. **Synchronizing code highlighting with animation steps** — solved by embedding metadata (line numbers, variable states) in each yielded step
2. **Smooth 60fps animations with React** — moved rendering to `<canvas>` with `requestAnimationFrame`, React only manages UI chrome
3. **WebSocket connection resilience** — auto-reconnect with exponential backoff, state reconciliation on reconnect

## What I Learned

- Deepened understanding of algorithm invariants by visualizing them
- WebSocket vs Server-Sent Events tradeoffs for real-time updates
- Canvas rendering optimization (offscreen canvas, dirty rect tracking)
- FastAPI's async generators for streaming responses

## Roadmap

- [ ] Add more DP visualizations (bitmask DP, digit DP)
- [ ] Export animation as GIF/MP4
- [ ] User accounts with saved custom inputs
- [ ] Embed mode for blogs/documentation
- [ ] Mobile touch gestures (pinch to zoom, pan)

## Tech Stack

`Python` `FastAPI` `React` `TypeScript` `Tailwind CSS` `WebSocket` `Canvas API` `Zustand` `Vite`