# AutoTyper

A desktop app that types text into the currently focused window with configurable timing and human-like variation.

## Features

- Adjustable typing speed (WPM)
- Optional random per-character delay (human-like variation)
- Optional punctuation and newline/paragraph pause multipliers
- Special keys inside the text: arrow keys, Enter, Tab, key combos, and pauses (see below)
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

WPM can be entered directly up to 1,000; actual typing speed depends on the system and timing settings.

## Special Keys

Put a command in braces anywhere in the text and AutoTyper presses that key at that point instead of typing it. Use the **Insert special key** picker under the text box to drop one in at the cursor, or type it yourself. Commands are case-insensitive.

| Command | What it does |
| --- | --- |
| `{DOWN}` `{UP}` `{LEFT}` `{RIGHT}` | Arrow keys |
| `{ENTER}` `{TAB}` `{SPACE}` `{BACKSPACE}` `{DELETE}` `{ESC}` | Common keys |
| `{HOME}` `{END}` `{PGUP}` `{PGDN}` `{INSERT}` `{F1}`–`{F12}` | Navigation and function keys |
| `{DOWN 3}` | Press a key 3 times (1–999) |
| `{CTRL+A}` `{SHIFT+TAB}` `{CTRL+SHIFT+LEFT}` | Key combos (modifiers: `CTRL`, `SHIFT`, `ALT`, `WIN`) |
| `{WAIT 2}` | Pause for 2 seconds (decimals allowed, max 600) |

Example: `Name: Alex{TAB}Age: 30{DOWN 2}{HOME}Done`

Anything in braces that isn't a recognized command, like `{name}` or code such as `{ return x; }`, is typed literally.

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
