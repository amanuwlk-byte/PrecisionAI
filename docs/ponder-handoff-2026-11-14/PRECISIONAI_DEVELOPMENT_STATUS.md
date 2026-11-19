# PrecisionAI development status and decisions

As of November 14, 2026. Distinguish source, historical tests, and owner intent.

## Established roadmap (unchanged)

| Stage | Owner handoff | Source/evidence |
|---|---|---|
| 1 Model audit | Complete, independently validated | stage_a_audit.py, model metadata, runtime profiles |
| 2 Capture engine | Complete, independently validated | capture_engine.py, capture experiments/results |
| 3 Live inference pipeline | Complete, independently validated | live_pipeline.py, inference_engine.py, historical results |
| 4 SendInput/ViGEm input | Complete, independently validated | input_manager.py; dedicated original test records not found |
| 5 Configuration/profiles/import-export/feature and weapon presets | Next, NOT STARTED | No implementation found |
| 6 Backend integration | Planned | No unified application or detection-to-input integration |
| 7 Desktop UI and loader | Planned | No UI implementation |
| 8 Overlay and cloud panel | Planned | Visualization DATA groundwork exists, no renderer/service |
| 9 Wizard, dependencies, packaging, deployment | Planned | No installer implementation |

The explicit visualization-pipeline task was completed as groundwork without
changing the roadmap or completing the overlay stage. Preserve validated systems.

## Work implemented in this chat

Modified capture_engine.py and live_pipeline.py; added window_geometry.py,
visualization_data.py, tests/test_visualization_pipeline.py, VISUALIZATION_PIPELINE.md.
Reused Windows Graphics Capture, existing inference and frame/result APIs.
Added atomic metadata, physical geometry, desktop mapping, stale/inactive guards,
resize invalidation, owned snapshots, and optional supplied-keypoint transport.
No UI, transparency, click-through, F6 hotkeys, configuration, input automation,
new capture mode, or new model decoder was added.

## Historical tests, not rerun during this documentation audit

Command previously run:
`.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v`

Final observed result: 10 tests passed in 0.114 seconds. Coverage:

1. Box translation and confidence preservation; no invented pose.
2. Movement with negative desktop coordinates.
3. Resize invalidation and acceptance of a new matching frame.
4. Supplied keypoint translation and nested snapshot isolation.
5. Stale/inactive/missing/wrong-window data rejection.
6. Client-area region matching and ambiguity rejection.
7. Headless worker delivery, movement, resize, focus recovery, stop, deduplication.
8. Capture packet compatibility and metadata copying.
9. Real geometry function returning None for invalid HWND.
10. Mock native callback metadata, immutable copy lifetime, closure cleanup.

Most tests use synthetic frames/backends. They do not prove mixed-DPI rendering,
all window styles, game accuracy, full lifecycle resilience, or native capture
performance. No CI/test output artifact was saved in the project at that time.

Native smoke test earlier in this chat: sandbox attempts failed creating a
GraphicsCaptureItem. An approved outside-sandbox run captured the foreground
Roblox window, produced an ACTIVE result for sequence 1 with 960x1032 frame,
matched DWM bounds (0,0,960,1032), mapping_available True, and stopped cleanly.
DirectML/CPU providers were exposed. This verified one metadata/mapping path,
not visual overlay alignment or target accuracy.

## Saved older evidence

test_artifacts/capture_test_20261113_055846/capture_test_results.json records
1920x1080 Fortnite on GeForce NOW capture, one detection at both .10/.25 thresholds,
and a model run about 7.85ms. The 060411 report records two detections at both
thresholds, 674 processed frames, and about 7.44ms. Three root runtime profiles
contain DirectML fused-node events. Single measurements are not throughput or
end-to-end latency benchmarks. No ground-truth accuracy study exists here.

## UI/UX inventory: intent is not implementation

| Requested area | Current evidence |
|---|---|
| Main launcher | Planned stage 7; none found |
| Detection panel | Inference parameters/results exist, panel absent |
| Visuals panel | Visualization snapshot API exists, panel absent |
| Misc panel | Named by owner in audit request; no specification or code found |
| Weapon Profiles | Stage 5 scope; no format, manager, presets, or switching behavior |
| Neural Network View | Data interface implemented; viewer/renderer absent |
| Transparent overlay | Future intention; no transparent window |
| Movable windows | No PrecisionAI draggable UI; mapping reacts to TARGET movement |
| Configuration manager | Not started |
| Custom Crosshair Maker | Named by owner in audit request; no implementation/specification |

No approved wireframes, layout/navigation model, UI framework, crosshair format,
or panel field specification was established in this conversation.

## Known limitations and concrete risks (not fixes made by this audit)

- Inference errors stop the worker but leave native capture until explicit stop().
- Worker exceptions outside infer() are not centrally trapped; stop/join waits
  have no timeout. Native callback geometry can fail independently.
- Legacy get_latest_result() does not enforce freshness. New visualization API
  does, default .5s; capture retains its last image during inactivity.
- Snapshot geometry is sampled, not compositor-synchronized. Exact-size matching
  cannot establish all capture origins/styles; unknown/ambiguous cases are rejected.
- DPI handling requires Windows APIs; mixed-DPI rendering remains untested.
- Source timestamp and monotonic receipt clock must not be mixed.
- Metadata-only visualization API does not supply a synchronized image-preview
  stream; a live image viewer would need an explicit matching image/result contract.
- Optional pose transport is tested synthetically; actual model has no pose output.
- vgamepad is imported even for SendInput; installed package connects to ViGEmBus
  at import. Driver availability can therefore affect module loading.
- SendInput close marks closed even if release fails; backend switching closes
  the old backend before the new backend is known to initialize.
- Model shapes/class are fixed; thresholds/poll interval have limited validation.
- Experimental scripts duplicate preprocessing/NMS; padding differs slightly;
  diagnostic scripts may act/write at import; hardcoded HWND can become invalid.
- No unified launcher, manifest, CI, model evaluation suite, config system, or
  persistent application logging. Structured-test generator was not found.

These findings do not revoke owner-validated stage completion or authorize
rewriting working components.

## Decisions to preserve and unresolved choices

- Validate subsystems independently; integrate at planned stages; follow the
  existing roadmap. Roadmap/optional feature changes require owner approval.
- Clarity is reference material, never a clone requirement. PrecisionAI owns its
  branding, architecture, custom UI, and workflows.
- Stage 9 should offer an app-like wizard, not a loose batch-file workflow;
  dependencies and an accessible reinstall/update/repair path are desired.
- Product model tiers and flagship naming are intentions, not implemented logic.
- Game/weapon presets need decisions about snapshot versus override semantics,
  manual versus automatic selection, units, compatibility, and migration.
- Stage 6 needs explicit scope for any chosen control behavior beyond output APIs.
- Cloud panel, accounts/licensing, release scope, UI framework, and update strategy
  remain unapproved/unimplemented here. Do not adopt reference-app choices by default.

## Focused reference investigation: chat-derived summary only

Earlier static inspection of Clarity V2.9's compiled main extension found explicit
Neural Network View, neuralpreviewcheckbox, and NeuralPreview methods (__init__,
showEvent, push_frame, _consume, paintEvent, mouse press/move/release). Nearby RGB
buffers, QTimer, QImage RGB888, QPixmap, scaled_dets and drawPixmap strongly suggest
a separate PyQt5 image-preview panel fed frames/detections, with Dear PyGui controls.
Drag/fixed-size/screen-placement symbols suggest a movable preview. These are
static architectural inferences; runtime behavior was never tested. Transparency,
click-through, always-on-top, menu-hidden operation, and pose were NOT established.
The separately named Visuals overlay must not be conflated with NeuralPreview.
No proprietary binary, authentication data, or raw binary strings are included.
