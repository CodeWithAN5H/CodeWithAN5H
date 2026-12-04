---
title: "Game Dev Prototypes"
slug: game-dev-prototypes
date: 2025-07-10
category: "Game Dev"
tags: [Godot 4, GDScript, Unity, C#, HLSL, Shader Graph, DOTS/ECS]
featured: false
status: "in-progress"
github: "https://github.com/CodeWithAN5H/game-dev-prototypes"
thumbnail: "/assets/images/project-placeholder.svg"
---

Collection of weekend game jam prototypes and technical experiments. Focus on learning game architecture, graphics programming, and engine internals.

## Overview

Game development is where systems programming meets creative expression. These prototypes explore specific technical domains — each built in a weekend or two to validate a concept or learn a technique.

## Prototypes

### 1. Procedural Platformer (Godot 4)
**Infinite runner with chunk-based terrain generation**

- **Chunk system** — 50x50 tile chunks generated on-demand, pooled for reuse
- **Noise-based biomes** — layered Perlin/Simplex for terrain height, caves, trees, ores
- **Parallax backgrounds** — 5 layers with different scroll speeds, seamless tiling
- **Player controller** — coyote time, jump buffering, variable jump height, wall slide/jump
- **Procedural enemies** — spawn based on biome, difficulty scales with distance
- **Save system** — binary serialization of chunk modifications + player state

**Tech:** Godot 4.2, GDScript, FastNoiseLite, TileMapLayer, Object Pooling

### 2. Shader Lab (Unity URP)
**Screen-space effect collection**

| Shader | Technique | Features |
|--------|-----------|----------|
| **Outline** | Sobel depth/normal | Configurable color, thickness, depth/normal bias |
| **Dissolve** | Noise texture + threshold | Edge glow, animated, vertex displacement option |
| **Hologram** | Fresnel + scanlines | Flicker, color shift, occlusion-based alpha |
| **Water** | Gerstner waves + foam | Buoyancy points, caustics projection, reflection/refraction |
| **Portal** | Stencil buffer + render texture | Recursive rendering, distortion, particle integration |

**Implementation:** Shader Graph for rapid iteration → HLSL for performance-critical shaders. Custom `ScriptableRenderPass` for portal recursive rendering.

**Tech:** Unity 2022.3 LTS, URP 14, HLSL, Shader Graph, Compute Shaders

### 3. ECS Physics Sandbox (Unity DOTS)
**Burst-compiled physics with 10k+ entities**

- **ECS architecture** — Archetypes for static/dynamic/kinematic bodies
- **Broad phase** — Uniform grid spatial hashing, O(n) pairs
- **Narrow phase** — SAT for convex polygons, circle-circle, circle-polygon
- **Solver** — Position-based dynamics (XPBD), 8 sub-steps, warm starting
- **Burst compilation** — All math in `Unity.Mathematics`, `[BurstCompile]` jobs
- **Job system** — Parallel collision detection, integration, constraint solving
- **Rendering** — `Graphics.DrawMeshInstanced` with `MaterialPropertyBlock`

**Performance:** 50k dynamic circles @ 60fps (Apple M2), 100k @ 30fps

**Tech:** Unity 2022.3, DOTS 1.2, Burst 1.8, Mathematics, Collections, Entities Graphics

### 4. Dialogue System (Godot)
**Node-based dialogue editor with Yarn Spinner integration**

- **Visual editor** — GraphView-like node graph (Godot's GraphEdit), zoom/pan, auto-layout
- **Node types** — Dialogue, Options, Condition, Set Variable, Jump, Call Function, Event
- **Variables** — Global/local scope, types: bool/int/float/string, watch list in debug
- **Conditions** — Expression parser (supports `&&`, `||`, `!`, `==`, `!=`, `>`, `<`, `>=`, `<=`)
- **Localization** — CSV export/import, per-line ID, context notes for translators
- **Yarn Spinner** — Import `.yarn` files, export to Yarn project, runtime via YarnSpinner-Godot
- **Runtime** — Typewriter effect, voiceover triggers, portrait animation, input hints

**Tech:** Godot 4.2, GDScript, Yarn Spinner, GraphEdit, CSV, JSON

## Cross-Cutting Learnings

| Domain | Key Insight |
|--------|-------------|
| **Procedural Gen** | Deterministic RNG (seed per chunk) enables infinite worlds + reproducibility |
| **Shaders** | Shader Graph → HLSL pipeline: prototype fast, optimize late |
| **ECS/DOTS** | Data layout > algorithm complexity. SoA + Burst = 10-100x speedup |
| **Dialogue** | Separate *authoring* (graph) from *runtime* (bytecode/interpreter) |

## Roadmap

- [ ] **Procedural Platformer**: Multiplayer (Godot ENet), biomes → dungeons, boss encounters
- [ ] **Shader Lab**: Ray-marched SDF primitives, volumetric clouds, temporal anti-aliasing
- [ ] **ECS Sandbox**: Soft bodies (XPBD), fluid sim (SPH), GPU physics (compute shaders)
- [ ] **Dialogue**: Voice synthesis integration (Piper/Coqui), emotional state tracking, quest system
- [ ] **New**: 2D lighting system (normal maps + SDF shadows), Godot 4.3 navigation mesh runtime baking

## Tech Stack

`Godot 4` `GDScript` `Unity` `C#` `HLSL` `Shader Graph` `DOTS/ECS` `Burst` `Yarn Spinner` `FastNoiseLite`