import json
import math
import os
import tempfile
from SETTINGS import (
    BEST_MOVES_FILE,
    BEST_TIME_FILE,
    LEVEL_PROGRESS_FILE,
    STARS_FILE,
    LEVEL_CONFIGS,
)

def _is_valid_record(level, value, record_type):
    if not isinstance(level, str) or not (level.isdigit() or level.startswith("W")):
        return False

    if level.isdigit() and int(level) < 1:
        return False

    if isinstance(value, bool):
        return False

    if record_type == "moves":
        return isinstance(value, int) and value >= 0

    if record_type == "time":
        return (
            isinstance(value, (int, float))
            and math.isfinite(value)
            and value >= 0
        )
    return False

def _load_records(file_path, record_type):
    if not os.path.isfile(file_path):
        return {}

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            records = json.load(file)
    except json.JSONDecodeError as error:
        print(f"[RECORDS] Invalid JSON in {file_path}: {error}")
        return {}
    except OSError as error:
        print(f"[RECORDS] Could not read {file_path}: {error}")
        return {}

    if not isinstance(records, dict):
        print(f"[RECORDS] Expected a dictionary in {file_path}.")
        return {}

    valid_records = {}
    for level, value in records.items():
        if _is_valid_record(level, value, record_type):
            valid_records[level] = value
        else:
            print(f"[RECORDS] Ignoring invalid record for level {level!r} in {file_path}.")
    return valid_records

def _save_records(file_path, records, record_type):
    if not isinstance(records, dict):
        print("[RECORDS] Cannot save: records must be a dictionary.")
        return False

    for level, value in records.items():
        if not _is_valid_record(level, value, record_type):
            print(f"[RECORDS] Cannot save invalid record for level {level!r}.")
            return False

    directory = os.path.dirname(os.path.abspath(file_path))
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=directory,
            prefix=".records_",
            suffix=".tmp",
            delete=False,
        ) as file:
            temp_path = file.name
            json.dump(records, file, indent=4, allow_nan=False)
            file.write("\n")
            file.flush()
            os.fsync(file.fileno())

        os.replace(temp_path, file_path)
        return True
    except (OSError, TypeError, ValueError) as error:
        print(f"[RECORDS] Could not save {file_path}: {error}")
        return False
    finally:
        if temp_path is not None and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                print(f"[RECORDS] Could not remove temporary file {temp_path}.")

def load_records(file_path):
    if file_path == BEST_MOVES_FILE:
        return _load_records(file_path, "moves")
    if file_path == BEST_TIME_FILE:
        return _load_records(file_path, "time")
    raise ValueError(f"Unknown record file: {file_path!r}. Configure it in SETTINGS.py first.")

def save_records(file_path, records):
    if file_path == BEST_MOVES_FILE:
        return _save_records(file_path, records, "moves")
    if file_path == BEST_TIME_FILE:
        return _save_records(file_path, records, "time")
    raise ValueError(f"Unknown record file: {file_path!r}. Configure it in SETTINGS.py first.")

def load_completed_levels():
    if not os.path.isfile(LEVEL_PROGRESS_FILE):
        return []
    try:
        with open(LEVEL_PROGRESS_FILE, "r", encoding="utf-8") as file:
            completed = json.load(file)
    except (json.JSONDecodeError, OSError) as error:
        print(f"[RECORDS] Could not load level progress: {error}")
        return []
    if not isinstance(completed, list):
        return []
    valid_levels = []
    for level in completed:
        if isinstance(level, int) and not isinstance(level, bool) and 1 <= level <= 10 and level not in valid_levels:
            valid_levels.append(level)
    return sorted(valid_levels)

def save_completed_level(level):
    if not isinstance(level, int) or isinstance(level, bool) or not 1 <= level <= 10:
        return
    completed = load_completed_levels()
    if level in completed:
        return
    completed.append(level)
    completed.sort()
    try:
        with open(LEVEL_PROGRESS_FILE, "w", encoding="utf-8") as file:
            json.dump(completed, file, indent=4)
    except OSError as error:
        print(f"[RECORDS] Could not save level progress: {error}")

def load_level_records(level):
    level_key = str(level)
    return load_records(BEST_MOVES_FILE).get(level_key), load_records(BEST_TIME_FILE).get(level_key)

def _record_key(world, level):
    return str(level) if world == 1 else f"W{world}_{level}"

def load_world_records(world, level):
    key = _record_key(world, level)
    return load_records(BEST_MOVES_FILE).get(key), load_records(BEST_TIME_FILE).get(key)

def save_world_best_moves(world, level, moves):
    key = _record_key(world, level)
    records = load_records(BEST_MOVES_FILE)
    if key in records and moves >= records[key]:
        return records[key]
    updated = records.copy()
    updated[key] = moves
    return moves if _save_records(BEST_MOVES_FILE, updated, "moves") else records.get(key)

def save_world_best_time(world, level, elapsed_time):
    key = _record_key(world, level)
    records = load_records(BEST_TIME_FILE)
    rounded = round(elapsed_time, 2)
    if key in records and rounded >= records[key]:
        return records[key]
    updated = records.copy()
    updated[key] = rounded
    return rounded if _save_records(BEST_TIME_FILE, updated, "time") else records.get(key)

def load_world_completed(world):
    if world == 1:
        return load_completed_levels()
    path = f"WORLD_{world}_PROGRESS.json"
    if not os.path.isfile(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return sorted(set(x for x in data if isinstance(x, int) and 1 <= x <= 10))
    except (json.JSONDecodeError, OSError):
        return []

def save_world_completed(world, level):
    if world == 1:
        save_completed_level(level)
        return
    path = f"WORLD_{world}_PROGRESS.json"
    completed = load_world_completed(world)
    if level not in completed:
        completed.append(level)
        completed.sort()
        with open(path, "w", encoding="utf-8") as f:
            json.dump(completed, f, indent=4)

def calculate_stars(level, moves, elapsed_time):
    cfg = LEVEL_CONFIGS.get(level, LEVEL_CONFIGS[10])
    hit_moves = moves <= cfg["TARGET_MOVES"]
    hit_time = elapsed_time <= cfg["TARGET_TIME"]
    if hit_moves and hit_time:
        return 3
    elif hit_moves or hit_time:
        return 2
    return 1

def load_all_stars():
    data = {}
    if os.path.isfile(STARS_FILE):
        try:
            with open(STARS_FILE, "r", encoding="utf-8") as f:
                loaded = json.load(f)
                if isinstance(loaded, dict):
                    data = loaded
        except (json.JSONDecodeError, OSError):
            pass

    moves_rec = load_records(BEST_MOVES_FILE)
    time_rec = load_records(BEST_TIME_FILE)
    for lvl in range(1, 11):
        key = f"W1_{lvl}"
        if key not in data and str(lvl) in moves_rec and str(lvl) in time_rec:
            data[key] = calculate_stars(lvl, moves_rec[str(lvl)], time_rec[str(lvl)])
    return data

def save_level_stars(world, level, stars):
    data = load_all_stars()
    key = f"W{world}_{level}"
    best = max(data.get(key, 0), stars)
    data[key] = best
    with open(STARS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)
    return best
