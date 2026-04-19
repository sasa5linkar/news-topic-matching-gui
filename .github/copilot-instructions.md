# Copilot Instructions

This repository is a standalone Windows GUI for local topic-ranking models.

- Prefer the repo-local `.venv` environment.
- If Python is missing on Windows, use `uv` to install Python 3.11 first.
- Install runtime dependencies with `python -m pip install -r requirements.txt`.
- Run the GUI with `./scripts/run_gui.ps1`.
- Build the executable with `./scripts/build_windows_exe.ps1`.
- Never commit trained checkpoints under `models/`.
- Local model folders are discovered from `models/` and must remain separate
  from git history.
