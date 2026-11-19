# PrecisionAI: Ponder import audit and handoff

Prepared November 14, 2026, from the current project and this chat.

## Scope and evidence

Project root: `C:\Users\amanu\PrecisionAI`.
This package summarizes the work, findings, decisions, and outstanding questions
from this conversation. It does not duplicate the whole source tree or include
outside-folder files. The owner will supply additional documents separately.
No existing source was changed for this documentation task. No application,
tests, checkpoints, installers, or model conversion were run during this audit.

Evidence labels used throughout:

- **Source-confirmed:** visible in current project code.
- **Historical test:** observed earlier in this chat or saved in project reports;
  not rerun for this audit.
- **Owner handoff:** established project status or product intent supplied by owner.
- **Planned:** no implementation established.
- **Inference:** architectural interpretation, not a proven runtime behavior.

## Read these five summaries first

| File | What it contributes |
|---|---|
| PONDER_IMPORT_AUDIT.md | Scope, history, import priorities, missing documentation |
| PRECISIONAI_ARCHITECTURE.md | Component graph, data contracts, model/environment facts |
| PRECISIONAI_DEVELOPMENT_STATUS.md | Roadmap, tests, limits, UI status, decisions |
| PRECISIONAI_FILE_MAP.md | Actual project artifacts and their roles |
| PONDER_IMPORT_CHECKLIST.md | Exact preparation list and proposed organization |

All five live in `C:\Users\amanu\PrecisionAI\docs\ponder-handoff-2026-11-14`.
They are Markdown text. Actual Ponder format support was not checked; if Markdown
is rejected, provide TXT or a text-searchable PDF rendition. Do not assume Ponder
can interpret Python, JSON, or binary models directly.

## Conversation history that source alone cannot explain

1. Initial inspections were read-only. The owner clarified that stages 1-4 had
   already been independently validated and must not be reopened casually.
2. Stage 5 was repeatedly clarified as NOT STARTED. No configuration manager or
   presets were created. Prior suggested formats/defaults were proposals, not an
   approved specification.
3. Clarity was inspected statically as a functional reference. It is not the
   authority over PrecisionAI's branding, architecture, or feature choices.
4. The owner explicitly authorized capture-to-visualization pipeline work before
   UI implementation. This added metadata, geometry, mapping, tests, and a note.
   It did not complete stages 6-8 or silently change the nine-stage roadmap.
5. The focused Clarity viewer investigation identified explicit NeuralPreview
   names. It did not prove a transparent desktop-aligned viewer. A separate Qt
   live-image panel is strongly suggested by static evidence.
6. This task creates documentation of those facts. It does not begin Stage 5 or UI.

## Import priorities

**Essential:** these five summaries; six production modules (capture, inference,
input, live pipeline, visualization data, geometry); VISUALIZATION_PIPELINE.md;
tests/test_visualization_pipeline.py. Source can be supplied as TXT/Markdown code
blocks if direct Python import is unsupported. Preserve filenames and provenance.

**Recommended:** stage_a_audit.py, stage_b_test.py, stage_b_compare.py,
compare_preprocessing.py, compare_detection_thresholds.py, save_detection_preview.py;
both capture_test_results.json files; three ONNX runtime profile JSON files.
Summarize or wrap source/JSON in Markdown when needed. These provide historical
experiment context, not a new proof of current production reliability.

**Optional:** five capture/focus diagnostic scripts; image artifacts after visual
privacy review. Include selected input/result pairs rather than every redundant
picture. Keep all originals locally. Model metadata belongs in the architecture
summary; the large ONNX binary is not necessary for the initial knowledge map.

**Exclude from initial upload:** .venv internals, bytecode caches, executable/native
dependencies, model weights, unrelated files, and raw proprietary reference code.
No secrets, key files, tokens, or authentication material belong in this package.

## Duplicates and stale context

- Within each timestamped test folder, threshold_test_010.png and
  threshold_test_025.png are byte-identical (SHA-256 grouping checked during this
  audit). Import one image per pair if desired, retaining both threshold results
  in the JSON summary. Do not delete original images.
- Root threshold images are separate artifacts; do not assume they match the
  timestamped folders or each other.
- compare_preprocessing.py calls the engine resize path OpenCV, but its actual
  engine preprocessing now uses Pillow. The script still compares resize methods.
- capture_stream_latest.png is written from the first frame by its script.
- stage_b_test.py uses slightly different padding rounding than the engine.
- save_detection_preview.py has a session-specific hardcoded HWND.
- Earlier chat inventories describing no visualization interface or no automated
  tests are superseded by the subsequent implementation. No automatic test report
  file was saved then; the result survives in this chat and these summaries.
- Earlier handoff text miscounted Python files. Current pre-package inventory is
  47 non-environment/cache files: 18 Python, 22 images, 5 JSON, 1 ONNX, 1 Markdown.

## Documentation still needed (proposals, not approved specifications)

- Product overview defining first-release behavior and supported applications.
- Approved Stage 5 field names, units, defaults, validation, profile precedence,
  weapon selection behavior, migrations, and import/export handling.
- UI information architecture and wireframes for named panels; no layout was
  established by the inspected source.
- Backend lifecycle/error/freshness contract, hotkey ownership, and any chosen
  detection-to-input policy. Output commands alone do not define that policy.
- Model catalog linking product names, architecture, interface, provenance,
  training evidence, licenses, and tier eligibility.
- Reproducible dependency manifest and Windows/native driver requirements.
- Persisted test records, missing experiment runner, input validation evidence,
  release checklist, and installation/update/repair design.
- Cloud panel purpose and boundary; no service/database choice was approved here.

## Questions for the knowledge map

Represent implementation, owner plans, test evidence, optional proposals, and
reference-app findings as separate node types. Useful relationships include
imports, produces, consumes, validates, requires, planned-in-stage, and unresolved.
Do not turn Clarity settings or proposed improvements into PrecisionAI features.
