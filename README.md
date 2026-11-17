# Precision AI — temporary desktop preview

Standalone Python / PySide6 desktop preview. No Electron source project or five separate Input Support source files were supplied. The two JPEGs referenced by the UI are provisional placeholders pending approval. The two MOVs used by the preview are included in `assets/`. The older tuning screenshot is reference only: Configurations is empty; Account shows its approved visual layout; the existing Customer Dashboard now appears in the main Dashboard tab.

## Windows launch

1. Install **64-bit Python 3.12** with the Python launcher (`py`) enabled.
2. Extract the entire ZIP to a local folder, for example `C:\PrecisionAI-preview`. Do not run inside the ZIP.
3. Double-click **Launch-Preview.bat**. On the first launch, an internet connection is required to download PySide6 into the local `.venv` folder.
4. The welcome video plays, then the main window opens. Drag the title bar to move the window. The × button plays the goodbye video and closes the app.

Equivalent commands in Windows Command Prompt, from the extracted project directory:

```bat
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe main.py
```

Subsequent launches can run `.venv\Scripts\python.exe main.py` directly, without reinstalling dependencies. For design inspection without animations: `.venv\Scripts\python.exe main.py --no-animation`.

## Click-through behavior

- All five main tabs connect. Configurations intentionally has no content. Account now displays the approved visual design.
- Input Support has two pages, working wrapping arrows, driver/API selection, and the supplied segmented selectors. No Macro profiles row.
- The main Dashboard contains the unchanged Customer Dashboard layout, with Dashboard, Orders, Subscriptions, Tickets, and Logout menu selections. The right side stays empty. The displayed email is the fictitious `customer01@example.com`; Logout displays a preview notice.
- Settings has General and Debug, with working arrows. Toggles, accent swatches (including custom color), language/model selectors, and FPS slider respond. Settings persist while navigating within this run. The model choices are illustrative placeholders, not loaded models. Accent selection changes the selected swatch and name; the authoritative navy shell stays navy.
- Debug has the three reference subtabs (including the reference's “Neutral network” label). Start/Stop and Clear change the simulated preview. Save/Open/Delete operate on one session held in memory. No audit files are written.
- License opens License Active. Support details opens the supplied supporting screen. Continue and Back to Dashboard return to the Customer Dashboard; the Support Details back arrow returns to the main window. The left artwork areas are blank black, as requested.
- Copy support details copies clearly marked **simulated reference data** to the clipboard. Version, license, device ID, and dates reproduce reference content; the displayed customer email is fictitious; they do not represent a real account or authorization.
- Apply, Uninstall, Import, console, portal, update, removal, folder, export, and logout actions display preview notices. No drivers, startup/tray registration, screen capture, AI, subscriptions, accounts, or external services are touched. Settings and sessions reset when the app is restarted.

## Design and assets

The Account avatar photo is displayed from the user-supplied cover/avatar reference; its indigo cover is a visual placeholder. The navy shell and controls are rebuilt as native clickable Qt widgets from the screenshots, with Segoe UI preferred on Windows. This is a visual reconstruction, not an original-source or pixel-identical implementation; font metrics and native selectors can vary by OS. Resizing uses the operating system’s native edge and corner resize operation on the frameless window. The original Customer Dashboard content has been moved from Account into Dashboard; the Account tab displays the approved sidebar, cover and circular avatars, Overview, Personal details, Security, Account details, Connections, compact password notice, and Save Changes / Reset Changes buttons. Account-specific controls are presentation only: no editing, saving, resetting, warnings, sidebar navigation, authentication, verification, connections, or device actions have been wired. These behaviors await the user’s separate logic requirements. No new Configuration design, branding, or backend was added. The License Active shield uses a crop directly from the supplied screenshot. The videos are played with their original bytes, aspect ratios, and durations; they have not been converted or edited. The animation surface fits the full original frame without stretching or cropping. Spare space is filled with the decoded video’s own edge color, blending the side or top/bottom margins into the same dark background instead of adding black player bars. This also adapts when the window is resized. Both supplied videos contain video only, with no audio stream.

## Verification

Run in the provided Linux environment with Qt's offscreen platform. `verification/results.json` records passing checks for all tabs, both Input pages, both Settings pages, arrows, control persistence, supporting navigation, Debug subtabs/sessions, original video decoding, and the welcome → main / close → goodbye lifecycle. The original videos decoded 78 and 58 frames respectively and reached EndOfMedia. SHA-256 hashes are in the results file. Screenshots of each page and both animations are included under `verification/`. Playback checks also verify that all four surface corners match the decoded video background.

Windows execution has **not** been tested in this environment. Windows instructions above use the same pinned Qt version tested on Linux. The window opens at **750 × 500 logical pixels**. Drag any edge or corner to resize it (minimum 420 × 320). At higher Windows display scaling, the physical pixel size follows the OS scale. Main tabs wrap on narrow windows. Content pages scroll internally when needed, including horizontally at narrow widths; the main navigation and bottom action bar stay visible. Smaller typography and spacing keep the compact layout usable. Existing Input Support and Settings page arrows remain available within their pages.

To repeat automated checks:

```bat
.venv\Scripts\python.exe verify_preview.py
```

The verification script uses an offscreen Qt window, exercises the actual widgets, renders screenshots, and decodes both original MOV files. It does not contact a backend.

## Laptop handoff

See `docs/LAPTOP_SETUP.md` for a fresh Windows development setup and `docs/migration-review/` for the inventory, current state, boundaries and remaining decisions. The PC-only backend and models are not part of this UI preview repository. This is not a customer installer.

## Application icon

The preview uses `assets/precision-ai.ico` for its window/taskbar icon and sets the Windows AppUserModelID `PrecisionAI.DesktopPreview` before creating the Qt application. The icon uses a transparent-background version of the welcome-video brain artwork, with 16/24/32/48/64/128/256-pixel ICO entries. The original video is unchanged. Qt icon loading was checked on Linux; Windows taskbar grouping must be checked on Windows. Future packaged EXE and shortcut builds should embed/use this same ICO resource; this change does not create an installer or replace the Python executable icon on disk.
