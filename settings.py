import base64
import json
import os
import sys
from typing import Any, Dict

from PySide6.QtCore import QSettings

SETTINGS_SCHEMA_VERSION = 2
SETTINGS_FILE_NAME = "settings.json"

PRESETS: Dict[str, Dict[str, Any]] = {
    "Fast": {
        "wpm": 160,
        "random_delay": 10,
        "human_like": True,
        "start_delay": 1.0,
        "show_progress": True,
        "protected_mode": False,
        "punctuation_pause_multiplier": 1.4,
        "newline_pause_multiplier": 1.8,
    },
    "Natural": {
        "wpm": 60,
        "random_delay": 50,
        "human_like": True,
        "start_delay": 3.0,
        "show_progress": True,
        "protected_mode": False,
        "punctuation_pause_multiplier": 2.0,
        "newline_pause_multiplier": 3.0,
    },
    "Stealth": {
        "wpm": 25,
        "random_delay": 90,
        "human_like": True,
        "start_delay": 4.0,
        "show_progress": False,
        "protected_mode": True,
        "punctuation_pause_multiplier": 2.8,
        "newline_pause_multiplier": 4.0,
    },
}


class SettingsManager:
    def __init__(self, app_name: str = "AutoTyper", org_name: str = "AutoTyperProject"):
        self.app_name = app_name
        self.org_name = org_name
        self.settings_file = self._get_settings_file_path()
        self.settings: Dict[str, Any] = {}
        self._load()

    def _get_settings_file_path(self) -> str:
        if sys.platform == "win32":
            base = os.getenv("APPDATA", os.path.expanduser("~"))
            config_dir = os.path.join(base, self.org_name, self.app_name)
        elif sys.platform == "darwin":
            base = os.getenv("HOME", os.path.expanduser("~"))
            config_dir = os.path.join(base, "Library", "Application Support", self.org_name, self.app_name)
        else:
            base = os.getenv("XDG_CONFIG_HOME", os.path.expanduser("~/.config"))
            config_dir = os.path.join(base, self.org_name, self.app_name)

        os.makedirs(config_dir, exist_ok=True)
        return os.path.join(config_dir, SETTINGS_FILE_NAME)

    def _get_defaults(self) -> Dict[str, Any]:
        return {
            "wpm": 60,
            "random_delay": 50,
            "human_like": True,
            "start_delay": 3.0,
            "show_progress": True,
            "protected_mode": False,
            "punctuation_pause_multiplier": 2.0,
            "newline_pause_multiplier": 3.0,
            "language": "English",
            "preset_profile": "Natural",
            "geometry": "",
            "_schema_version": SETTINGS_SCHEMA_VERSION,
        }

    def _load(self) -> None:
        loaded: Dict[str, Any] = {}

        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
            except (json.JSONDecodeError, OSError):
                loaded = {}

        if not loaded:
            loaded = self._load_legacy_qsettings()

        current_version = int(loaded.get("_schema_version", 0)) if loaded else 0
        if current_version < SETTINGS_SCHEMA_VERSION:
            loaded = self._migrate_settings(loaded, current_version)

        defaults = self._get_defaults()
        for key, value in defaults.items():
            loaded.setdefault(key, value)

        self.settings = loaded
        self._save()

    def _load_legacy_qsettings(self) -> Dict[str, Any]:
        legacy = QSettings("MyCompany", "AutoTyper")
        keys = legacy.allKeys()
        if not keys:
            return {}

        defaults = self._get_defaults()
        converted: Dict[str, Any] = {}

        for key, default in defaults.items():
            if key in ("_schema_version", "preset_profile"):
                continue
            value = legacy.value(key, None)
            if value is None:
                continue

            if key == "geometry":
                try:
                    converted[key] = bytes(value.toBase64()).decode("ascii")
                except Exception:
                    continue
                continue

            try:
                if isinstance(default, bool):
                    if isinstance(value, str):
                        converted[key] = value.lower() in ("1", "true", "yes")
                    else:
                        converted[key] = bool(value)
                elif isinstance(default, int):
                    converted[key] = int(value)
                elif isinstance(default, float):
                    converted[key] = float(value)
                else:
                    converted[key] = value
            except (TypeError, ValueError):
                continue

        if converted:
            converted["_schema_version"] = SETTINGS_SCHEMA_VERSION
        return converted

    def _migrate_settings(self, old_settings: Dict[str, Any], old_version: int) -> Dict[str, Any]:
        migrated = dict(old_settings)

        if old_version < 1:
            if "typing_speed" in migrated and "wpm" not in migrated:
                migrated["wpm"] = int(migrated.pop("typing_speed"))

        if old_version < 2:
            defaults = self._get_defaults()
            for key in (
                "punctuation_pause_multiplier",
                "newline_pause_multiplier",
                "protected_mode",
                "preset_profile",
            ):
                migrated.setdefault(key, defaults[key])

        migrated["_schema_version"] = SETTINGS_SCHEMA_VERSION
        return migrated

    def _normalize_for_json(self, value: Any) -> Any:
        if isinstance(value, (str, int, float, bool)) or value is None:
            return value
        if isinstance(value, bytes):
            return base64.b64encode(value).decode("ascii")
        return str(value)

    def _save(self) -> None:
        serializable = {k: self._normalize_for_json(v) for k, v in self.settings.items()}
        with open(self.settings_file, "w", encoding="utf-8") as f:
            json.dump(serializable, f, indent=2, sort_keys=True)

    def get(self, key: str, default: Any = None) -> Any:
        return self.settings.get(key, default)

    def set(self, key: str, value: Any) -> None:
        self.settings[key] = value

    def save(self) -> None:
        self.settings["_schema_version"] = SETTINGS_SCHEMA_VERSION
        self._save()

    def clear(self) -> None:
        self.settings = self._get_defaults()
        self._save()

    def export_settings(self) -> Dict[str, Any]:
        exported = dict(self.settings)
        exported.pop("_schema_version", None)
        return exported

    def import_settings(self, settings_dict: Dict[str, Any]) -> bool:
        if not isinstance(settings_dict, dict):
            return False

        defaults = self._get_defaults()
        known_keys = set(defaults.keys()) - {"_schema_version"}
        imported: Dict[str, Any] = {}

        for key, value in settings_dict.items():
            if key not in known_keys:
                continue

            expected = defaults[key]
            try:
                if isinstance(expected, bool):
                    if isinstance(value, str):
                        imported[key] = value.lower() in ("1", "true", "yes")
                    else:
                        imported[key] = bool(value)
                elif isinstance(expected, int):
                    imported[key] = int(value)
                elif isinstance(expected, float):
                    imported[key] = float(value)
                elif isinstance(expected, str):
                    imported[key] = str(value)
                else:
                    imported[key] = value
            except (TypeError, ValueError):
                return False

        if not imported:
            return False

        self.settings.update(imported)
        self.save()
        return True

    def apply_preset(self, preset_name: str) -> bool:
        preset = PRESETS.get(preset_name)
        if not preset:
            return False

        self.settings.update(preset)
        self.settings["preset_profile"] = preset_name
        self.save()
        return True
