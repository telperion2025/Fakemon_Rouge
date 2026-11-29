"""Data-driven content store (design doc pillar 4): every species, move, item,
map, trainer and string lives in data/*.json, not in code."""
import json, os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(ROOT), 'assets')

def _norm(name):
    return re.sub(r'[^a-z0-9]', '', name.lower())

class DataStore:
    def __init__(self, root=ROOT):
        self.root = root
        self.pokedex = json.load(open(os.path.join(root, 'pokedex.json')))
        self.moves = json.load(open(os.path.join(root, 'moves.json')))
        self._moves_norm = {_norm(k): k for k in self.moves}
        self.typechart = json.load(open(os.path.join(root, 'typechart.json')))
        self.items = json.load(open(os.path.join(root, 'items.json')))
        self.badges = json.load(open(os.path.join(root, 'badges.json')))
        self.trainers = json.load(open(os.path.join(root, 'trainers.json')))
        self.text = json.load(open(os.path.join(root, 'text', 'en.json')))
        self.tilesets = {}
        tdir = os.path.join(root, 'tilesets')
        for f in os.listdir(tdir):
            if f.endswith('.json'):
                self.tilesets[f[:-5]] = json.load(open(os.path.join(tdir, f)))
        self.maps = {}
        mdir = os.path.join(root, 'maps')
        for f in os.listdir(mdir):
            if f.endswith('.json'):
                m = json.load(open(os.path.join(mdir, f)))
                self.maps[m['id']] = m
        self.connections = json.load(open(os.path.join(root, 'map_connections.json')))
        self.species_spec = {}
        p = os.path.join(root, 'species_spec.json')
        if os.path.exists(p):
            self.species_spec = json.load(open(p))

    def move(self, name):
        return self.moves[self._moves_norm[_norm(name)]]

    def move_name(self, name):
        return self._moves_norm[_norm(name)]

    def species(self, dex):
        return self.pokedex[str(dex)]

    def item(self, item_id):
        return self.items[item_id]

    def trainer(self, tid):
        return self.trainers[tid]

    def gfx(self, *parts):
        return os.path.join(ASSETS, 'gfx', *parts)

DATA = None

def get_data():
    global DATA
    if DATA is None:
        DATA = DataStore()
    return DATA

def reset_data():
    """Drop the cached DataStore (mainly for tests / reload)."""
    global DATA
    DATA = None

def set_data(store):
    """Inject a DataStore (mainly for tests / DI)."""
    global DATA
    DATA = store
