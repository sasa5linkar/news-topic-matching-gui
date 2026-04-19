# Agent Setup Notes

Use these steps when asked to install, run, or package this repository.

## Environment

1. Prefer the repo-local virtual environment at `.venv`.
2. If Python is not available on Windows, install `uv`, then run
   `uv python install 3.11`.
3. Create the environment with either:
   - `python -m venv .venv`
   - `uv venv .venv --python 3.11`
4. Activate PowerShell environments with `.\.venv\Scripts\Activate.ps1`.
5. Install runtime dependencies with `python -m pip install -r requirements.txt`
   or `uv pip install -r requirements.txt`.

## Models

1. Never commit anything under `models/` except `models/README.md`.
2. Copy trained local checkpoints into `models/` before running the GUI.
3. The expected test model path is `models/minilm-split-baseline/`.

## Run

1. Use `./scripts/run_gui.ps1` from the repo root.
2. If a Python path must be passed explicitly, use:
   `./scripts/run_gui.ps1 -Python ./.venv/Scripts/python.exe`

## Build executable

1. Install build dependencies with `python -m pip install -r requirements-build.txt`.
2. Run `./scripts/build_windows_exe.ps1`.
3. After the build, copy the local `models/` folder next to the generated exe.

## Notes

1. The GUI is Windows-first and uses Tkinter to avoid extra GUI dependencies.
2. The app auto-detects local model folders that contain `modules.json`.
3. If a model folder contains `configuration.py` or `modeling.py`, the loader
   enables `trust_remote_code` automatically.
