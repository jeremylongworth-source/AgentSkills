# Vertical 3D rendering playbook

Local Windows prerequisite inspection from the repository directory:

```powershell
python .\scripts\check_creator_tools.py --json
where.exe blender
where.exe ffmpeg
node --version
```

Blender sample creates an editable scene and optional preview frame, no production animation by default:

```powershell
blender --background --python .\examples\blender\hero_reveal.py -- --out .\build\blender-hero --quality draft
blender --background .\build\blender-hero\hero_reveal.blend -o .\build\blender-hero\frames\frame_###### -F PNG -a
```

**Important:** Blender CLI option order matters. Put `-a` last. A frame command uses `-f N` last. Blender engine enum varies; inspect actual runtime and choose supported EEVEE/Cycles.

Three.js sample (from `examples/threejs`):

```powershell
npm install
npx playwright install chromium
node .\capture.mjs --frames 120 --width 540 --height 960 --fps 30 --out .\output\draft
```

Draft PNG sequence to silent review MP4:

```powershell
ffmpeg -y -framerate 30 -i .\output\draft\frame_%06d.png -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart .\output\draft-preview.mp4
```

This preview intentionally has **no audio** and is not a publish-ready deliverable. The final video pipeline must add cleared audio, captions and authoritative QA. Both examples are illustrative until tested on the creator's Windows computer with its Blender and browser GPU environment. Commit package-lock.json after installation for dependency pinning.
