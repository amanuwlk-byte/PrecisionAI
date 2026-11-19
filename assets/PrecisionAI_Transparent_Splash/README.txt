PRECISION AI — TRANSPARENT STARTUP / GOODBYE PREVIEW

What this includes
------------------
- precision_splash.py: independent transparent Qt splash elements
- preview_splash.py: runnable preview (fake demo progress, then goodbye)
- assets/precision_brain_transparent.png: original uploaded cyan brain logo,
  with only its white matte removed for transparency

Preserved appearance
--------------------
- Original cyan brain logo and glow; no redesign
- White PRECISION AI text
- Independent percent during startup (NO loading bar)
- Exact thank-you message during shutdown
- No background rectangle, no title bar, no sound, no old video
- Startup welcomes first; then logo gently pulses and progress appears

Windows: try the preview
------------------------
1. Extract or copy all files and the assets folder into:
   C:\Users\amanu\PrecisionAI\
2. Open PowerShell and run:

   cd "C:\Users\amanu\PrecisionAI"
   .\.venv\Scripts\python.exe preview_splash.py

This bypasses the PowerShell script execution policy completely.
Requires the Qt binding already used by your application (PySide6, PyQt6,
or PyQt5). No separate video player is used.

Integrating into the real launcher
----------------------------------
IMPORTANT: This package does NOT edit or replace your existing main.py.
Once we have the actual main.py, replace its current MOV splash call with
PrecisionSplash and connect real initialization milestones to set_progress().
Do not simulate loading percentages in a shipped application.

Minimal code outline within your existing QApplication lifecycle:

    from precision_splash import PrecisionSplash
    splash = PrecisionSplash("startup")
    splash.show()
    splash.set_progress(25)    # after actual task succeeds
    splash.set_progress(65)    # after another actual task succeeds
    splash.set_progress(100)   # after all startup tasks succeed
    splash.close()
    launcher.show()

To show the goodbye screen, create PrecisionSplash("goodbye") during your
existing shutdown flow, show it, and close it after your chosen duration.

Sizing and timing defaults can be changed in precision_splash.py once you've
seen the preview. The window is 460x320 logical pixels but completely
transparent around the content, so it does not create a visible black box.

Note: white text can be hard to see over a bright desktop. A tiny dark text
shadow improves contrast without creating an opaque rectangle.
