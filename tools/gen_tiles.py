"""Tileset generator: hand-authored pixel tiles, 16x16, Amiga-1200-grade 16-color
palettes. Indices 0..3 stay the classic GB shades (L,LG,DG,DK) so engine code and
legacy painters keep working; slots 4..15 are per-tileset material colors
(grass ramp, wood, water ramp, earth, accents). Each tileset PNG carries its own
16-color palette; the renderer has no runtime palette limit (RGBA surfaces)."""
import os, json, random
from gfxlib import Canvas, save_png_indexed

GB = [(0xf8,0xf8,0xd8,255), (0xa8,0xb8,0x20,255), (0x50,0x68,0x20,255), (0x10,0x20,0x10,255)]
L, LG, DG, DK = 0, 1, 2, 3

# extended semantic slots 4..15 (filled per tileset by PALETTES below)
HI, BASE, DARK = 4, 5, 6        # generic light / mid / dark
WOOD_D, WOOD = 7, 8             # dark wood / wood
WAT_HI, WAT, WAT_D = 9, 10, 11  # water ramp (also window glass)
EARTH, EARTH_D = 12, 13         # sand / rock light + dark
RED, YEL = 14, 15               # accents (pokeball, flowers, roof, signs)

def _p(hexs):
    return tuple(int(hexs[i:i+2], 16) for i in (0, 2, 4)) + (255,)

PALETTES = {
    'overworld': GB + [_p('b8e878'), _p('58b838'), _p('2f7028'), _p('6a4018'), _p('a86838'),
                       _p('88e0f8'), _p('3888e0'), _p('1848a8'), _p('e0d8a8'), _p('a89868'),
                       _p('e84830'), _p('f8d038')],
    'town':      GB + [_p('f8f8f8'), _p('d8ccb0'), _p('a89878'), _p('6a3a1a'), _p('b87838'),
                       _p('a8d8f8'), _p('5898d8'), _p('2048a0'), _p('f88858'), _p('e84838'),
                       _p('b82818'), _p('f8e038')],
    'interior':  GB + [_p('f8f8f8'), _p('d8d0c0'), _p('a89888'), _p('6a4a26'), _p('b8894a'),
                       _p('b8ecf8'), _p('4898d8'), _p('1c4c98'), _p('58b838'), _p('2f7028'),
                       _p('e84838'), _p('f8d038')],
    'cave':      GB + [_p('d8cfe8'), _p('8878a8'), _p('584868'), _p('3a2f48'), _p('a898c8'),
                       _p('5878c8'), _p('3050a0'), _p('182858'), _p('9888b8'), _p('685878'),
                       _p('705898'), _p('c8b8e8')],
}

CUR = PALETTES['overworld']  # active palette while painters run (set by build())

W = H = 16
def blank(bg=BASE):
    return Canvas(W, H, CUR, fill=bg)

def speckle(c, n=6, color=DARK, seed=1, region=None):
    r = random.Random(seed)
    for _ in range(n):
        x = r.randint(0, 15); y = r.randint(0, 15)
        if region and not (region[0] <= x <= region[2] and region[1] <= y <= region[3]): continue
        c.px(x, y, color)

# ---------- natural ground ----------
def grass(seed=1):
    c = blank(BASE); speckle(c, 5, DARK, seed); speckle(c, 3, HI, seed + 50)
    return c
def tall_grass(seed=1):
    c = grass(seed)
    r = random.Random(seed)
    for x in range(0, 16, 2):
        hgt = r.choice((3, 4, 5))
        for y in range(hgt):
            c.px(x, 15 - y, DARK if y % 2 == 0 else DK)
        c.px(x, 15 - hgt, HI)
    return c
def flowers(seed=1):
    c = grass(seed)
    for i, (x, y) in enumerate(((3,4),(10,3),(6,11),(12,12))):
        petal, center = (RED, YEL) if i % 2 == 0 else (YEL, RED)
        for dx, dy in ((0,0),(1,0),(0,1),(1,1)):
            c.px(x+dx, y+dy, petal)
        c.px(x, y, center)
        c.px(x-1, y+1, DARK); c.px(x+2, y+2, DARK)
    return c
def path(seed=1):
    c = blank(EARTH); speckle(c, 7, EARTH_D, seed); speckle(c, 4, L, seed + 7)
    return c
def path_edge(sides, seed=1):
    """Path tile with grass edging: sides like 'NE', 'NESW'."""
    c = path(seed)
    if 'N' in sides: c.rect(0, 0, 16, 1, DARK)
    if 'S' in sides: c.rect(0, 15, 16, 1, DARK)
    if 'W' in sides: c.rect(0, 0, 1, 16, DARK)
    if 'E' in sides: c.rect(15, 0, 1, 16, DARK)
    if 'N' in sides and 'W' in sides: c.px(0, 0, DK)
    if 'N' in sides and 'E' in sides: c.px(15, 0, DK)
    if 'S' in sides and 'W' in sides: c.px(0, 15, DK)
    if 'S' in sides and 'E' in sides: c.px(15, 15, DK)
    return c
def water(frame=0):
    c = blank(WAT)
    for y in (2, 7, 12):
        for x in range(16):
            c.px(x, y, WAT_HI if (x//2 + y + frame*2) % 4 else WAT_D)
    for y in (4, 9, 14):
        for x in range(1, 15, 2):
            if (x + y + frame) % 3 == 0: c.px(x, y, WAT_HI)
    for x in (3, 11):
        c.px(x, (2 + frame) % 15, L)   # foam glint
    return c
def sand(seed=1):
    c = blank(EARTH); speckle(c, 10, EARTH_D, seed, region=(0,0,15,15)); speckle(c, 6, L, seed+3)
    return c
def ledge_face():
    c = blank(EARTH_D)
    c.rect(0, 0, 16, 6, EARTH)
    c.rect(0, 0, 16, 2, HI)
    c.rect(0, 6, 16, 1, DK)
    c.rect(0, 7, 16, 4, EARTH_D)
    for x in (2, 7, 12): c.rect(x, 7, 2, 4, EARTH)
    c.rect(0, 11, 16, 1, DK)
    c.rect(0, 12, 16, 4, EARTH_D)
    speckle(c, 4, DK, 9, region=(0,12,15,15))
    return c

# ---------- trees / forest ----------
def tree():
    base = blank()
    # canopy: 5=mid leaves, 3=outline/shadow, 4=sunlit highlight, 7/8=trunk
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
        "........88......",
        "........88......",
        ".......8888.....",
    ]):
        for i, ch in enumerate(row):
            if ch == '7': base.px(i, j, BASE)
            elif ch == '3': base.px(i, j, DK)
            elif ch == '+': base.px(i, j, HI)
            elif ch == '8': base.px(i, j, WOOD if j < 15 else WOOD_D)
    # canopy rim shadow + highlights
    base.outline(DK)
    for x, y in ((5,2),(9,1),(3,5),(12,4),(6,9)): base.px(x, y, HI)
    for x, y in ((4,8),(11,9),(7,11)): base.px(x, y, DARK)
    base.px(8, 13, WOOD); base.px(9, 14, WOOD_D)
    return base
def forest(seed=1):
    c = grass(seed)
    for x in range(0, 16, 4):
        c.rect(x, 2, 3, 12, WOOD)
        for y in range(3, 13, 3): c.px(x + 1, y, DK)
        c.px(x, 2, WOOD_D)
    c.rect(0, 0, 16, 1, DARK); c.rect(0, 13, 16, 1, HI)
    return c
def cut_tree_stump():
    c = blank(EARTH)
    c.rect(3, 6, 10, 6, WOOD_D); c.rect(4, 5, 8, 1, WOOD_D)
    c.rect(4, 7, 8, 4, WOOD)
    c.px(6, 8, WOOD_D); c.px(9, 9, WOOD_D)
    c.px(5, 7, HI); c.px(10, 10, HI)
    return c

# ---------- walls / buildings ----------
def brick_wall():
    c = blank(BASE)
    for y in range(0, 16, 2):
        off = 2 if (y // 2) % 2 else 6
        c.rect(0, y, 16, 1, DARK)
        for x in range(off % 4, 16, 4):
            c.px(x, y + 1, DARK)
    speckle(c, 4, HI, 3)
    return c
def house_wall(border=True):
    c = blank(BASE)
    speckle(c, 6, HI, 4)
    if border:
        c.rect(0, 0, 1, 16, DARK); c.rect(15, 0, 1, 16, DARK); c.rect(0, 0, 16, 1, DARK); c.rect(0, 15, 16, 1, DARK)
    return c
def roof(grad=True):
    c = blank(13)                       # town slot 13 = roof red base
    for y in range(0, 16, 2): c.rect(0, y, 16, 1, 12)   # roof highlight rows
    c.rect(0, 0, 16, 1, DK); c.rect(0, 15, 16, 1, DK)
    c.px(3, 3, 14); c.px(11, 7, 14); c.px(6, 12, 14)    # dark shingle speckle
    return c
def roof_ridge(h_step=1):
    c = blank(14)
    for y in range(16):
        for x in range(16):
            c.px(x, y, 14 if (x + y//4) % 8 < 2 else 13)
    c.rect(0, 0, 16, 2, DK)
    return c
def window():
    c = house_wall()
    c.rect(3, 4, 10, 8, DK)
    c.rect(4, 5, 8, 6, WAT)
    c.px(5, 6, WAT_HI); c.px(6, 6, WAT_HI); c.px(9, 9, WAT_D)
    c.rect(4, 7, 8, 3, 11)
    c.rect(4, 7, 8, 1, WAT)
    c.px(7, 5, DK); c.px(7, 8, DK); c.px(4, 8, DK)
    return c
def door():
    c = house_wall()
    c.rect(3, 2, 10, 14, WOOD_D)
    c.rect(4, 3, 8, 13, WOOD)
    c.rect(6, 3, 4, 1, HI)
    c.px(11, 9, YEL)
    return c
def sign(kind='wood'):
    c = blank(BASE)
    c.rect(2, 3, 12, 8, DK); c.rect(3, 2, 10, 8, WOOD)
    c.rect(3, 10, 10, 1, DK)
    c.rect(7, 11, 2, 4, WOOD_D)
    c.rect(4, 4, 8, 1, L); c.rect(4, 6, 6, 1, L)
    return c
def mart_sign():
    c = blank(HI)
    c.rect(1, 2, 14, 12, DK)
    c.rect(2, 3, 12, 10, WAT_D)
    # big M shape
    pts = [(3,4),(4,4),(6,5),(8,5),(10,4),(11,4),(11,10),(10,10),(10,6),(9,7),(7,7),(6,6),(4,6),(4,10),(3,10)]
    for x, y in pts: c.px(x, y, HI)
    c.rect(6, 8, 4, 2, HI)
    return c
def center_sign():
    c = blank(HI)
    c.rect(1, 1, 14, 14, DK); c.rect(2, 2, 12, 12, HI)
    for x, y in ((7,3),(8,3),(7,4),(8,4),(6,5),(9,5),(5,6),(10,6),(5,7),(10,7),(5,8),(6,9),(5,9),(10,8),(6,9)): c.px(x, y, RED)
    c.px(7,5,RED); c.px(8,5,RED)
    c.rect(6, 10, 4, 1, DK)
    c.px(5,10,DK); c.px(10,10,DK)
    return c
def pokeball_icon():
    c = blank()
    r = 5; cx, cy = 7, 7
    for y in range(-r, r+1):
        for x in range(-r, r+1):
            if x*x + y*y <= r*r:
                c.px(cx+x, cy+y, RED if y < 0 else L)
    c.outline(DK)
    c.rect(2, 7, 12, 2, DK)
    c.rect(6, 6, 4, 4, L); c.px(7,7,DK); c.px(8,8,L)
    c.px(6,3,L); c.px(8,10,RED)
    return c
def gym_sign():
    c = blank(HI)
    c.rect(1, 2, 14, 12, DK); c.rect(2, 3, 12, 10, YEL)
    c.rect(4, 5, 8, 2, RED); c.rect(5, 8, 6, 1, DK); c.rect(5, 10, 4, 1, DK)
    return c
def fence():
    c = blank()
    c.rect(0, 6, 16, 2, WOOD); c.rect(0, 11, 16, 2, WOOD)
    c.rect(0, 4, 16, 1, WOOD_D); c.rect(0, 13, 16, 1, WOOD_D)
    c.rect(2, 4, 1, 10, WOOD_D); c.rect(13, 4, 1, 10, WOOD_D)
    c.px(2, 5, HI); c.px(13, 5, HI)
    return c
def rock_wall():
    c = blank(EARTH_D)
    c.rect(0, 0, 16, 2, DK)
    c.rect(0, 7, 16, 1, DK); c.rect(5, 7, 6, 1, DK)
    c.rect(2, 3, 5, 3, EARTH); c.rect(9, 3, 5, 3, L); c.rect(3, 9, 4, 3, EARTH); c.rect(9, 9, 5, 4, L)
    c.px(4, 4, DK); c.px(11, 5, DARK); c.px(10, 11, DARK)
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
            if ch == '7': c.px(i, j, EARTH_D)
    for x, y in ((4,3),(6,3),(10,4),(12,6)): c.px(x, y, EARTH)
    for x, y in ((4,10),(11,11),(8,11)): c.px(x, y, DK)
    return c
def cave_hole():
    c = blank(DK)
    c.rect(1, 1, 14, 14, DK)
    c.rect(3, 3, 10, 10, DK)
    # rim
    for x in range(2, 14):
        c.px(x, 2, EARTH); c.px(x, 13, EARTH_D)
    for y in range(2, 14):
        c.px(2, y, EARTH); c.px(13, y, EARTH_D)
    return c

# ---------- interiors ----------
def wood_floor(seed=1):
    c = blank(WOOD)
    c.rect(0, 0, 16, 7, WOOD); c.rect(0, 7, 16, 1, WOOD_D); c.rect(0, 7, 16, 8, WOOD)
    c.rect(0, 15, 16, 1, WOOD_D)
    c.px(3, 7, HI); c.px(11, 15, HI)
    c.rect(7, 0, 1, 16, WOOD_D)
    c.rect(7, 8, 1, 7, WOOD_D); c.rect(7, 0, 1, 7, WOOD_D)
    return c
def tile_floor():
    c = blank(BASE)
    for y in (0, 8): c.rect(0, y, 16, 1, DARK)
    for x in (0, 8): c.rect(x, 0, 1, 16, DARK)
    c.rect(1, 1, 6, 6, HI); c.rect(9, 1, 6, 6, BASE); c.rect(1, 9, 6, 6, BASE); c.rect(9, 9, 6, 6, HI)
    return c
def carpet():
    c = blank(RED)
    c.rect(0,0,16,1,DK);c.rect(0,15,16,1,DK);c.rect(0,0,1,16,DK);c.rect(15,0,1,16,DK)
    c.rect(2,2,12,12,RED)
    c.rect(3,3,10,10,YEL)
    c.rect(6,6,4,4,DK); c.rect(7,7,2,2,HI)
    return c
def inner_wall(color=DARK):
    c = blank(DARK)
    c.rect(0,0,16,3,DK)
    c.rect(0,13,16,3,HI)
    c.rect(0,13,16,1,DARK)
    for x in range(0,16,4): c.px(x,5,HI)
    return c
def bookshelf():
    c = blank(WOOD_D)
    c.rect(1,1,14,14,WOOD)
    bookcols = (RED, YEL, WAT, EARTH)
    for row_y in (2, 6, 10):
        c.rect(1, row_y, 14, 1, DK)
        for i, x in enumerate((2, 5, 8, 11)):
            c.rect(x, row_y - 3 if row_y else 0, 2, 3, bookcols[(i + row_y) % 4])
        c.rect(1, row_y + 3, 14, 1, DK)
    c.rect(1, 14, 14, 1, DK)
    return c
def table():
    c = blank(BASE)
    c.rect(1, 3, 14, 10, WOOD)
    c.rect(1, 3, 14, 1, DK); c.rect(1, 12, 14, 1, DK); c.rect(1, 3, 1, 10, DK); c.rect(14, 3, 1, 10, DK)
    c.rect(2, 4, 12, 8, HI)
    c.rect(7, 4, 2, 8, BASE)
    return c
def pc_set():
    c = blank(BASE)
    c.rect(2, 5, 12, 10, HI)
    c.rect(2, 5, 12, 1, DK); c.rect(2, 15, 12, 1, DK); c.rect(2, 5, 1, 10, DK); c.rect(13, 5, 1, 10, DK)
    c.rect(4, 7, 8, 5, DK)
    c.rect(5, 8, 6, 3, WAT)
    c.px(6, 9, WAT_HI); c.px(9, 9, WAT_D)
    c.rect(4, 13, 2, 1, DARK); c.px(10, 13, HI)
    return c
def tv():
    c = blank(BASE)
    c.rect(2, 4, 12, 9, WOOD_D); c.rect(3, 5, 10, 7, DK)
    c.rect(4, 6, 8, 5, WAT)
    c.rect(4, 6, 4, 2, WAT_HI); c.px(6, 8, WAT_HI)
    c.rect(4, 13, 8, 2, WOOD_D); c.rect(5, 13, 2, 1, DK)
    return c
def bed():
    c = blank(BASE)
    c.rect(2, 1, 12, 14, WOOD)
    c.rect(2, 1, 12, 1, DK); c.rect(2, 1, 1, 14, DK); c.rect(13, 1, 1, 14, DK)
    c.rect(3, 2, 10, 4, HI)   # pillow
    c.rect(3, 7, 10, 7, WAT)  # blanket
    c.rect(3, 7, 10, 1, DK)
    c.rect(3, 12, 10, 1, WAT_D)
    c.rect(3, 9, 10, 1, WAT_HI)
    return c
def plant():
    c = wood_floor()
    # pot (terracotta) + leaves (interior slot 12/13 = greens)
    c.rect(5, 10, 6, 4, RED); c.rect(6, 9, 4, 1, DK)
    for x, y in ((7,3),(6,4),(8,4),(5,5),(7,5),(9,5),(4,6),(6,6),(8,6),(10,6),(5,7),(9,7)): c.px(x, y, EARTH)
    c.rect(6, 7, 4, 3, EARTH_D)
    c.px(7, 5, HI); c.px(5, 6, EARTH)
    return c
def counter():
    c = blank(BASE)
    c.rect(0, 3, 16, 3, WOOD); c.rect(0, 3, 16, 1, WOOD_D)
    c.rect(0, 6, 16, 1, HI); c.rect(0, 6, 16, 9, DARK)
    c.rect(0, 6, 16, 1, HI)
    c.rect(0, 14, 16, 2, DK)
    return c
def mart_shelf():
    c = blank(WOOD_D)
    c.rect(0,0,16,16,WOOD)
    itemcols = (RED, YEL, WAT, EARTH, WAT_D)
    for row_y in (3, 8, 13):
        c.rect(0, row_y, 16, 1, DK)
        for i, x in enumerate((1, 4, 7, 10, 13)):
            c.rect(x, row_y - 3, 2, 3, itemcols[(i + row_y) % 5])
            c.px(x, row_y - 3, HI if i % 3 else DARK)
    return c
def stairs(direction='up'):
    c = blank(BASE)
    if direction == 'up':
        for i, y in enumerate((2, 5, 8, 11, 14)):
            c.rect(0, y, 16, 3, HI if i % 2 else BASE)
            c.rect(0, y + 2, 16, 1, DK)
        c.rect(0, 0, 16, 2, DARK)
    return c
def mat(mat_col=DARK):
    c = wood_floor()
    c.rect(4, 6, 8, 5, DK)
    c.rect(5, 7, 6, 3, RED)
    c.rect(7, 7, 2, 1, DK)
    return c
def mansion_floor(seed=3):
    """Burnt ruin floor (Pokemon Mansion): dark ash with ember glints. Walking on
    it can trigger wild encounters (props.encounter = 'mansion')."""
    c = blank(WOOD_D)
    speckle(c, 12, DARK, seed); speckle(c, 6, DK, seed + 7)
    speckle(c, 3, RED, seed + 13)
    c.px(3, 12, EARTH_D); c.px(12, 4, EARTH_D)
    return c

# ---------- cave ----------
def cave_floor(seed=1):
    c = blank(BASE)
    speckle(c, 8, DARK, seed); speckle(c, 4, HI, seed + 11)
    c.px(3, 3, DK); c.px(12, 9, DK)
    return c
def cave_wall():
    c = blank(DK)
    c.rect(1, 1, 14, 14, DARK)
    for x, y in ((3,3),(9,4),(5,8),(12,10),(7,12)): c.px(x, y, DK)
    for x, y in ((13,2),(2,12)): c.px(x, y, HI)
    c.rect(0, 0, 16, 1, DK); c.rect(0, 15, 16, 1, DK)
    return c
def rubble(seed=2):
    c = cave_floor(seed)
    for x, y in ((3,4),(4,4),(3,5),(10,10),(11,9),(11,10),(6,12)): c.px(x, y, DK)
    c.rect(9, 3, 2, 2, DARK)
    c.px(9, 3, HI)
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
        'mansion_floor': {'encounter': 'mansion'},
    },
    'cave': {
        'floor': {'encounter': 'cave'}, 'floor2': {'encounter': 'cave'},
        'wall': {'solid': True}, 'rubble': {'solid': True},
        'water1': {'water': True}, 'ledge_face': {'ledge': 'S'},
    },
}

def build(outroot):
    global CUR
    spec = {
        'overworld': lambda: {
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
        'town': lambda: {
            'wall': brick_wall(), 'house_wall': house_wall(), 'roof': roof(),
            'roof_ridge': roof_ridge(), 'window': window(), 'door': door(),
            'mart_sign': mart_sign(), 'center_sign': center_sign(), 'gym_sign': gym_sign(),
        },
        'interior': lambda: {
            'wood_floor': wood_floor(), 'tile_floor': tile_floor(), 'carpet': carpet(),
            'wall': inner_wall(), 'bookshelf': bookshelf(), 'table': table(),
            'pc': pc_set(), 'tv': tv(), 'bed': bed(), 'plant': plant(),
            'counter': counter(), 'mart_shelf': mart_shelf(), 'stairs': stairs(),
            'door_mat': mat(), 'mansion_floor': mansion_floor(),
        },
        'cave': lambda: {
            'floor': cave_floor(1), 'floor2': cave_floor(5), 'wall': cave_wall(),
            'rubble': rubble(), 'water1': water(0), 'ledge_face': ledge_face(),
        },
    }
    sets = {}
    for name, fn in spec.items():
        CUR = PALETTES[name]
        sets[name] = fn()
    os.makedirs(os.path.join(outroot, 'assets', 'gfx', 'tilesets'), exist_ok=True)
    os.makedirs(os.path.join(outroot, 'data', 'tilesets'), exist_ok=True)
    for name, tiles in sets.items():
        # tileset strip
        keys = sorted(tiles.keys())
        tw = W * len(keys)
        strip = Canvas(tw, H, PALETTES[name], fill=-1)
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
        print(name, len(keys), 'tiles,', len(PALETTES[name]), 'colors')

if __name__ == '__main__':
    import sys
    build(sys.argv[1] if len(sys.argv) > 1 else '.')
