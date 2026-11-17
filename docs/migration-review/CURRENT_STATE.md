# Current state

## Approved designs and owner direction

The owner identifies the Account visual design as approved: sidebar, cover/avatar, Overview, account sections, password notice, Save Changes and Reset Changes. My Posts is excluded. Account behavior is intentionally unwired. The owner will supply approved images separately; existing image presence does not establish approval. Default 750 × 500, resizing and internal scrolling, original welcome/goodbye animations with matching background margins, and the Dashboard customer menu with fictitious `customer01@example.com` are the stated current design.

## Implemented visuals

Tracked `main.py` and `account_visual.py` implement the PySide6 preview. Dashboard, Account, Input Support, Settings/Debug and support screens exist. Configurations is undesigned/empty. Input Support and Settings/Debug are simulations. `assets/8-Photo-8.jpg` and `assets/account-cover-reference.jpg` are referenced by code but need asset approval or replacement before transfer; video paths are referenced directly. Slimmer branding/header/footer concepts are pending. The custom category-panel overlay is under discussion; technology and behavior are not finalized.

## Pending logic

Account editing, saving, resetting, navigation, authentication and connections are unwired. Backend integration, persistent customer data, configuration design, installer and overlay implementation are not established. Do not infer operational drivers, model integration, accounts, or services from preview controls.

## Evidence and limits

`verification/results.json` records PASS for UI navigation, resize/scroll, simulated sessions, video lifecycle and background matching, with 78/58 decoded frames. README describes Linux Qt offscreen verification; this review did not rerun it, and Windows execution is explicitly untested there. It is evidence of a prior test, not proof on the laptop. Saved `test_artifacts/capture_test_20261113_060411/capture_test_results.json` records 674 processed frames and two detections under two thresholds in one historical run; it is not accuracy or performance validation. Historical handoff reports a native capture smoke test and 10 mostly synthetic test passes without saved test output. It says input stage was owner-validated but original dedicated input test records were not found: independent verification is unavailable. No launcher, capture, input or performance tests were run in this inventory.
