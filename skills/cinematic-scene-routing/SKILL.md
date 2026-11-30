---
name: cinematic-scene-routing
description: Select Blender, Three.js, real footage, AI video generation or simple compositing for each high-impact Shorts shot, with reproducibility, cost, rights and evidence tradeoffs.
license: MIT
---

# Cinematic Scene Routing

## When to use

Select technical production tools for one or more storyboard shots, plan 3D hero scenes, decide when AI video versus deterministic rendering is suitable, and control cross-tool asset handoff.

## Decision process

1. Identify scene's job: prove a real-world claim, explain an abstract mechanism, reveal a product, show a transformation, or provide atmosphere. Establish whether exact physics, numbers, words or brand details are mandatory.
2. Choose **real recording** for credible physical observations and claims requiring primary footage. Do not substitute simulation for measurement while presenting it as real evidence.
3. Choose **three.js** for computationally exact state, mathematical illustrations, procedural 3D, repeatable controlled animations, web-native assets or interactive previews. Use fixed-time offline capture rather than nondeterministic screen recording for verified exports.
4. Choose **Blender** for advanced visual design, PBR materials, dramatic lighting, particles/geometry nodes, character/camera blocking, hero shots and compositing. Prefer EEVEE for speed where sufficient, Cycles for specific photoreal requirements. Confirm available engine version/hardware.
5. Choose **AI video generation** through existing Higgsfield or other explicitly approved tools for atmospherics/concepts where frame-level numerical correctness is not required. Review inconsistent geometry, phantom objects, false results, rights and disclosure; use local tools for exact on-screen text.
6. Choose **FFmpeg/editor** for caption/layout, rhythm, overlays, audio sync, cuts, and final assembly. Do not spend on generative video for shots achievable with a deterministic renderer.
7. Produce an asset graph: input → producer → frames/GLB/PNG/MP4 → edit timeline → QA; record seed, versions, rights, render profile, owner, cost estimate and approval boundaries. Allow mixed routes per beat.

## Available integrations

- Local Windows Blender and Node/three.js are **reported by the user**, not remotely verified; run the read-only preflight script on that machine.
- Higgsfield is available through the existing plugin and includes a Blender-backed 3D Jutsu scene workflow and separate paid generation paths. A hosted project is **not** the local Blender executable. Browser/connection access and media credits require separate review.
- Existing Canva for branding/graphic templates; existing `local-video-assembly` for FFmpeg. Reuse `game-threejs-development`, `game-cinematic-cutscene-design`, `ai-video-prompt-pack` for specialist details; don't clone their content.

## Output Contract

Per-beat tool choice and reasons, low-cost alternative, runtime assumptions, reproducibility approach, editable source deliverable, test method, rights/disclosure risks, render path and cost/credits decision.

## References

Read `references/tool-selection.md`, plus official Blender, three.js and YouTube references in project docs.
