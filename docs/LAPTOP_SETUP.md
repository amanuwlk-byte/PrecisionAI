# Laptop setup (Windows PowerShell)

The private repository requires a GitHub account with access and Git installed and authenticated. Install 64-bit Python 3.12 with the Windows Python launcher and ensure the laptop has network access. These steps are for the laptop; they have not been run there.

```powershell
New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\Projects" | Out-Null
Set-Location "$env:USERPROFILE\Projects"
git clone https://github.com/amanuwlk-byte/PrecisionAI.git PrecisionAI
Set-Location "$env:USERPROFILE\Projects\PrecisionAI"
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

For a design-only launch without videos, use `.\.venv\Scripts\python.exe main.py --no-animation`. The existing `Launch-Preview.bat` is a development convenience that chooses `py -3` and runs pip on each invocation; the explicit commands above select Python 3.12. Run verification separately with `.\.venv\Scripts\python.exe verify_preview.py`. Windows playback, scaling and verification have not yet been tested on the laptop.

The two referenced JPEGs are provisional placeholders pending approval. The two MOVs in `assets/` are those used by the current preview. Similarly named `DATA IM/` videos on the PC have different SHA-256 hashes and are not included; no equivalence is assumed. Backend, models, native capture/input and performance testing remain on the PC. This repository is a development workspace, not a customer installer.
