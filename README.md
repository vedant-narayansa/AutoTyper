# AutoTyper

A desktop app that types text into the currently focused window with configurable timing and human-like variation.

## Features

- Adjustable typing speed (WPM)
- Optional random per-character delay (human-like variation)
- Optional punctuation and newline/paragraph pause multipliers
- Optional startup delay before typing begins
- Optional progress bar and elapsed-time display
- Stop typing from the UI at any time
- Protected mode: confirmation countdown before typing starts
- Preset profiles: Fast, Natural, Stealth
- Import/export settings as JSON
- Persistent settings with schema versioning and migration support
- Multi-language UI: English, Chinese, Spanish, Portuguese, Russian, French

## Notes On Current Scope

- Global hotkey stop (for example Esc) is not implemented.
- Pause/resume exists in the worker implementation, but there is no pause/resume UI control yet.

## Requirements

- Python 3.7+
- PySide6
- pynput

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run

```bash
python main.py
```

## Usage

1. Enter text in the input box.
2. Configure WPM, random delay, and pause multipliers.
3. Optionally select a preset profile and apply it.
4. Optionally enable protected mode.
5. Click Start Typing and place focus in the target app.
6. Click Stop to cancel at any time.

## Build Executable (PyInstaller)

```bash
pyinstaller --onefile --windowed main.py
```

## Testing

```bash
python -m unittest -v
```

## License

MIT
