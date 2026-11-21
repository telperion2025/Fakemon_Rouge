"""Tileset generator: hand-authored pixel tiles, 16x16, GB 4-shade palette.
Palette indices used by all generators: 0=white/lightest,1=light,2=dark,3=darkest (per-palette)."""
import os, json, random
from gfxlib import Canvas, save_png_indexed

GB = [(0xf8,0xf8,0xd8,255), (0xa8,0xb8,0x20,255), (0x50,0x68,0x20,255), (0x10,0x20,0x10,255)]
L, LG, DG, DK = 0, 1, 2, 3

W = H = 16
def blank(bg=LG):
    c = Canvas(W, H, GB, fill=bg)
    return c

def speckle(c, n=6, color=DG, seed=1, region=None):
    r = random.Random(seed)
    for _ in range(n):
        x = r.randint(0, 15); y = r.randint(0, 15)
        if region and not (region[0] <= x <= region[2] and region[1] <= y <= region[3]): continue
        c.px(x, y, color)

# ---------- natural ground ----------
def grass(seed=1):
    c = blank(LG); speckle(c, 5, DG, seed); speckle(c, 3, L, seed + 50)
    return c
def tall_grass(seed=1):
    c = grass(seed)
    r = random.Random(seed)
    for x in range(0, 16, 2):
        hgt = r.choice((3, 4, 5))
        for y in range(hgt):
            c.px(x, 15 - y, DG if y % 2 == 0 else DK)
    return c
def flowers(seed=1):
    c = grass(seed)
    for (x, y) in ((3,4),(10,3),(6,11),(12,12)):
        for dx, dy in ((0,0),(1,0),(0,1),(1,1)):
            c.px(x+dx, y+dy, DK if (dx+dy)%2 else L)
        c.px(x-1, y+1, DG); c.px(x+2, y+2, DG)
    return c
def path(seed=1):
    c = blank(L); speckle(c, 7, LG, seed); speckle(c, 4, DG, seed + 7)
    return c
def path_edge(sides, seed=1):
    """Path tile with grass edging: sides like 'NE', 'NESW'."""
    c = path(seed)
    if 'N' in sides: c.rect(0, 0, 16, 1, DG)
    if 'S' in sides: c.rect(0, 15, 16, 1, DG)
    if 'W' in sides: c.rect(0, 0, 1, 16, DG)
    if 'E' in sides: c.rect(15, 0, 1, 16, DG)
    if 'N' in sides and 'W' in sides: c.px(0, 0, DK)
    if 'N' in sides and 'E' in sides: c.px(15, 0, DK)
    if 'S' in sides and 'W' in sides: c.px(0, 15, DK)
    if 'S' in sides and 'E' in sides: c.px(15, 15, DK)
    return c
def water(frame=0):
    c = blank(LG)
    c.rect(0,0,16,16,LG)
    for y in (2, 7, 12):
        for x in range(16):
            c.px(x, y, L if (x//2 + y + frame*2) % 4 else DG)
    for y in (4, 9, 14):
        for x in range(1, 15, 2):
            if (x + y + frame) % 3 == 0: c.px(x, y, L)
    return c
def sand(seed=1):
    c = blank(L); speckle(c, 10, DG, seed, region=(0,0,15,15)); speckle(c, 6, LG, seed+3)
    return c
def ledge_face():
    c = blank(LG)
    c.rect(0, 0, 16, 6, L)
    c.rect(0, 6, 16, 1, DK)
    c.rect(0, 7, 16, 4, DG)
    for x in (2, 7, 12): c.rect(x, 7, 2, 4, LG)
    c.rect(0, 11, 16, 1, DK)
    c.rect(0, 12, 16, 4, DG)
    speckle(c, 4, DK, 9, region=(0,12,15,15))
    return c

# ---------- trees / forest ----------
def tree():
    base = blank()
    # canopy circle blocks
    for j, row in enumerate([
        "................",
        ".....777777.....",
        "...7777777777...",
        "..777777777777..",
        "..777737377777+.",
        ".777777777777777",
        ".773777777377777",
        ".777777777777777",
        ".77377773777777.",
        "..7777777777777.",
        "..7777777777777.",
        "...77777777777..",
        ".....777777.....",
        "........77......",
        "........77......",
        ".......7777.....",
    ]):
        for i, ch in enumerate(row):
            if ch == '7': base.px(i, j, DG)
            elif ch == '3': base.px(i, j, DK)
            elif ch == '+': base.px(i, j, LG)
            elif ch != '.': base.px(i, j, LG)
    return base
def forest(seed=1):
    c = grass(seed)
    for x in range(0, 16, 4):
        c.rect(x, 2, 3, 12, DG)
        for y in range(3, 13, 3): c.px(x + 1, y, DK)
    c.rect(0, 0, 16, 1, DG); c.rect(0, 13, 16, 1, LG)
    return c
def cut_tree_stump():
    c = blank(L)
    c.rect(3, 6, 10, 6, DG); c.rect(4, 5, 8, 1, DG)
    c.rect(4, 7, 8, 4, LG)
    c.px(6, 8, DK); c.px(9, 9, DK)
    return c

# ---------- walls / buildings ----------
def brick_wall():
    c = blank(L)
    for y in range(0, 16, 2):
        off = 2 if (y // 2) % 2 else 6
        c.rect(0, y, 16, 1, DG)
        for x in range(off % 4, 16, 4):
            c.px(x, y + 1, DG)
    return c
def house_wall(border=True):
    c = blank(L)
    speckle(c, 6, LG, 4)
    if border:
        c.rect(0, 0, 1, 16, DG); c.rect(15, 0, 1, 16, DG); c.rect(0, 0, 16, 1, DG); c.rect(0, 15, 16, 1, DG)
    return c
def roof(grad=True):
    c = blank(DG)
    c.rect(0,0,16,16, DG)
    for y in range(0, 16, 2): c.rect(0, y, 16, 1, LG)
    c.rect(0, 0, 16, 1, DK); c.rect(0, 15, 16, 1, DK)
    c.px(3, 3, DK); c.px(11, 7, DK); c.px(6, 12, DK)
    return c
def roof_ridge(h_step=1):
    c = blank(DK)
    for y in range(16):
        for x in range(16):
            c.px(x, y, DK if (x + y//4) % 8 < 2 else DG)
    c.rect(0, 0, 16, 2, DK)
    return c
def window():
    c = house_wall()
    c.rect(3, 4, 10, 8, DK)
    c.rect(4, 5, 8, 6, DG if False else L)
    c.px(5, 6, LG); c.px(6, 6, LG); c.px(9, 9, L)
    c.rect(4, 7, 8, 3, LG)
    c.px(7, 5, DK); c.px(7, 8, DK); c.px(4, 8, DK)
    return c
def door():
    c = house_wall()
    c.rect(3, 2, 10, 14, DK)
    c.rect(4, 3, 8, 13, DG)
    c.rect(6, 3, 4, 1, L)
    c.px(11, 9, L)
    return c
def sign(kind='wood'):
    c = blank()
    c.rect(2, 3, 12, 8, DK); c.rect(3, 2, 10, 8, DG)
    c.rect(3, 10, 10, 1, DK)
    c.rect(7, 11, 2, 4, DK)
    c.rect(4, 4, 8, 1, L); c.rect(4, 6, 6, 1, L)
    return c
def mart_sign():
    c = blank(L)
    c.rect(0, 0, 16, 16, L)
    c.rect(1, 2, 14, 12, DK)
    c.rect(2, 3, 12, 10, DG)
    # big M shape
    pts = [(3,4),(4,4),(6,5),(8,5),(10,4),(11,4),(11,10),(10,10),(10,6),(9,7),(7,7),(6,6),(4,6),(4,10),(3,10)]
    for x, y in pts: c.px(x, y, L)
    c.rect(6, 8, 4, 2, L)
    return c
def center_sign():
    c = blank(L)
    c.rect(1, 1, 14, 14, DK); c.rect(2, 2, 12, 12, L)
    for x, y in ((7,3),(8,3),(7,4),(8,4),(6,5),(9,5),(5,6),(10,6),(5,7),(10,7),(5,8),(6,9),(5,9),(10,8),(6,9)): c.px(x, y, DK)
    c.px(7,5,DK); c.px(8,5,DK)
    c.rect(6, 10, 4, 1, DK)
    c.px(5,10,DK); c.px(10,10,DK)
    return c
def pokeball_icon():
    c = blank()
    r = 5; cx, cy = 7, 7
    for y in range(-r, r+1):
        for x in range(-r, r+1):
            if x*x + y*y <= r*r:
                c.px(cx+x, cy+y, DG if True else 0)
    c.rect(2, 7, 12, 2, DK)
    c.rect(6, 6, 4, 4, L); c.px(7,7,DG); c.px(8,8,L)
    c.px(6,3,L); c.px(8,10,DG)
    return c
def gym_sign():
    c = blank(L)
    c.rect(1, 2, 14, 12, DK); c.rect(2, 3, 12, 10, LG)
    c.rect(4, 5, 8, 2, DK); c.rect(5, 8, 6, 1, DK); c.rect(5, 10, 4, 1, DK)
    return c
def fence():
    c = blank()
    c.rect(0, 6, 16, 2, DG); c.rect(0, 11, 16, 2, DG)
    c.rect(0, 4, 16, 1, DK); c.rect(0, 13, 16, 1, DK)
    c.rect(2, 4, 1, 10, DK); c.rect(13, 4, 1, 10, DK)
    return c
def rock_wall():
    c = blank(DG)
    c.rect(0,0,16,16,DG)
    c.rect(0, 0, 16, 2, DK)
    c.rect(0, 7, 16, 1, DK); c.rect(5, 7, 6, 1, DK)
    c.rect(2, 3, 5, 3, LG); c.rect(9, 3, 5, 3, L); c.rect(3, 9, 4, 3, LG); c.rect(9, 9, 5, 4, L)
    c.px(4, 4, DK); c.px(11, 5, DG); c.px(10, 11, DG)
    c.rect(0, 14, 16, 2, DK)
    return c
def boulder():
    c = grass()
    for j, row in enumerate([
        "................",
        "......7777......",
        "....77777777....",
        "...77777777777..",
        "...777777777777.",
        "..77777777777777",
        "..77777777777777",
        "..77777777777777",
        "...777777777777.",
        "...777777777777.",
        "....7777777777..",
        "......777777....",
        "................",
        "................",
        "................",
        "................",
    ]):
        for i, ch in enumerate(row):
            if ch == '7': c.px(i, j, DG)
    for x, y in ((4,3),(6,3),(10,4),(12,6)): c.px(x, y, L)
    for x, y in ((4,10),(11,11),(8,11)): c.px(x, y, DK)
    return c
def cave_hole():
    c = blank(DK)
    c.rect(1, 1, 14, 14, DK)
    c.rect(3, 3, 10, 10, L if False else DK)
    c.rect(3, 3, 10, 10, 0)
    c.rect(3, 3, 10, 10, 0)
    # rim
    for x in range(2, 14):
        c.px(x, 2, L); c.px(x, 13, DG)
    for y in range(2, 14):
        c.px(2, y, L); c.px(13, y, DG)
    return c

# ---------- interiors ----------
def wood_floor(seed=1):
    c = blank(L)
    c.rect(0, 0, 16, 7, L); c.rect(0, 7, 16, 1, DG); c.rect(0, 7, 16, 8, L)
    c.rect(0, 15, 16, 1, DG)
    c.px(3, 7, L); c.px(11, 15, L)
    c.rect(7, 0, 1, 16, L)
    c.rect(7, 8, 1, 7, DG); c.rect(7, 0, 1, 7, DG)
    return c
def tile_floor():
    c = blank(L)
    for y in (0, 8): c.rect(0, y, 16, 1, DG)
    for x in (0, 8): c.rect(x, 0, 1, 16, DG)
    c.rect(1, 1, 6, 6, L); c.rect(9, 1, 6, 6, LG); c.rect(1, 9, 6, 6, LG); c.rect(9, 9, 6, 6, L)
    return c
def carpet():
    c = blank(LG)
    c.rect(0,0,16,16,LG)
    c.rect(0,0,16,1,DG);c.rect(0,15,16,1,DG);c.rect(0,0,1,16,DG);c.rect(15,0,1,16,DG)
    c.rect(2,2,12,12,DG)
    c.rect(3,3,10,10,LG)
    c.rect(6,6,4,4,DG); c.rect(7,7,2,2,L)
    return c
def inner_wall(color=DG):
    c = blank(DG)
    c.rect(0,0,16,16,DG)
    c.rect(0,0,16,3,DK)
    c.rect(0,13,16,3,LG)
    c.rect(0,13,16,1,DG)
    for x in range(0,16,4): c.px(x,5,LG)
    return c
def bookshelf():
    c = blank(DK)
    c.rect(0,0,16,16,DK)
    c.rect(1,1,14,14,DG)
    for row_y in (2, 6, 10):
        c.rect(1, row_y, 14, 1, DK)
        for i, x in enumerate((2, 5, 8, 11)):
            c.rect(x, row_y - 3 if row_y else 0, 2, 3, (L if (i + row_y) % 2 else LG))
        c.rect(1, row_y + 3, 14, 1, DK)
    c.rect(1, 14, 14, 1, DK)
    return c
def table():
    c = blank()
    c.rect(1, 3, 14, 10, LG)
    c.rect(1, 3, 14, 1, DK); c.rect(1, 12, 14, 1, DK); c.rect(1, 3, 1, 10, DK); c.rect(14, 3, 1, 10, DK)
    c.rect(2, 4, 12, 8, L)
    c.rect(7, 4, 2, 8, L)
    return c
def pc_set():
    c = blank()
    c.rect(2, 5, 12, 10, LG)
    c.rect(2, 5, 12, 1, DK); c.rect(2, 15, 12, 1, DK); c.rect(2, 5, 1, 10, DK); c.rect(13, 5, 1, 10, DK)
    c.rect(4, 7, 8, 5, DK)
    c.rect(5, 8, 6, 3, L)
    c.px(6, 9, DG); c.px(9, 9, DG)
    c.rect(4, 13, 2, 1, DG); c.px(10, 13, LG)
    return c
def tv():
    c = blank()
    c.rect(2, 4, 12, 9, DG); c.rect(3, 5, 10, 7, DK)
    c.rect(4, 6, 8, 5, L)
    c.rect(4, 6, 4, 2, LG); c.px(6, 8, L)
    c.rect(4, 13, 8, 2, DG); c.rect(5, 13, 2, 1, DK)
    return c
def bed():
    c = blank()
    c.rect(2, 1, 12, 14, LG)
    c.rect(2, 1, 12, 1, DK); c.rect(2, 1, 1, 14, DK); c.rect(13, 1, 1, 14, DK)
    c.rect(3, 2, 10, 4, L)   # pillow
    c.rect(3, 7, 10, 7, DG)  # blanket
    c.rect(3, 7, 10, 1, DK)
    c.rect(3, 12, 10, 1, DK)
    return c
def plant():
    c = wood_floor()
    # pot
    c.rect(5, 10, 6, 4, DG); c.rect(6, 9, 4, 1, DG)
    # leaves
    for x, y in ((7,3),(6,4),(8,4),(5,5),(7,5),(9,5),(4,6),(6,6),(8,6),(10,6),(5,7),(9,7)): c.px(x, y, DK)
    c.rect(6, 7, 4, 3, DG)
    c.px(7, 5, LG)
    return c
def counter():
    c = blank(L)
    c.rect(0, 3, 16, 3, DG); c.rect(0, 3, 16, 1, DK)
    c.rect(0, 6, 16, 1, L); c.rect(0, 6, 16, 9, DG)
    c.rect(0, 6, 16, 1, LG)
    c.rect(0, 14, 16, 2, DK)
    return c
def mart_shelf():
    c = blank(DK)
    c.rect(0,0,16,16,DG)
    for row_y in (3, 8, 13):
        c.rect(0, row_y, 16, 1, DK)
        for i, x in enumerate((1, 4, 7, 10, 13)):
            c.rect(x, row_y - 3, 2, 3, (L if (i + row_y) % 2 else LG))
            c.px(x, row_y - 3, L if i % 3 else DG)
    return c
def stairs(direction='up'):
    c = blank(L)
    if direction == 'up':
        for i, y in enumerate((2, 5, 8, 11, 14)):
            c.rect(0, y, 16, 3, LG if i % 2 else L)
            c.rect(0, y + 2, 16, 1, DK)
        c.rect(0, 0, 16, 2, DG)
    return c
def mat(mat_col=DG):
    c = wood_floor()
    c.rect(4, 6, 8, 5, DK)
    c.rect(5, 7, 6, 3, DG)
    c.rect(7, 7, 2, 1, DK)
    return c

# ---------- cave ----------
def cave_floor(seed=1):
    c = blank(LG)
    speckle(c, 8, DG, seed); speckle(c, 4, L, seed + 11)
    c.px(3, 3, DK); c.px(12, 9, DK)
    return c
def cave_wall():
    c = blank(DK)
    c.rect(0, 0, 16, 16, DK)
    c.rect(1, 1, 14, 14, DG)
    for x, y in ((3,3),(9,4),(5,8),(12,10),(7,12)): c.px(x, y, DK)
    for x, y in ((13,2),(2,12)): c.px(x, y, LG)
    c.rect(0, 0, 16, 1, DK); c.rect(0, 15, 16, 1, DK)
    return c
def rubble(seed=2):
    c = cave_floor(seed)
    for x, y in ((3,4),(4,4),(3,5),(10,10),(11,9),(11,10),(6,12)): c.px(x, y, DK)
    c.rect(9, 3, 2, 2, DG)
    return c

# Tile behaviour properties, keyed by tileset then tile name. Consumed by the
# engine (overworld/map.py) via data/tilesets/{name}.json.
PROPS = {
    'overworld': {
        'grass': {}, 'grass2': {}, 'grass3': {}, 'flowers': {}, 'flowers2': {},
        'path': {}, 'path2': {}, 'sand': {},
        'path_edge_N': {}, 'path_edge_S': {}, 'path_edge_W': {}, 'path_edge_E': {},
        'path_edge_NE': {}, 'path_edge_NW': {}, 'path_edge_SE': {}, 'path_edge_SW': {},
        'path_edge_NS': {}, 'path_edge_WE': {},
        'tallgrass': {'encounter': 'grass'}, 'tallgrass2': {'encounter': 'grass'},
        'water1': {'water': True}, 'water2': {'water': True},
        'ledge_face': {'ledge': 'S'},
        'tree': {'solid': True}, 'forest': {'solid': True, 'encounter': 'forest'},
        'stump': {}, 'boulder': {'solid': True}, 'rock_wall': {'solid': True},
        'cave_hole': {'solid': True, 'warp_hole': True},
        'sign': {'solid': True, 'sign': True}, 'fence': {'solid': True},
        'pokeball': {'solid': True, 'sign': True},
    },
    'town': {
        'wall': {'solid': True}, 'house_wall': {'solid': True}, 'roof': {'solid': True},
        'roof_ridge': {'solid': True}, 'window': {'solid': True}, 'door': {'door': True},
        'mart_sign': {'solid': True}, 'center_sign': {'solid': True}, 'gym_sign': {'solid': True},
    },
    'interior': {
        'wood_floor': {}, 'tile_floor': {}, 'carpet': {}, 'door_mat': {},
        'wall': {'solid': True}, 'bookshelf': {'solid': True, 'sign': True},
        'table': {'solid': True}, 'pc': {'solid': True, 'pc': True}, 'tv': {'solid': True, 'sign': True},
        'bed': {'solid': True}, 'plant': {'solid': True}, 'counter': {'solid': True, 'counter': True},
        'mart_shelf': {'solid': True}, 'stairs': {'stairs': True},
    },
    'cave': {
        'floor': {'encounter': 'cave'}, 'floor2': {'encounter': 'cave'},
        'wall': {'solid': True}, 'rubble': {'solid': True},
        'water1': {'water': True}, 'ledge_face': {'ledge': 'S'},
    },
}

def build(outroot):
    sets = {
        'overworld': {
            'grass': grass(1), 'grass2': grass(2), 'grass3': grass(3),
            'tallgrass': tall_grass(1), 'tallgrass2': tall_grass(4),
            'flowers': flowers(1), 'flowers2': flowers(6),
            'path': path(1), 'path2': path(2),
            'path_edge_N': path_edge('N'), 'path_edge_S': path_edge('S'),
            'path_edge_W': path_edge('W'), 'path_edge_E': path_edge('E'),
            'path_edge_NE': path_edge('NE'), 'path_edge_NW': path_edge('NW'),
            'path_edge_SE': path_edge('SE'), 'path_edge_SW': path_edge('SW'),
            'path_edge_NS': path_edge('NS'), 'path_edge_WE': path_edge('WE'),
            'water1': water(0), 'water2': water(1),
            'sand': sand(1), 'ledge_face': ledge_face(),
            'tree': tree(), 'forest': forest(1), 'stump': cut_tree_stump(),
            'boulder': boulder(), 'rock_wall': rock_wall(), 'cave_hole': cave_hole(),
            'sign': sign(), 'fence': fence(), 'pokeball': pokeball_icon(),
        },
        'town': {
            'wall': brick_wall(), 'house_wall': house_wall(), 'roof': roof(),
            'roof_ridge': roof_ridge(), 'window': window(), 'door': door(),
            'mart_sign': mart_sign(), 'center_sign': center_sign(), 'gym_sign': gym_sign(),
        },
        'interior': {
            'wood_floor': wood_floor(), 'tile_floor': tile_floor(), 'carpet': carpet(),
            'wall': inner_wall(), 'bookshelf': bookshelf(), 'table': table(),
            'pc': pc_set(), 'tv': tv(), 'bed': bed(), 'plant': plant(),
            'counter': counter(), 'mart_shelf': mart_shelf(), 'stairs': stairs(),
            'door_mat': mat(),
        },
        'cave': {
            'floor': cave_floor(1), 'floor2': cave_floor(5), 'wall': cave_wall(),
            'rubble': rubble(), 'water1': water(0), 'ledge_face': ledge_face(),
        },
    }
    os.makedirs(os.path.join(outroot, 'assets', 'gfx', 'tilesets'), exist_ok=True)
    os.makedirs(os.path.join(outroot, 'data', 'tilesets'), exist_ok=True)
    for name, tiles in sets.items():
        # tileset strip
        keys = sorted(tiles.keys())
        tw = W * len(keys)
        strip = Canvas(tw, H, GB, fill=-1)
        mapping = {}
        for i, k in enumerate(keys):
            t = tiles[k]
            for j in range(H):
                for i2 in range(W):
                    v = t.g[j][i2]
                    strip.g[j][i * W + i2] = v
            mapping[k] = i
        strip.save(os.path.join(outroot, 'assets', 'gfx', 'tilesets', name + '.png'))
        json.dump({'tile_size': 16, 'tiles': mapping, 'props': PROPS.get(name, {})},
                  open(os.path.join(outroot, 'data', 'tilesets', name + '.json'), 'w'), indent=1)
        print(name, len(keys), 'tiles')

if __name__ == '__main__':
    import sys
    build(sys.argv[1] if len(sys.argv) > 1 else '.')
