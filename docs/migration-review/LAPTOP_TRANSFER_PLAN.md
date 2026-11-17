# Proposed laptop transfer plan

This is a proposal only; no files have been copied. Once the destination path, Windows version and asset choices are confirmed, use the current tracked UI source (`main.py`, `account_visual.py`), `requirements.txt`, `README.md`, `.gitignore`, `Launch-Preview.bat`, `verify_preview.py`, saved `verification/` evidence, both referenced `assets/*.mov`, and these review documents. `assets/8-Photo-8.jpg` and `assets/account-cover-reference.jpg` are code dependencies but are pending owner approval or replacement. Other reference JPGs are not directly required by current source. Do not silently include them. Git retrieval itself may include tracked assets; select the eventual transfer method after asset decisions and review repository content.

UI requires PySide6 6.10.2; README specifies 64-bit Python 3.12 and a fresh local virtual environment. The batch file uses `py -3` and installs requirements on every launch, so interpreter/version and network behavior need review on the laptop. Do not copy `.venv`; Windows playback and scaling need separate validation there. Existing launcher is development convenience, not a customer installer. No installer/build spec was identified.

Laptop: UI/loader visuals, approved assets, documentation and future packaging design. PC: capture, inference, input integration, model, native drivers, performance experiments and historical artifacts. Consult PC-side handoff docs as historical references; they predate the current UI. The user will provide approved images. Destination path and Windows version are unknown. No Downloads or external assets were inspected because none were specifically identified.

## PC preparation update

The intended laptop path is `%USERPROFILE%\Projects\PrecisionAI`; see `docs/LAPTOP_SETUP.md`. The owner has authorized the referenced JPEGs as provisional placeholders and current verification materials for the private development repository. Their final approval remains pending. The two `assets/` MOVs are retained; the different-hash `DATA IM/` versions stay on the PC. This update does not claim laptop installation or Windows verification.
