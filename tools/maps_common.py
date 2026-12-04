"""Shared helpers for authoring data/maps/*.json (design doc 4.2).

Map JSON schema:
{
  "id", "name", "tileset" (default tileset for legend entries without prefix),
  "width", "height",
  "legend": {char: "tile" | "tileset:tile"},
  "layers": {"ground": [rows...], "objects": [rows...], "overlay": [rows...]},
  "warps": [{"x","y","to","x2","y2","dir"}],
  "npcs": [{"id","sprite","x","y","dir","type","sight","battle","flag","script","dialog"}],
  "encounters": {"grass": {"rate": n, "slots": [{"species","level","weight"}]}, "cave": {...}, "water": {...}},
  "items": [{"x","y","item","count","flag"}],
  "hidden": [{"x","y","item","count","flag"}],
  "events": [{"id","x","y","trigger","flag","once","script"}],
  "scripts": {"name": [[op, ...], ...]}
}
Script ops are lists: ["text","..."], ["menu",["A","B"],"var"], ["give_item","potion",1],
["give_mon",1,5], ["set_flag","x"], ["if_flag","x",[[...then...]],[[...else...]]],
["warp","map",x,y,"S"], ["battle","trainer_id","win_flag"], ["move_npc","id",x,y,"S"],
["heal"], ["sound","sfx"], ["music","track"], ["give_badge","boulder"], ["mart",["potion"]],
["pc"], ["choice_starter"], ["set_name"], ["end"].
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'maps')

def M(mid, name, tileset, legend, ground, objects=None, overlay=None, **kw):
    h = len(ground)
    w = len(ground[0])
    for r in ground:
        assert len(r) == w, (mid, 'ground row width', len(r), w)
    # item balls ('k' -> pokeball) belong to the objects layer so the ground
    # tile underneath still renders once the ball has been picked up
    from collections import Counter
    fill = Counter(ch for r in ground for ch in r).most_common(1)[0][0]
    obj = [list(r) for r in objects] if objects else [['.'] * w for _ in range(h)]
    g2 = [list(r) for r in ground]
    for y in range(h):
        for x in range(w):
            v = legend.get(g2[y][x])
            if v and v.split(':')[-1] == 'pokeball':
                obj[y][x] = g2[y][x]
                g2[y][x] = fill
    ground = [''.join(r) for r in g2]
    objects = [''.join(r) for r in obj]
    def norm(layer):
        if layer is None:
            return ['.' * w for _ in range(h)]
        assert len(layer) == h, (mid, 'layer height')
        out = []
        for r in layer:
            assert len(r) == w, (mid, 'layer row width', len(r), w, r)
            out.append(r)
        return out
    m = {'id': mid, 'name': name, 'tileset': tileset, 'width': w, 'height': h,
         'legend': legend, 'layers': {'ground': ground, 'objects': norm(objects), 'overlay': norm(overlay)}}
    m.update(kw)
    return m

def write(m):
    os.makedirs(OUT, exist_ok=True)
    json.dump(m, open(os.path.join(OUT, m['id'] + '.json'), 'w'), indent=1)
    return m['id']

def write_connections(conns):
    p = os.path.join(ROOT, 'data', 'map_connections.json')
    json.dump(conns, open(p, 'w'), indent=1)
    print('map_connections.json ->', p)

# shared legends
OW = {
 '.': 'grass', 'g': 'grass2', 'G': 'tallgrass', 'F': 'tallgrass2', 'f': 'flowers', 'p': 'path', 'P': 'path2',
 'w': 'water1', 's': 'sand', 'l': 'ledge_face', 't': 'tree', 'T': 'forest', 'b': 'boulder',
 'r': 'rock_wall', 'c': 'cave_hole', 'n': 'sign', 'X': 'fence', 'k': 'pokeball',
}
TOWN = {k: 'town:' + v for k, v in {
 'W': 'wall', 'H': 'house_wall', 'R': 'roof', 'D': 'roof_ridge', 'O': 'window', 'd': 'door',
 'M': 'mart_sign', 'C': 'center_sign', 'Y': 'gym_sign'}.items()}
INT = {k: 'interior:' + v for k, v in {
 '.': 'wood_floor', ',': 'tile_floor', 'c': 'carpet', 'm': 'door_mat', 'W': 'wall', 'B': 'bookshelf',
 'T': 'table', 'P': 'pc', 'V': 'tv', 'E': 'bed', 'L': 'plant', 'K': 'counter', 'S': 'mart_shelf',
 'U': 'stairs', 'x': 'mansion_floor'}.items()}
CAVE = {k: 'cave:' + v for k, v in {'.': 'floor', '#': 'wall', 'o': 'rubble', '~': 'water1', 'l': 'ledge_face'}.items()}

def legend(*dicts):
    out = {}
    for d in dicts:
        out.update(d)
    return out
