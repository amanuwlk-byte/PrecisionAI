# Precision AI — First-time launcher onboarding prototype

This is a **standalone Electron-compatible HTML/Three.js prototype**, not a modification to your existing PrecisionAI repository. It uses your supplied metallic brain GLB (optimized copy) and the intended setup flow:

1. Precision AI account name and Discord display name (display name is only a placeholder; proper Discord linking needs OAuth).
2. License key entry (preview only; **not verified, stored, or transmitted**).
3. Hardware vs Hardwareless selection.
4. Hardware setup instructions for hardware users; hardwareless completion for others.

On completion the Three.js renderer stops and GPU resources are disposed. The preview does **not** save a setup-completed flag or connect to PrecisionAI's existing Account / Connected menus. These integrations require your actual launcher sources and backend APIs.

## Run on Windows (PowerShell)

From the extracted folder:

```powershell
py -m http.server 8000
```

Open `http://localhost:8000/` in Chrome or an Electron BrowserWindow. **Internet is required for the pinned Three.js ESM imports** in this self-contained preview. The model is loaded locally. Opening the HTML via `file://` may fail to load the GLB due to browser security restrictions.

## Electron integration

Use the `index.html`, `assets/precision-brain-optimized.glb` and self-hosted Three.js imports in your launcher UI. Mount this onboarding screen only when the real first-run completion state is false. Do not mark a key activated until validated by your backend; use Discord OAuth for identity; rely on your backend for device detection and connection tests. Onboarding should not run in the game overlay.

## Optimizations performed

- Original: 43,586,064 bytes (~41.6 MiB).
- Optimized: 27,076,348 bytes (~25.8 MiB).
- Metallic base texture: 4096² → 2048² PNG.
- Normal texture: 2048² → 1024² PNG.
- Vertex normals: 32-bit float → normalized 16-bit signed integers, via `KHR_mesh_quantization`.
- The original source file is untouched. Model shape, positions, UVs, and material properties are preserved; texture detail may be reduced.

Run `python optimize_glb.py source.glb assets/precision-brain-optimized.glb` to regenerate the optimized model (requires `numpy` and `Pillow`).
