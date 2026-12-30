"""Special key commands embedded in the text to type.

Commands are written in braces and are case-insensitive:
    {DOWN}            press the down arrow once
    {DOWN 3}          press it 3 times
    {CTRL+A}          key combo (modifiers: CTRL, SHIFT, ALT, WIN)
    {CTRL+SHIFT+LEFT} combos can hold several modifiers
    {WAIT 1.5}        pause for 1.5 seconds without typing

Anything in braces that isn't a recognized command (e.g. "{name}") is typed literally.
"""
import re

from pynput.keyboard import Key

MAX_REPEAT = 999
MAX_WAIT_SECONDS = 600

# Command name -> pynput Key attribute. Resolved with getattr since some keys
# (e.g. insert) don't exist on every platform.
_KEY_ATTRS = {
    "ENTER": "enter",
    "RETURN": "enter",
    "TAB": "tab",
    "SPACE": "space",
    "BACKSPACE": "backspace",
    "BKSP": "backspace",
    "DELETE": "delete",
    "DEL": "delete",
    "ESC": "esc",
    "ESCAPE": "esc",
    "UP": "up",
    "DOWN": "down",
    "LEFT": "left",
    "RIGHT": "right",
    "HOME": "home",
    "END": "end",
    "PGUP": "page_up",
    "PAGEUP": "page_up",
    "PGDN": "page_down",
    "PAGEDOWN": "page_down",
    "INSERT": "insert",
    "INS": "insert",
    "CAPSLOCK": "caps_lock",
    **{f"F{n}": f"f{n}" for n in range(1, 13)},
}

_MODIFIER_ATTRS = {
    "CTRL": "ctrl",
    "CONTROL": "ctrl",
    "SHIFT": "shift",
    "ALT": "alt",
    "WIN": "cmd",
    "CMD": "cmd",
}


def _resolve(attrs):
    resolved = {}
    for name, attr in attrs.items():
        key = getattr(Key, attr, None)
        if key is not None:
            resolved[name] = key
    return resolved


KEYS = _resolve(_KEY_ATTRS)
MODIFIERS = _resolve(_MODIFIER_ATTRS)

# Commands offered in the UI's "Insert special key" picker
INSERTABLE_COMMANDS = [
    "DOWN", "UP", "LEFT", "RIGHT",
    "ENTER", "TAB", "SHIFT+TAB", "BACKSPACE", "DELETE",
    "HOME", "END", "PGUP", "PGDN", "ESC",
    "CTRL+A", "CTRL+C", "CTRL+V", "CTRL+X", "CTRL+Z",
    "WAIT",
]

_TOKEN_RE = re.compile(r"\{([^{}\r\n]+)\}")


def _parse_command(body):
    """Parse the inside of a {...} token. Returns an action tuple, or None if not a command."""
    parts = body.split()
    if not parts or len(parts) > 2:
        return None
    name = parts[0]
    arg = parts[1] if len(parts) == 2 else None

    if name.upper() == "WAIT":
        try:
            seconds = float(arg) if arg is not None else 1.0
        except ValueError:
            return None
        if not 0 < seconds <= MAX_WAIT_SECONDS:
            return None
        return ('wait', seconds)

    count = 1
    if arg is not None:
        if not arg.isdecimal():
            return None
        count = int(arg)
        if not 1 <= count <= MAX_REPEAT:
            return None

    *mod_names, key_name = name.split('+')
    modifiers = []
    for mod in mod_names:
        if mod.upper() not in MODIFIERS:
            return None
        modifiers.append(MODIFIERS[mod.upper()])

    if key_name.upper() in KEYS:
        key = KEYS[key_name.upper()]
    elif key_name.upper() in MODIFIERS:
        key = MODIFIERS[key_name.upper()]
    elif modifiers and len(key_name) == 1:
        # Lowercase so {CTRL+A} doesn't also press shift
        key = key_name.lower()
    else:
        return None

    return ('keys', tuple(modifiers), key, count)


def parse_special_keys(text):
    """Split text into typing actions.

    Returns a list of tuples:
        ('char', c)                      type a single character
        ('keys', modifiers, key, count)  press key count times while holding modifiers
        ('wait', seconds)                pause without typing
    """
    actions = []
    pos = 0
    for match in _TOKEN_RE.finditer(text):
        command = _parse_command(match.group(1))
        if command is None:
            continue
        actions.extend(('char', c) for c in text[pos:match.start()])
        actions.append(command)
        pos = match.end()
    actions.extend(('char', c) for c in text[pos:])
    return actions
