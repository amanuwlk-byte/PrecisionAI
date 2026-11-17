# Migration inventory

Snapshot 2026-11-17, before PC-side repository preparation; tracked status and recommendations below reflect that inventory, not the subsequent handoff commit. `assets/1-Photo-1.jpg` through `assets/7-Photo-7.jpg` are retained on the PC but excluded from the prepared Git tree; the two referenced JPEGs are included provisionally by owner direction. Paths relative to `C:\Users\amanu\PrecisionAI`; sizes are bytes. Recommendations are proposed, not authorization to copy. Every file listed below is preserved. `.venv/` and `__pycache__/` are ignored generated local environments/cache; keep on PC and recreate dependencies on laptop, rather than copying. `.git/` is repository metadata; no independent transfer recommended. The review documents themselves are new untracked documentation and proposed for the laptop. No additional Downloads folder was identified or inspected.

Git: local `master` and cached `origin/main` at `7824bba93624a1062666c1bfd212145ec0808cb9`; live `git ls-remote` confirmed remote `main` at that commit. Remote is `https://github.com/amanuwlk-byte/PrecisionAI.git`. No tracked changes were reported; many local items are untracked, including this review. Only `master` and cached `origin/main` appeared in the local branch listing; this is not an inventory of every remote branch.

| Path | Bytes | Git status | Purpose | Evidence and limitations | Replacement if superseded | Recommendation |
|---|---:|---|---|---|---|---|
| `.gitignore` | 29 | tracked | UI preview source, dependency, instructions or verification | Tracked at 7824bba; saved verification/results.json reports Linux offscreen passes | — | **Move to laptop** |
| `account_visual.py` | 8,495 | tracked | UI preview source, dependency, instructions or verification | Tracked at 7824bba; saved verification/results.json reports Linux offscreen passes | — | **Move to laptop** |
| `assets/1-Photo-1.jpg` | 194,186 | tracked | Tracked UI asset or reference image | Present in tracked preview; image approval not established | Owner-approved images to be supplied | **Uncertain—needs confirmation** |
| `assets/10-PrecisionAI_Goodbye_Exact_Animation.mov` | 77,274 | tracked | Original preview animation referenced by main.py | Saved results report decoding and matching background; current file hash matches saved results | Owner-approved images to be supplied | **Move to laptop** |
| `assets/2-Photo-2.jpg` | 116,882 | tracked | Tracked UI asset or reference image | Present in tracked preview; image approval not established | Owner-approved images to be supplied | **Uncertain—needs confirmation** |
| `assets/3-Photo-3.jpg` | 79,644 | tracked | Tracked UI asset or reference image | Present in tracked preview; image approval not established | Owner-approved images to be supplied | **Uncertain—needs confirmation** |
| `assets/4-Photo-4.jpg` | 139,548 | tracked | Tracked UI asset or reference image | Present in tracked preview; image approval not established | Owner-approved images to be supplied | **Uncertain—needs confirmation** |
| `assets/5-Photo-5.jpg` | 183,089 | tracked | Tracked UI asset or reference image | Present in tracked preview; image approval not established | Owner-approved images to be supplied | **Uncertain—needs confirmation** |
| `assets/6-Photo-6.jpg` | 170,561 | tracked | Tracked UI asset or reference image | Present in tracked preview; image approval not established | Owner-approved images to be supplied | **Uncertain—needs confirmation** |
| `assets/7-Photo-7.jpg` | 69,565 | tracked | Tracked UI asset or reference image | Present in tracked preview; image approval not established | Owner-approved images to be supplied | **Uncertain—needs confirmation** |
| `assets/8-Photo-8.jpg` | 59,416 | tracked | Tracked UI asset or reference image | Present in tracked preview; image approval not established | Owner-approved images to be supplied | **Uncertain—needs confirmation** |
| `assets/9-PrecisionAI_Welcome_Animation_Fixed.mov` | 2,403,047 | tracked | Original preview animation referenced by main.py | Saved results report decoding and matching background; current file hash matches saved results | Owner-approved images to be supplied | **Move to laptop** |
| `assets/account-cover-reference.jpg` | 39,547 | tracked | Tracked UI asset or reference image | Present in tracked preview; image approval not established | Owner-approved images to be supplied | **Uncertain—needs confirmation** |
| `capture_engine.py` | 6,028 | untracked | PC capture, inference, input or visualization backend | Static source and historical handoff; input test records not found; see CURRENT_STATE | — | **Keep on PC** |
| `capture_focus_aware.png` | 239,337 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `capture_focus_aware.py` | 2,547 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `capture_focus_test.py` | 1,898 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `capture_stream_latest.png` | 245,476 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `capture_stream_test.py` | 2,020 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `capture_test.png` | 268,799 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `capture_window_test.py` | 1,339 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `compare_detection_thresholds.py` | 3,459 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `compare_preprocessing.py` | 3,612 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `continuous_capture_test.png` | 291,237 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `DATA IM/click handler pattern in Three.js.txt` | 372 | untracked | Local asset or reference | Untracked; approval and relationship to preview assets not established | Owner-approved assets or tracked preview asset if confirmed | **Uncertain—needs confirmation** |
| `DATA IM/IMG_2291.jpeg` | 64,985 | untracked | Local asset or reference | Untracked; approval and relationship to preview assets not established | Owner-approved assets or tracked preview asset if confirmed | **Uncertain—needs confirmation** |
| `DATA IM/precision_ai_splash_v2.png` | 115,769 | untracked | Local asset or reference | Untracked; approval and relationship to preview assets not established | Owner-approved assets or tracked preview asset if confirmed | **Uncertain—needs confirmation** |
| `DATA IM/PrecisionAI_Goodbye_Exact_Animation.mov` | 77,274 | untracked | Local asset or reference | Untracked; approval and relationship to preview assets not established | Owner-approved assets or tracked preview asset if confirmed | **Uncertain—needs confirmation** |
| `DATA IM/PrecisionAI_Welcome_Animation_Fixed.mov` | 2,403,047 | untracked | Local asset or reference | Untracked; approval and relationship to preview assets not established | Owner-approved assets or tracked preview asset if confirmed | **Uncertain—needs confirmation** |
| `docs/ponder-handoff-2026-11-14/PONDER_IMPORT_AUDIT.md` | 6,754 | untracked | Historical backend handoff documentation | November 14 historical claims; portions predate UI | Current migration review for UI status | **Keep on PC** |
| `docs/ponder-handoff-2026-11-14/PONDER_IMPORT_CHECKLIST.md` | 4,718 | untracked | Historical backend handoff documentation | November 14 historical claims; portions predate UI | Current migration review for UI status | **Keep on PC** |
| `docs/ponder-handoff-2026-11-14/PRECISIONAI_ARCHITECTURE.md` | 7,097 | untracked | Historical backend handoff documentation | November 14 historical claims; portions predate UI | Current migration review for UI status | **Keep on PC** |
| `docs/ponder-handoff-2026-11-14/PRECISIONAI_DEVELOPMENT_STATUS.md` | 8,536 | untracked | Historical backend handoff documentation | November 14 historical claims; portions predate UI | Current migration review for UI status | **Keep on PC** |
| `docs/ponder-handoff-2026-11-14/PRECISIONAI_FILE_MAP.md` | 16,661 | untracked | Historical backend handoff documentation | November 14 historical claims; portions predate UI | Current migration review for UI status | **Keep on PC** |
| `docs/PrecisionAI-Ponder-Handoff-2026-11-14.zip` | 33,839 | untracked | Historical handoff archive | Present; archive contents not audited | Unpacked historical handoff for reference | **Keep on PC** |
| `focus_check.py` | 734 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `geforce_capture_test.png` | 1,318,076 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `geforce_detection_preview.png` | 2,054,056 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `inference_engine.py` | 8,892 | untracked | PC capture, inference, input or visualization backend | Static source and historical handoff; input test records not found; see CURRENT_STATE | — | **Keep on PC** |
| `input_manager.py` | 11,316 | untracked | PC capture, inference, input or visualization backend | Static source and historical handoff; input test records not found; see CURRENT_STATE | — | **Keep on PC** |
| `Launch-Preview.bat` | 360 | tracked | Development preview launcher | Static inspection: creates venv, installs requirements, launches UI; not run | Future installer, not yet implemented | **Move to laptop** |
| `live_pipeline.py` | 7,081 | untracked | PC capture, inference, input or visualization backend | Static source and historical handoff; input test records not found; see CURRENT_STATE | — | **Keep on PC** |
| `main.py` | 29,408 | tracked | UI preview source, dependency, instructions or verification | Tracked at 7824bba; saved verification/results.json reports Linux offscreen passes | — | **Move to laptop** |
| `models/PHIAI_100K.onnx` | 37,801,716 | untracked | ONNX model for PC inference | Saved capture report identifies model and providers; no test run now | — | **Keep on PC** |
| `onnxruntime_profile__2026-11-12_21-33-57.json` | 1,388 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `phiai_stage_a_profile_2026-11-13_01-14-18.json` | 1,388 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `phiai_stage_a_profile_2026-11-13_01-15-05.json` | 1,384 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `PRECISIONAI_HARDWARE_COMPATIBILITY_REPORT.md` | 38,487 | untracked | Hardware compatibility report | Local report; claims not independently verified | — | **Keep on PC** |
| `README.md` | 6,640 | tracked | UI preview source, dependency, instructions or verification | Tracked at 7824bba; saved verification/results.json reports Linux offscreen passes | — | **Move to laptop** |
| `requirements.txt` | 17 | tracked | UI preview source, dependency, instructions or verification | Tracked at 7824bba; saved verification/results.json reports Linux offscreen passes | — | **Move to laptop** |
| `save_detection_preview.py` | 2,302 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `stage_a_audit.py` | 6,840 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `stage_b_center_crop.jpg` | 270,200 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `stage_b_compare.py` | 8,164 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `stage_b_letterbox.jpg` | 270,454 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `stage_b_preprocessing_comparison.jpg` | 137,274 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `stage_b_result.jpg` | 109,820 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `stage_b_stretch.jpg` | 269,858 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `stage_b_test.py` | 5,994 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `test_artifacts/capture_test_20261113_055846/capture_test_results.json` | 2,110 | untracked | Capture test evidence and output | Saved JSON reports historical capture and detections; no current rerun | — | **Keep on PC** |
| `test_artifacts/capture_test_20261113_055846/threshold_test_010.png` | 1,275,239 | untracked | Capture test evidence and output | Saved JSON reports historical capture and detections; no current rerun | — | **Keep on PC** |
| `test_artifacts/capture_test_20261113_055846/threshold_test_025.png` | 1,275,239 | untracked | Capture test evidence and output | Saved JSON reports historical capture and detections; no current rerun | — | **Keep on PC** |
| `test_artifacts/capture_test_20261113_055846/threshold_test_original.png` | 1,263,808 | untracked | Capture test evidence and output | Saved JSON reports historical capture and detections; no current rerun | — | **Keep on PC** |
| `test_artifacts/capture_test_20261113_060411/capture_test_results.json` | 3,058 | untracked | Capture test evidence and output | Saved JSON reports historical capture and detections; no current rerun | — | **Keep on PC** |
| `test_artifacts/capture_test_20261113_060411/threshold_test_010.png` | 1,742,984 | untracked | Capture test evidence and output | Saved JSON reports historical capture and detections; no current rerun | — | **Keep on PC** |
| `test_artifacts/capture_test_20261113_060411/threshold_test_025.png` | 1,742,984 | untracked | Capture test evidence and output | Saved JSON reports historical capture and detections; no current rerun | — | **Keep on PC** |
| `test_artifacts/capture_test_20261113_060411/threshold_test_original.png` | 1,730,901 | untracked | Capture test evidence and output | Saved JSON reports historical capture and detections; no current rerun | — | **Keep on PC** |
| `test_image.jpg` | 79,392 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `test_image_2.png` | 3,278,621 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `tests/test_visualization_pipeline.py` | 10,115 | untracked | Visualization pipeline tests | Historical handoff reports 10 passes, no saved test output; not rerun | — | **Keep on PC** |
| `threshold_test_010.png` | 2,091,537 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `threshold_test_025.png` | 2,083,350 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `threshold_test_original.png` | 2,071,433 | untracked | Historical experiment or output | File present; not run in this review | — | **Keep on PC** |
| `verification/account.png` | 66,418 | tracked | Saved UI screenshots and verification evidence | Recorded offscreen results; not independently rerun | — | **Move to laptop** |
| `verification/dashboard.png` | 32,054 | tracked | Saved UI screenshots and verification evidence | Recorded offscreen results; not independently rerun | — | **Move to laptop** |
| `verification/debug.png` | 48,378 | tracked | Saved UI screenshots and verification evidence | Recorded offscreen results; not independently rerun | — | **Move to laptop** |
| `verification/general.png` | 43,823 | tracked | Saved UI screenshots and verification evidence | Recorded offscreen results; not independently rerun | — | **Move to laptop** |
| `verification/goodbye.png` | 35,842 | tracked | Saved UI screenshots and verification evidence | Recorded offscreen results; not independently rerun | — | **Move to laptop** |
| `verification/input-1.png` | 49,332 | tracked | Saved UI screenshots and verification evidence | Recorded offscreen results; not independently rerun | — | **Move to laptop** |
| `verification/input-2.png` | 46,139 | tracked | Saved UI screenshots and verification evidence | Recorded offscreen results; not independently rerun | — | **Move to laptop** |
| `verification/license.png` | 28,537 | tracked | Saved UI screenshots and verification evidence | Recorded offscreen results; not independently rerun | — | **Move to laptop** |
| `verification/results.json` | 897 | tracked | Saved UI screenshots and verification evidence | Recorded offscreen results; not independently rerun | — | **Move to laptop** |
| `verification/support.png` | 33,978 | tracked | Saved UI screenshots and verification evidence | Recorded offscreen results; not independently rerun | — | **Move to laptop** |
| `verification/welcome.png` | 31,082 | tracked | Saved UI screenshots and verification evidence | Recorded offscreen results; not independently rerun | — | **Move to laptop** |
| `verify_preview.py` | 6,841 | tracked | UI preview source, dependency, instructions or verification | Tracked at 7824bba; saved verification/results.json reports Linux offscreen passes | — | **Move to laptop** |
| `visualization_data.py` | 3,469 | untracked | PC capture, inference, input or visualization backend | Static source and historical handoff; input test records not found; see CURRENT_STATE | — | **Keep on PC** |
| `VISUALIZATION_PIPELINE.md` | 3,112 | untracked | PC capture, inference, input or visualization backend | Static source and historical handoff; input test records not found; see CURRENT_STATE | — | **Keep on PC** |
| `window_geometry.py` | 1,855 | untracked | PC capture, inference, input or visualization backend | Static source and historical handoff; input test records not found; see CURRENT_STATE | — | **Keep on PC** |

Credential filename screening and source inspection found no obvious credential files or required secret environment-variable names within the inspected project files; this is not a guarantee that secrets are absent. No secret values were recorded. Any discovered local credentials: **Private local configuration—transfer separately**, never GitHub or customer packages. Asset copies with similar names in `DATA IM/` and `assets/` have different SHA-256 hashes; neither is classified as an identical duplicate.
