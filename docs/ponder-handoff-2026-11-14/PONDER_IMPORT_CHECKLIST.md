# Ponder preparation checklist

This is a handoff package, not an automatic upload. No source/model files were
moved or copied into it. Owner supplies additional files outside the project.
All source paths below start at `C:\Users\amanu\PrecisionAI\` unless absolute.

## First import: the summaries

- [ ] docs/ponder-handoff-2026-11-14/PONDER_IMPORT_AUDIT.md
- [ ] docs/ponder-handoff-2026-11-14/PRECISIONAI_ARCHITECTURE.md
- [ ] docs/ponder-handoff-2026-11-14/PRECISIONAI_DEVELOPMENT_STATUS.md
- [ ] docs/ponder-handoff-2026-11-14/PRECISIONAI_FILE_MAP.md
- [ ] docs/ponder-handoff-2026-11-14/PONDER_IMPORT_CHECKLIST.md
- [ ] Explain that source-confirmed, historical tests, owner intent, plans, and
  static reference-app inference must remain separate in the knowledge map.

## Essential corroborating files, if source upload is desired

- [ ] capture_engine.py
- [ ] inference_engine.py
- [ ] live_pipeline.py
- [ ] input_manager.py
- [ ] visualization_data.py
- [ ] window_geometry.py
- [ ] VISUALIZATION_PIPELINE.md
- [ ] tests/test_visualization_pipeline.py

## Recommended historical technical evidence

- [ ] stage_a_audit.py
- [ ] stage_b_test.py
- [ ] stage_b_compare.py
- [ ] compare_preprocessing.py
- [ ] compare_detection_thresholds.py
- [ ] save_detection_preview.py
- [ ] test_artifacts/capture_test_20261113_055846/capture_test_results.json
- [ ] test_artifacts/capture_test_20261113_060411/capture_test_results.json
- [ ] onnxruntime_profile__2026-11-12_21-33-57.json
- [ ] phiai_stage_a_profile_2026-11-13_01-14-18.json
- [ ] phiai_stage_a_profile_2026-11-13_01-15-05.json

These are report generators and saved measurements, not all standalone prose
audits. Stage scripts should be imported as text, never executed for ingestion.

## Optional

- [ ] capture_window_test.py, capture_stream_test.py, capture_focus_test.py,
  capture_focus_aware.py, focus_check.py (all individually listed in the file map).
- [ ] Selected sample/result images listed individually in the file map, after
  checking screenshots for private content. Two threshold images per saved test
  are duplicates; one representative per pair is sufficient.

## Format and privacy preparation

- [ ] Verify Ponder's current accepted formats in its own upload interface.
  Markdown/TXT/text-searchable PDF are suggested alternatives, not a verified
  support claim. Wrap Python/JSON in labeled text if raw formats are rejected.
- [ ] Preserve source filenames and paths as provenance. No local absolute link
  grants Ponder access to the computer; files must be explicitly supplied.
- [ ] Do not upload model binaries by default; architecture summary contains the
  integrated model contract/metadata. No .pt/.pth exists inside this project tree.
- [ ] Exclude .venv, __pycache__, native DLLs/executables, credentials/key files,
  personal screenshots, raw Clarity binaries, and unrelated material.
- [ ] Existing saved reports contain local account paths, window titles/handles,
  process/thread identifiers. If sharing beyond the owner's account, prepare
  redacted COPIES externally; this task did not modify originals.
- [ ] Do not infer the owner has approved optional features from these summaries.

## Proposed organized import collection

The following is a suggested grouping inside Ponder or a future export directory;
these ten folders were not created and originals were not moved.

| Collection | Actual files/content to assign |
|---|---|
| 01-Project-Overview | PONDER_IMPORT_AUDIT.md; product context from architecture summary |
| 02-System-Architecture | PRECISIONAI_ARCHITECTURE.md; capture_engine.py, inference_engine.py, live_pipeline.py, window_geometry.py |
| 03-Features | input_manager.py, visualization_data.py, VISUALIZATION_PIPELINE.md |
| 04-UI-UX | UI status table in PRECISIONAI_DEVELOPMENT_STATUS.md; no actual UI source/spec exists |
| 05-Development-Progress | PRECISIONAI_DEVELOPMENT_STATUS.md; historical validation notes |
| 06-Configuration | Architecture/status configuration gaps; no configuration files to assign |
| 07-Testing | tests/test_visualization_pipeline.py, both test JSONs, stage/compare scripts, profiles, selected images |
| 08-Research-and-References | Chat-derived Clarity viewer summary in development status; owner adds separate references |
| 09-Future-Roadmap | Established nine-stage table and unresolved choices in development status |
| 10-Project-History | PONDER_IMPORT_AUDIT.md history, PRECISIONAI_FILE_MAP.md, PONDER_IMPORT_CHECKLIST.md |

Avoid uploading the same summary repeatedly to fill multiple collections; link
the same document to multiple map nodes instead. Start with the five summaries,
then add exact source/evidence only where more depth is useful.
