"""Role 1 save format, migration, validation, and atomic persistence API."""

import copy
import json
import math
import os
import shutil
import sys


SAVE_VERSION = 2


def _script_save_path():
    return os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
            os.path.abspath(__file__)
        )))),
        "crypt_rush_save.json",
    )


def resolve_save_path():
    android_private = os.environ.get("ANDROID_PRIVATE")
    android_app = os.environ.get("ANDROID_APP_PATH") or os.environ.get("ANDROID_ARGUMENT")
    if android_app:
        directory = android_private or os.environ.get("HOME") or os.getcwd()
        try:
            os.makedirs(directory, exist_ok=True)
        except OSError:
            pass
        return os.path.join(directory, "crypt_rush_save.json")

    script_path = _script_save_path()
    if os.path.isfile(script_path):
        return script_path

    try:
        import pygame
        pygame_system = getattr(pygame, "system", None)
        get_pref_path = getattr(pygame_system, "get_pref_path", None)
        if callable(get_pref_path):
            directory = get_pref_path("CRYPT RUSH", "Crypt Rush")
            if directory:
                os.makedirs(directory, exist_ok=True)
                return os.path.join(directory, "crypt_rush_save.json")
    except (ImportError, AttributeError, OSError, RuntimeError):
        pass

    if sys.platform == "win32":
        directory = os.environ.get("APPDATA")
    elif sys.platform == "darwin":
        directory = os.path.join(os.path.expanduser("~"), "Library", "Application Support")
    else:
        directory = os.environ.get("XDG_CONFIG_HOME")
        if not directory:
            directory = os.path.join(os.path.expanduser("~"), ".config")
    if directory:
        directory = os.path.join(directory, "CRYPT RUSH")
        try:
            os.makedirs(directory, exist_ok=True)
            return os.path.join(directory, "crypt_rush_save.json")
        except OSError:
            pass
    return _script_save_path()


SAVE_PATH = resolve_save_path()


DEFAULT_SAVE = {
    "version": SAVE_VERSION,
    "gold": 0,
    "runs": 0,
    "meta": {},
    "unlocked": {
        "skills": ["dmg", "rate"],
        "supers": [],
        "modes": ["standard"],
        "characters": ["wizard"],
    },
    "collection": {
        "skills_seen": [],
        "skills_maxed": [],
        "supers_discovered": [],
        "enemies_seen": [],
        "bosses_defeated": [],
    },
    "records": {
        "standard": {
            "best_time": 0.0,
            "best_kills": 0,
            "best_score": 0,
            "wins": 0,
            "fastest_win": 0.0,
        },
        "infinity": {
            "best_time": 0.0,
            "best_kills": 0,
            "best_score": 0,
            "best_round": 0,
        },
    },
    "settings": {
        "master_volume": 0.7,
        "music_volume": 0.34,
        "sfx_volume": 1.0,
        "joystick_size": 28,
        "show_fps": False,
        "low_fx": True,
        "screen_shake": True,
        "flash": True,
    },
}


def default_save():
    return SaveData(copy.deepcopy(DEFAULT_SAVE))


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _valid_nonnegative_int(value, default=0):
    return value if _is_int(value) and value >= 0 else default


def _valid_nonnegative_float(value, default=0.0):
    if isinstance(value, bool):
        return default
    if isinstance(value, (int, float)):
        number = float(value)
        if number >= 0:
            return number
    return default


def _valid_volume(value, default):
    if (isinstance(value, bool) or not isinstance(value, (int, float))
            or isinstance(value, float) and not math.isfinite(value)):
        return default
    return min(1.0, max(0.0, value))


def _valid_string_list(value):
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, str)]


def _valid_bool(value, default):
    return value if isinstance(value, bool) else default


def _valid_meta(value):
    if not isinstance(value, dict):
        return {}
    result = {}
    for key, level in value.items():
        if isinstance(key, str):
            result[key] = _valid_nonnegative_int(level)
    return result


class SaveData(dict):
    """V2 save dict with legacy key aliases for existing Room 3/4 gameplay code."""

    _legacy_aliases = {
        "best_time": ("records", "standard", "best_time"),
        "best_kills": ("records", "standard", "best_kills"),
        "wins": ("records", "standard", "wins"),
        "fastest_win": ("records", "standard", "fastest_win"),
    }

    def __getitem__(self, key):
        if key in self._legacy_aliases:
            root, section, field = self._legacy_aliases[key]
            return self[root][section][field]
        return super().__getitem__(key)

    def __setitem__(self, key, value):
        if key in self._legacy_aliases:
            root, section, field = self._legacy_aliases[key]
            self[root][section][field] = value
            return
        super().__setitem__(key, value)

    def get(self, key, default=None):
        try:
            return self[key]
        except KeyError:
            return default

    def is_unlocked(self, kind, item_id, unlock_rule=None):
        return is_unlocked(self, kind, item_id, unlock_rule)

    def mark_skill_seen(self, item_id):
        mark_skill_seen(self, item_id)

    def mark_skill_maxed(self, item_id):
        mark_skill_maxed(self, item_id)

    def discover_super(self, item_id):
        discover_super(self, item_id)

    def mark_enemy_seen(self, item_id):
        mark_enemy_seen(self, item_id)

    def mark_boss_defeated(self, item_id):
        collection = self["collection"]
        if isinstance(collection, dict):
            bosses = collection.setdefault("bosses_defeated", [])
            if item_id not in bosses:
                bosses.append(item_id)

    def unlock(self, kind, item_id):
        return unlock(self, kind, item_id)


def _copy_unknown(raw, normalized):
    if not isinstance(raw, dict):
        return
    legacy_keys = {
        "best_time", "best_kills", "wins", "fastest_win", "runs",
    }
    for key, value in raw.items():
        if key not in normalized and key not in legacy_keys:
            normalized[key] = copy.deepcopy(value)


def _normalize_v2(raw):
    normalized = default_save()
    if not isinstance(raw, dict):
        return SaveData(normalized)

    normalized["gold"] = _valid_nonnegative_int(raw.get("gold"))
    normalized["runs"] = _valid_nonnegative_int(raw.get("runs"))
    normalized["meta"] = _valid_meta(raw.get("meta"))

    raw_unlocked = raw.get("unlocked")
    if isinstance(raw_unlocked, dict):
        for kind in ("skills", "supers", "modes", "characters"):
            normalized["unlocked"][kind] = _valid_string_list(raw_unlocked.get(kind))
        for key, value in raw_unlocked.items():
            if key not in normalized["unlocked"]:
                normalized["unlocked"][key] = copy.deepcopy(value)

    raw_collection = raw.get("collection")
    if isinstance(raw_collection, dict):
        for kind in ("skills_seen", "skills_maxed", "supers_discovered",
                     "enemies_seen", "bosses_defeated"):
            normalized["collection"][kind] = _valid_string_list(raw_collection.get(kind))
        for key, value in raw_collection.items():
            if key not in normalized["collection"]:
                normalized["collection"][key] = copy.deepcopy(value)

    raw_records = raw.get("records")
    if isinstance(raw_records, dict):
        raw_standard = raw_records.get("standard")
        if isinstance(raw_standard, dict):
            normalized["records"]["standard"]["best_time"] = _valid_nonnegative_float(
                raw_standard.get("best_time"))
            normalized["records"]["standard"]["best_kills"] = _valid_nonnegative_int(
                raw_standard.get("best_kills"))
            normalized["records"]["standard"]["best_score"] = _valid_nonnegative_int(
                raw_standard.get("best_score"))
            normalized["records"]["standard"]["wins"] = _valid_nonnegative_int(
                raw_standard.get("wins"))
            normalized["records"]["standard"]["fastest_win"] = _valid_nonnegative_float(
                raw_standard.get("fastest_win"))
            for key, value in raw_standard.items():
                if key not in normalized["records"]["standard"]:
                    normalized["records"]["standard"][key] = copy.deepcopy(value)
        raw_infinity = raw_records.get("infinity")
        if isinstance(raw_infinity, dict):
            for key in ("best_time", "best_kills", "best_score", "best_round"):
                normalized["records"]["infinity"][key] = (
                    _valid_nonnegative_float(raw_infinity.get(key))
                    if key == "best_time"
                    else _valid_nonnegative_int(raw_infinity.get(key))
                )
            for key, value in raw_infinity.items():
                if key not in normalized["records"]["infinity"]:
                    normalized["records"]["infinity"][key] = copy.deepcopy(value)
        for key, value in raw_records.items():
            if key not in normalized["records"]:
                normalized["records"][key] = copy.deepcopy(value)

    raw_settings = raw.get("settings")
    if isinstance(raw_settings, dict):
        normalized["settings"]["master_volume"] = _valid_volume(
            raw_settings.get("master_volume"), DEFAULT_SAVE["settings"]["master_volume"])
        normalized["settings"]["music_volume"] = _valid_volume(
            raw_settings.get("music_volume"), DEFAULT_SAVE["settings"]["music_volume"])
        normalized["settings"]["sfx_volume"] = _valid_volume(
            raw_settings.get("sfx_volume"), DEFAULT_SAVE["settings"]["sfx_volume"])
        joystick_size = raw_settings.get("joystick_size")
        normalized["settings"]["joystick_size"] = (
            min(48, max(16, joystick_size))
            if _is_int(joystick_size) else DEFAULT_SAVE["settings"]["joystick_size"])
        normalized["settings"]["show_fps"] = _valid_bool(
            raw_settings.get("show_fps"), DEFAULT_SAVE["settings"]["show_fps"])
        normalized["settings"]["low_fx"] = _valid_bool(
            raw_settings.get("low_fx"), DEFAULT_SAVE["settings"]["low_fx"])
        normalized["settings"]["screen_shake"] = _valid_bool(
            raw_settings.get("screen_shake"), True)
        normalized["settings"]["flash"] = _valid_bool(
            raw_settings.get("flash"), True)
        for key, value in raw_settings.items():
            if key not in normalized["settings"]:
                normalized["settings"][key] = copy.deepcopy(value)

    _copy_unknown(raw, normalized)
    normalized["version"] = SAVE_VERSION
    return SaveData(normalized)


def migrate(raw):
    """Upgrade legacy data to V2, or normalize already-valid V2 data."""
    if not isinstance(raw, dict):
        return default_save()

    version = raw.get("version")
    if version == SAVE_VERSION:
        return _normalize_v2(raw)
    if version is None or version == 1:
        migrated = default_save()
        migrated["gold"] = _valid_nonnegative_int(raw.get("gold"))
        migrated["runs"] = _valid_nonnegative_int(raw.get("runs"))
        migrated["meta"] = _valid_meta(raw.get("meta"))
        migrated["records"]["standard"]["best_time"] = _valid_nonnegative_float(
            raw.get("best_time"))
        migrated["records"]["standard"]["best_kills"] = _valid_nonnegative_int(
            raw.get("best_kills"))
        migrated["records"]["standard"]["wins"] = _valid_nonnegative_int(
            raw.get("wins"))
        migrated["records"]["standard"]["fastest_win"] = _valid_nonnegative_float(
            raw.get("fastest_win"))
        _copy_unknown(raw, migrated)
        migrated["version"] = SAVE_VERSION
        return SaveData(migrated)

    if _is_int(version) and version > SAVE_VERSION:
        normalized = _normalize_v2(raw)
        normalized["version"] = version
        return normalized
    return default_save()


def validate_save(data):
    if isinstance(data, SaveData):
        data = dict(data)
    return _normalize_v2(data)


def _backup(path, suffix=".bak"):
    if not os.path.isfile(path):
        return False
    try:
        shutil.copy2(path, path + suffix)
        return True
    except OSError:
        return False


def load(path=None):
    save_path = path or SAVE_PATH
    if not os.path.isfile(save_path):
        return SaveData(default_save())
    try:
        with open(save_path, "r", encoding="utf-8") as handle:
            raw = json.load(handle)
    except (OSError, ValueError, TypeError, AttributeError, json.JSONDecodeError):
        _backup(save_path, ".bak")
        return SaveData(default_save())

    if not isinstance(raw, dict):
        _backup(save_path, ".bak")
        return SaveData(default_save())

    version = raw.get("version")
    if _is_int(version) and version > SAVE_VERSION:
        return migrate(raw)

    migrated = migrate(raw)
    if version is None or version == 1:
        _backup(save_path, ".v1.bak")
        write(migrated, save_path)
    return migrated


def write(data, path=None):
    if isinstance(data, SaveData):
        version = data.get("version", SAVE_VERSION)
    elif isinstance(data, dict):
        version = data.get("version", SAVE_VERSION)
    else:
        return False
    if _is_int(version) and version > SAVE_VERSION:
        return False

    save_path = path or SAVE_PATH
    directory = os.path.dirname(save_path)
    if directory:
        try:
            os.makedirs(directory, exist_ok=True)
        except OSError:
            return False

    normalized = validate_save(data)
    tmp_path = save_path + ".tmp"
    try:
        with open(tmp_path, "w", encoding="utf-8") as handle:
            json.dump(normalized, handle, ensure_ascii=True, sort_keys=True)
            handle.flush()
            try:
                os.fsync(handle.fileno())
            except OSError:
                pass
        os.replace(tmp_path, save_path)
        return True
    except (OSError, TypeError, ValueError):
        try:
            if os.path.isfile(tmp_path):
                os.remove(tmp_path)
        except OSError:
            pass
        return False


def record_run(data, mode, result):
    if not isinstance(data, dict):
        return False
    mode = mode if isinstance(mode, str) else "standard"
    earned_gold = _valid_nonnegative_int(result.get("gold")) if isinstance(result, dict) else 0
    data["gold"] = _valid_nonnegative_int(data.get("gold")) + earned_gold
    data["runs"] = _valid_nonnegative_int(data.get("runs")) + 1

    records = data.setdefault("records", {})
    if mode == "infinity":
        infinity = records.setdefault("infinity", copy.deepcopy(DEFAULT_SAVE["records"]["infinity"]))
        result = result if isinstance(result, dict) else {}
        elapsed = _valid_nonnegative_float(result.get("time", result.get("best_time")))
        kills = _valid_nonnegative_int(result.get("kills", result.get("best_kills")))
        score = _valid_nonnegative_int(result.get("score", result.get("best_score")))
        round_number = _valid_nonnegative_int(result.get("round", result.get("best_round")))
        infinity["best_time"] = max(_valid_nonnegative_float(infinity.get("best_time")), elapsed)
        infinity["best_kills"] = max(_valid_nonnegative_int(infinity.get("best_kills")), kills)
        infinity["best_score"] = max(_valid_nonnegative_int(infinity.get("best_score")), score)
        infinity["best_round"] = max(_valid_nonnegative_int(infinity.get("best_round")), round_number)
    else:
        standard = records.setdefault("standard", copy.deepcopy(DEFAULT_SAVE["records"]["standard"]))
        result = result if isinstance(result, dict) else {}
        elapsed = _valid_nonnegative_float(result.get("time", result.get("best_time")))
        kills = _valid_nonnegative_int(result.get("kills", result.get("best_kills")))
        standard["best_time"] = max(_valid_nonnegative_float(standard.get("best_time")), elapsed)
        standard["best_kills"] = max(_valid_nonnegative_int(standard.get("best_kills")), kills)
        score = _valid_nonnegative_int(result.get("score", result.get("best_score")))
        standard["best_score"] = max(_valid_nonnegative_int(standard.get("best_score")), score)
        if isinstance(result, dict) and result.get("won") is True:
            standard["wins"] = _valid_nonnegative_int(standard.get("wins")) + 1
            fastest = _valid_nonnegative_float(standard.get("fastest_win"))
            if fastest <= 0 or elapsed < fastest:
                standard["fastest_win"] = elapsed
    return True


def mark_skill_seen(data, item_id):
    if not isinstance(data, dict) or not isinstance(item_id, str):
        return False
    collection = data.setdefault("collection", {})
    seen = collection.setdefault("skills_seen", [])
    if item_id not in seen:
        seen.append(item_id)
    return True


def mark_skill_maxed(data, item_id):
    if not isinstance(data, dict) or not isinstance(item_id, str):
        return False
    collection = data.setdefault("collection", {})
    maxed = collection.setdefault("skills_maxed", [])
    if item_id not in maxed:
        maxed.append(item_id)
    return True


def discover_super(data, item_id):
    if not isinstance(data, dict) or not isinstance(item_id, str):
        return False
    collection = data.setdefault("collection", {})
    discovered = collection.setdefault("supers_discovered", [])
    if item_id not in discovered:
        discovered.append(item_id)
    return True


def mark_enemy_seen(data, item_id):
    if not isinstance(data, dict) or not isinstance(item_id, str):
        return False
    collection = data.setdefault("collection", {})
    seen = collection.setdefault("enemies_seen", [])
    if item_id not in seen:
        seen.append(item_id)
    return True


def unlock(data, kind, item_id):
    if not isinstance(data, dict) or kind not in ("skills", "supers", "modes", "characters"):
        return False
    if not isinstance(item_id, str):
        return False
    unlocked = data.setdefault("unlocked", {})
    values = unlocked.setdefault(kind, [])
    if item_id not in values:
        values.append(item_id)
    return True


def is_unlocked(data, kind, item_id, unlock_rule=None):
    if not isinstance(data, dict) or not isinstance(item_id, str):
        return False
    if kind not in ("skills", "supers", "modes", "characters"):
        return False
    unlocked = data.get("unlocked", {})
    if isinstance(unlocked, dict) and item_id in unlocked.get(kind, []):
        return True

    rule = unlock_rule
    if rule is None:
        return False
    if rule == "default":
        return True
    if rule.startswith("wins:"):
        try:
            required = int(rule.split(":", 1)[1])
            wins = data.get("wins", 0)
            return isinstance(wins, int) and not isinstance(wins, bool) and wins >= required
        except (TypeError, ValueError):
            return False
    if rule.startswith("mode_win:"):
        mode = rule.split(":", 1)[1]
        records = data.get("records", {})
        if isinstance(records, dict):
            mode_record = records.get(mode, {})
            if isinstance(mode_record, dict):
                wins = mode_record.get("wins", 0)
                return isinstance(wins, int) and not isinstance(wins, bool) and wins >= 1
        return False
    if rule.startswith("kills:"):
        try:
            required = int(rule.split(":", 1)[1])
            standard = data.get("records", {}).get("standard", {})
            kills = standard.get("best_kills", 0) if isinstance(standard, dict) else 0
            return isinstance(kills, int) and not isinstance(kills, bool) and kills >= required
        except (TypeError, ValueError):
            return False
    if rule.startswith("boss:"):
        boss_id = rule.split(":", 1)[1]
        collection = data.get("collection", {})
        bosses = collection.get("bosses_defeated", []) if isinstance(collection, dict) else []
        return boss_id in bosses
    if rule.startswith("gold:"):
        return False
    if rule == "super_only":
        return False
    return False
