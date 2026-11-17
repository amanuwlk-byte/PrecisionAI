# Packaging boundaries

These are proposed boundaries, not a completed package or release specification.

- **Private development:** source, test scripts, local virtual environments, screenshots, logs, hardware reports, models and historical artifacts as needed by developers. The PC-only backend and model remain on the PC under the current scope. Review asset rights and embedded reference data before any distribution.
- **Customer installer/application:** only approved runtime code, explicitly approved assets, required runtime dependencies and installation/repair components after design and review. The batch preview and its automatic pip install are not a finished installer. No package definition is present.
- **Customer-generated data:** future settings, profiles and exports should be stored separately from application binaries with an explicit retention and migration design; current preview settings and debug sessions are in-memory simulations.
- **Server-only secrets:** server credentials, signing material, API keys and private configuration must remain outside customer installers, GitHub and logs. If laptop development genuinely needs private local configuration, transfer it separately using an agreed secure method; do not include values in this inventory. No required secret variable names were found in inspected source; verify again when integration is designed.

Existing `.gitignore` only excludes `.venv`, bytecode and cache; it does not provide comprehensive secret protection. Review before any future Git staging or release.
