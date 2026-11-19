Precision AI — Electron floating splash test

1. Unzip into C:\Users\amanu\PrecisionAI\ (merge the assets folder).
   The archive adds main.js, splash.html, splash-preload.js and three assets.
   It does not replace the original full-animation WebP or any Python file.
2. Open PowerShell:
     cd C:\Users\amanu\PrecisionAI
     .\node_modules\.bin\electron.cmd main.js

Without index.html: shows transparent logo assembly, holds briefly,
then disassembles and exits. No audio.

With index.html in the project root: also creates the main Electron window
hidden and shows it after splash assembly and HTML window readiness.
Closing the Electron window plays the disassembly and exits.

NOTE: HTML window readiness does not mean the Python backend/model is ready.
A backend-ready signal will be needed for a full future integration.
