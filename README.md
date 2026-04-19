# News Topic Matching GUI

Windows-first desktop GUI for ranking Serbian news topics with local
SentenceTransformer checkpoints trained in the main research repo.

The app is intentionally simple:

- choose a local model from `models/`
- paste article text into one input box
- use `Paste Clipboard` or `Paste and Run` for one-click clipboard input
- click the `Run Ranking` button or press `Ctrl+Enter`
- get the top 5 ranked topics from most likely to least likely

The repository does **not** commit model checkpoints. The whole `models/`
folder is gitignored because trained checkpoints are too large for normal git
hosting.

## What this supports

- local SentenceTransformer checkpoints saved by the training flow in
  `news-topic-matching-sr/semantic-topic-linking/models/`
- the 35-topic label set used by the current normalized dataset
- local checkpoints that need `trust_remote_code`, such as GTE-derived folders
  that include `configuration.py` or `modeling.py`

## Quick start on Windows

### If Python is already installed

```powershell
Push-Location "e:/Github/news-topic-matching-gui"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item -Recurse -Force "e:/Github/news-topic-matching-sr/semantic-topic-linking/models/minilm-split-baseline" "./models/minilm-split-baseline"
.\scripts\run_gui.ps1
Pop-Location
```

### If Python is not installed

Use `uv` first, then create the virtual environment.

```powershell
powershell -ExecutionPolicy Bypass -c "irm https://astral.sh/uv/install.ps1 | iex"
uv python install 3.11
Push-Location "e:/Github/news-topic-matching-gui"
uv venv .venv --python 3.11
.\.venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
Copy-Item -Recurse -Force "e:/Github/news-topic-matching-sr/semantic-topic-linking/models/minilm-split-baseline" "./models/minilm-split-baseline"
.\scripts\run_gui.ps1
Pop-Location
```

## Models

Place local model folders under `models/`.

Example:

```text
models/
  minilm-split-baseline/
  gte-multilingual-base-split-baseline-512-lr1e5/
```

The dropdown refreshes from the local `models/` folder whenever it is opened.
Only local directories that look like SentenceTransformer checkpoints are shown.

## Running the GUI

Once dependencies are installed and at least one model folder exists under
`models/`, run:

```powershell
.\scripts\run_gui.ps1
```

The GUI shows:

- a model dropdown
- one large input text area
- `Paste Clipboard` and `Paste and Run` actions for faster clipboard workflow
- mouse wheel and arrow-key model switching on the dropdown for fewer clicks
- a `Run Ranking` button, plus `Clear Text` and `Refresh Models`
- a visible running indicator and status message while inference is in progress
- a ranked output table with topic number, topic name, and cosine similarity

## Building a Windows executable

The repository includes a helper script for a PyInstaller build.

```powershell
.\scripts\build_windows_exe.ps1
```

That produces a Windows desktop build under `dist/NewsTopicMatcherGUI/`.
After the build completes, copy the local `models/` folder next to
`NewsTopicMatcherGUI.exe` before running the executable.

## Agent instructions

If you want an AI coding agent to install or run this repo, start with
`AGENTS.md`. For GitHub Copilot in VS Code, workspace instructions are also
included in `.github/copilot-instructions.md`.
