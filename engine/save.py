"""Versioned JSON saves with atomic writes (doc 8): write save.tmp.json then
os.replace to save.json. Migrations upgrade old schemas."""
import json, os

SCHEMA_VERSION = 4
SAVE_FILE = 'save.json'
AUTOSAVE_FILE = 'autosave.json'

def _migrate_3_to_4(data):
    st = data.get('state', {}) or {}
    st.setdefault('visited_centers', [])
    st.setdefault('play_time', 0.0)
    data['state'] = st
    data['schema'] = 4
    return data

def _migrate_2_to_3(data):
    st = data.get('state', {}) or {}
    st.setdefault('visited_centers', [])
    opts = st.get('options', {}) or {}
    opts.setdefault('flash', False)
    st['options'] = opts
    data['state'] = st
    data['schema'] = 3
    return data

def _migrate_1_to_2(data):
    st = data.get('state', {}) or {}
    opts = st.get('options', {}) or {}
    opts.setdefault('exp_all', False)
    opts.setdefault('reusable_tm', True)
    opts.setdefault('nostalgia', False)
    st['options'] = opts
    st.setdefault('repel_steps', 0)
    st.setdefault('rival_starter', None)
    st.setdefault('last_center', ['pallet_town', 4, 6])
    data['state'] = st
    data['schema'] = 2
    return data

MIGRATIONS = {
    1: _migrate_1_to_2,
    2: _migrate_2_to_3,
    3: _migrate_3_to_4,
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
    with open(path) as f:
        data = json.load(f)
    return migrate(data)

def state_to_json(game):
    return game.state.serialize()

def state_from_json(game, data):
    game.state.deserialize(data['state'])
