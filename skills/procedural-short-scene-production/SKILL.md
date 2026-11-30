---
name: procedural-short-scene-production
description: Build reproducible vertical 3D shorts scenes with Blender or Three.js, image-sequence export, FFmpeg assembly and evidence-backed frame QA.
license: MIT
---

# Procedural Short Scene Production

## When to use

Execute an approved storyboard shot as a deterministic Blender or three.js scene, build a project-local scene template, render preview frames, or validate vertical scene outputs.

## Workflow

1. Inspect the actual local project toolchain first and confirm versions, executable paths, asset availability, GPU/headless constraints, font licenses and intended output folder. User-reported installations are not proof this runtime can invoke them.
2. Fix source truth: deterministic seed, measured/game state data, narration text, 3D transforms, camera target, timing, palette, and source rights. Keep semantic evidence separate from visual simulation.
3. Create a 9:16 vertical scene at **540×960 draft** or **1080×1920 final**, normally 30 fps. Design around central subject readability and review overlays on target apps rather than treating an arbitrary safe-area percentage as official.
4. Blender route: generate/save editable `.blend`; prefer **PNG sequence** exports for robustness. Record Blender version and engine, animation frame range, seed, color settings. Render headless only when the executable and GPU/CPU are available, with command flags ordered correctly.
5. three.js route: keep sources in ESM modules, fix a `renderAt(frame)` function with time derived from `frame/fps`, capture PNGs through automated browser screenshots, pin `three`/Playwright versions in a project lockfile, and verify no missing frames. Avoid realtime canvas recorders for source-of-truth timing.
6. Apply captions, exact numbers/labels and narration in post-production (FFmpeg or edit tool). Check image-sequence count, frame dimensions, duration, content first/payoff frames, freeze/black frames, audio presence and sync, and controlled export profile.
7. Handoff editable source, scene manifest, generated frames, combined review MP4, QA report, license/AI disclosure ledger, and `hold/revise/go-for-human-review`. Never claim test completion when dependencies or renders are missing.

## Failure rules

No placeholder media in a release package; no unverified physical evidence portrayed as a measurement, no baked-in false metrics; failed/partial renders are not production-ready; no publish or channel mutation.

## Output Contract

Source locations and versions, exact commands, frame sequence, timing map, integration outputs, screenshots/contact sheet, technical QA, editorial QA and unresolved risks.

## References

Read `references/render-commands.md` and project examples. Blender/three.js code is an illustrative starter until run against the user's installed Windows environment.
