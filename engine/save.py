"""Versioned JSON saves with atomic writes (doc 8): write save.tmp.json then
os.replace to save.json. Migrations upgrade old schemas."""
import json, os

SCHEMA_VERSION = 1
SAVE_FILE = 'save.json'
AUTOSAVE_FILE = 'autosave.json'

MIGRATIONS = {
    # 0 -> 1: (none yet; schema born at 1)
}

def migrate(data):
    v = data.get('schema', 0)
    while v < SCHEMA_VERSION:
        if v not in MIGRATIONS:
            # no recorded migration path: schema predates versioning; adopt current
            data['schema'] = SCHEMA_VERSION
            break
        data = MIGRATIONS[v](data)
        v = data.get('schema', 0)
    return data

def save_game(path, state):
    data = {'schema': SCHEMA_VERSION, 'state': state}
    tmp = path + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(data, f)
    os.replace(tmp, path)

def load_game(path):
    if not os.path.exists(path):
        return None
    try:
        with open(path) as f:
            data = json.load(f)
        if not isinstance(data, dict) or 'state' not in data:
            return None   # valid JSON but not a save file
        return migrate(data)
    except (OSError, ValueError):
        # corrupt/truncated save (ValueError covers json.JSONDecodeError):
        # never crash the title screen on CONTINUE
        return None

def state_to_json(game):
    return game.state.serialize()

def state_from_json(game, data):
    game.state.deserialize(data['state'])
