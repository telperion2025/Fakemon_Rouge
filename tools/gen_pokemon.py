"""FakeMon Rouge: procedural 56x56 battle sprite fallback set for all 151 species.
Per design doc 9.1: assets hand-drawn in code, indexed PNG, own creature designs in
the classic 4-shade style. front + back for every species; spec table is data, so a
species can be upgraded to a hand-pixelled sprite without touching this painter."""
import os, math, json
from gfxlib import Canvas, ramp_palette, mix_rgb
from gen_tiles import GB, L, LG, DG, DK

MID, DARK = LG, DG

# Gen-1-style type hues (original palette choices, not copied from any ROM)
TYPE_COLORS = {
    'Normal': (0xA8, 0xA8, 0x78), 'Fire': (0xF0, 0x80, 0x30), 'Water': (0x68, 0x90, 0xF0),
    'Electric': (0xF8, 0xD0, 0x30), 'Grass': (0x78, 0xC8, 0x50), 'Ice': (0x98, 0xD8, 0xD8),
    'Fighting': (0xC0, 0x30, 0x28), 'Poison': (0xA0, 0x40, 0xA0), 'Ground': (0xE0, 0xC0, 0x68),
    'Flying': (0xA8, 0x90, 0xF0), 'Psychic': (0xF8, 0x58, 0x88), 'Bug': (0xA8, 0xB8, 0x20),
    'Rock': (0xB8, 0xA0, 0x38), 'Ghost': (0x70, 0x58, 0x98), 'Dragon': (0x70, 0x38, 0xF8),
}

def species_pal(dex, pokedex=None):
    """6-slot shade ramp for a species, hue from its Gen-1 type(s) (40% blend of type 2)."""
    if pokedex is None:
        pokedex = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'data', 'pokedex.json')))
    entry = pokedex.get(str(dex), {})
    types = entry.get('types_gen1') or entry.get('types') or ['Normal']
    base = TYPE_COLORS.get(types[0], TYPE_COLORS['Normal'])
    if len(types) > 1 and types[1] in TYPE_COLORS:
        base = mix_rgb(base, TYPE_COLORS[types[1]], 0.35)
    return ramp_palette(base)

def add_ell(mask, cx, cy, rx, ry):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / (rx + .35)) ** 2 + ((y - cy) / (ry + .35)) ** 2 <= 1:
                mask.add((x, y))

def add_rect(mask, x, y, w, h):
    for j in range(y, y + h):
        for i in range(x, x + w):
            mask.add((i, j))

def add_taper(mask, a, b, w0, w1=None):
    w1 = w0 if w1 is None else w1
    dist = max(2, math.hypot(b[0] - a[0], b[1] - a[1]))
    steps = int(dist)
    for s in range(steps + 1):
        t = s / steps
        px = int(a[0] + (b[0] - a[0]) * t); py = int(a[1] + (b[1] - a[1]) * t)
        w = w0 + (w1 - w0) * t
        add_ell(mask, px, py, max(1, w), max(1, w))

def stamp_px(c, pts, col):
    for x, y in pts: c.px(x, y, col)

def smooth(mask):
    """Dilate by ~1 with rounding (fills single-pixel gaps)."""
    out = set()
    for (x, y) in mask:
        out.add((x, y))
        if (x+1, y) not in mask and (x, y+1) not in mask and (x+1, y+1) not in mask:
            out.add((x+1, y+1))
    return out

def colorize(mask, pal=None):
    """Directional lighting onto a per-species shade ramp.
    Slots: 0=light 1=mid 2=shadow 3=outline 4=specular white 5=mid-dark."""
    if pal is None:
        pal = ramp_palette((0xa8, 0xb8, 0x20))   # classic GB green ramp fallback
    c = Canvas(56, 56, pal, fill=-1)
    allm = set()
    for x, y in mask:
        if 0 <= x < 56 and 0 <= y < 56: allm.add((x, y))
    for x, y in allm:
        above = (x, y - 1) in allm
        below = (x, y + 1) in allm
        left = (x - 1, y) in allm
        right = (x + 1, y) in allm
        n = sum((above, below, left, right))
        if n < 2:
            c.g[y][x] = 3                                   # outline
        elif not above and not left:
            c.g[y][x] = 4                                   # specular highlight
        elif not above or not left:
            c.g[y][x] = 0                                   # lit
        elif not below or not right:
            c.g[y][x] = 2                                   # shadow
        else:
            c.g[y][x] = 1                                   # mid
    # outline ring (darkest) around border
    for x, y in list(allm):
        for dx, dy in ((0,-1),(0,1),(-1,0),(1,0),(1,1),(-1,-1),(1,-1),(-1,1)):
            if (x+dx, y+dy) not in allm and 0 <= y+dy < 56 and 0 <= x+dx < 56:
                c.g[y+dy][x+dx] = 3 if c.g[y+dy][x+dx] == -1 else c.g[y+dy][x+dx]
    return c, allm

def eyes(c, x1, y1, x2, size=2, glint=True, angry=False):
    for (ex, ey) in ((x1, y1), (x2, y1)):
        rectpx = [(ex + dx, ey + dy) for dx in range(size) for dy in range(size)]
        stamp_px(c, rectpx, 3)
        if glint: c.px(ex, ey, 4)     # white specular glint
        if angry:
            for dx in range(size): c.px(ex + dx, ey - 1, 3)

def mouth(c, cx, y, w, open_=False):
    if open_:
        for dx in range(-w // 2, w // 2 + 1):
            c.px(cx + dx, y, 3); c.px(cx + dx, y + 1, 3)
    else:
        for dx in range(-w // 2, w // 2 + 1):
            c.px(cx + dx, y, 3)

# ----------------------------------------------------------------------------
# arch painters: return (mask, head_center, body_loc, extra_callable(c))
# layout constants scaled by s
# ----------------------------------------------------------------------------
def a_quad(s, feats, back):
    mask = set()
    body_y = int(30 + 6 * s); h = int(10 * s); w = int(11 * s)
    cx = 28
    add_ell(mask, cx, body_y, w, h)              # torso
    hx, hy = cx - int(w * .55), body_y - int(h * 1.05)
    add_ell(mask, hx, hy, int(7 * s) + 1, int(6.5 * s) + 1)  # head
    if 'ears_L' in feats:  # long bunny ears
        for dx in (-3, 1):
            add_taper(mask, (hx + int(dx * s), hy - int(5 * s)), (hx + int((dx - 1) * s), hy - int(14 * s)), 2, 1)
    elif 'ears_r' in feats:
        add_ell(mask, hx - int(2 * s), hy - int(6 * s), 2, 2)
        add_ell(mask, hx + int(3 * s), hy - int(6 * s), 2, 2)
    elif 'ears_p' in feats:
        add_taper(mask, (hx - int(3 * s), hy - int(4 * s)), (hx - int(5 * s), hy - int(9 * s)), 2, 1)
        add_taper(mask, (hx + int(3 * s), hy - int(4 * s)), (hx + int(5 * s), hy - int(9 * s)), 2, 1)
    if 'horn' in feats:
        add_taper(mask, (hx, hy - int(6 * s)), (hx + int(4 * s), hy - int(11 * s)), 2, 0)
    if 'horn2' in feats:
        add_taper(mask, (hx - int(4 * s), hy - int(5 * s)), (hx - int(6 * s), hy - int(10 * s)), 1, 0)
        add_taper(mask, (hx + int(4 * s), hy - int(5 * s)), (hx + int(6 * s), hy - int(10 * s)), 1, 0)
    if 'mane' in feats:
        add_ell(mask, hx, hy - int(2 * s), int(9 * s), int(7 * s))
    # legs
    for dx in (-1, 1):
        lx = cx + int(dx * (w * 0.62))
        add_rect(mask, lx - 2, body_y + int(h * 0.5), 4, int(6 * s))
    # tail
    tx = cx + w
    if 'tail_puff' in feats:
        add_ell(mask, tx + 3, body_y - 3, 4, 4)
    elif 'tail_flame' in feats:
        add_taper(mask, (tx, body_y - 2), (tx + 5, body_y + 2), 2, 1)
    else:
        add_taper(mask, (tx, body_y - 3), (tx + int(7 * s), body_y + 1 - int(4 * s)), 2, 1)
    if 'spikeback' in feats:
        for i in range(3):
            sx = cx - int(w * 0.6) + i * int(w * 0.6)
            add_taper(mask, (sx, body_y - h + 2), (sx + 1, body_y - h - 4), 1, 0)
    if 'plates' in feats:
        add_rect(mask, cx - int(w * 0.8), body_y - int(h * 0.6), int(w * 1.6), 3)
    if 'shell' in feats:
        add_rect(mask, cx - int(w * 0.7), body_y - h, int(w * 1.4), int(h * 0.8))
    if 'pouch' in feats:
        add_ell(mask, cx - int(w * 0.5), body_y + 2, int(3 * s), int(4 * s))
    return mask, (hx, hy), ('face', hx, hy)

def a_biped(s, feats, back):
    mask = set()
    cx = 28; hy = int(14 + 4 * (1 - s)); w = int(8 * s) + 2
    add_ell(mask, cx, hy + 5, int(w * 0.9), int(8 * s))  # torso
    add_ell(mask, cx, hy, w, w - 2)                      # head
    if 'horns_bull' in feats:
        add_taper(mask, (cx - w, hy - 3), (cx - w - 5, hy - 8), 2, 0)
        add_taper(mask, (cx + w, hy - 3), (cx + w + 5, hy - 8), 2, 0)
    if 'crest' in feats:
        add_taper(mask, (cx, hy - w + 1), (cx - 2, hy - w - 6), 2, 0)
    if 'hair_r' in feats and not back:
        add_rect(mask, cx - w, hy - w + 3, 2 * w, 4)
        add_rect(mask, cx - w, hy - w + 2, 3, 4); add_rect(mask, cx + w - 3, hy - w + 1, 3, 5)
    if 'ears_L' in feats:
        add_taper(mask, (cx - 4, hy - 5), (cx - 8, hy - 12), 2, 1)
        add_taper(mask, (cx + 4, hy - 5), (cx + 8, hy - 12), 2, 1)
    # arms
    for dx in (-1, 1):
        ax = cx + dx * w
        add_taper(mask, (ax, hy + 3), (ax + dx * 3, hy + 8), 2, 1)
    # legs
    for dx in (-1, 1):
        lx = cx + dx * (w // 2)
        add_rect(mask, lx - 2, hy + int(8 * s) + 6, 4, int(6 * s))
    # feet
    for dx in (-1, 1):
        lx = cx + dx * (w // 2)
        add_rect(mask, lx - 3, hy + int(8 * s) + 6 + int(6 * s), 6, 2)
    if 'tail' in feats:
        add_taper(mask, (cx, hy + int(8 * s) + 4), (cx + 9, hy + int(8 * s) + 9), 3, 1)
    if 'wings_l' in feats:
        for dx in (-1, 1):
            add_taper(mask, (cx + dx * 5, hy + 3), (cx + dx * 16, hy + 14), 6, 2)
    return mask, (cx, hy), ('face', cx, hy)

def a_bird(s, feats, back):
    mask = set()
    cx, cy = 28, int(26 + 6 * s)
    w = int(7 * s) + 2
    add_ell(mask, cx, cy, w + 2, w)                     # body
    hy = cy - int(w * 0.9)
    add_ell(mask, cx, hy, w - 1, w - 2)                 # head
    if 'crest' in feats:
        add_taper(mask, (cx, hy - w + 2), (cx + 4, hy - w - 5), 2, 0)
        add_taper(mask, (cx, hy - w + 2), (cx - 4, hy - w - 5), 1, 0)
    # beak
    add_taper(mask, (cx - 1, hy + 2), (cx - 7, hy + 4), 2, 0)
    # tail feathers
    add_taper(mask, (cx + w, cy + 2), (cx + w + int(7 * s), cy + 6), 3, 1)
    for dy in (-2, 2):
        add_taper(mask, (cx + w - 1, cy + dy), (cx + w + int(6 * s), cy + dy + 4), 2, 1)
    # wings
    if 'wings_l' in feats:
        for dx in (-1, 1):
            add_taper(mask, (cx, cy - 2), (cx + dx * 14, cy + 8), 5, 2)
    else:
        add_ell(mask, cx - w - 1, cy + 1, 4, int(5 * s))
        add_ell(mask, cx + w + 1, cy + 1, 4, int(5 * s))
    # legs + claws
    for dx in (-3, 2):
        add_rect(mask, cx + dx, cy + w, 2, int(4 * s))
        for k in range(3):
            mask.add((cx + dx + k - 1, cy + w + int(4 * s) + 1))
    if 'plume3' in feats:
        add_taper(mask, (cx + 2, hy - 4), (cx + 6, hy - 10), 2, 1)
    return mask, (cx, hy), ('face', cx, hy)

def a_bug(s, feats, back):
    mask = set()
    cx, cy = 28, int(28 + 5 * s)
    w = int(8 * s) + 2
    add_ell(mask, cx, cy, w, w - 2)                    # abdomen/thorax
    add_ell(mask, cx - w + 2, cy - w + 1, int(5 * s) + 1, int(5 * s))  # head
    # antennae
    for dy in (-3, 1):
        add_taper(mask, (cx - w + 1, cy - w - 1), (cx - w - 1 + dy, cy - w - 6), 1, 0)
    # legs
    for dy in range(-1, 2):
        for dx in (-1, 1):
            add_taper(mask, (cx + dx * (w - 2), cy + dy * 4), (cx + dx * (w + 7), cy + dy * 4 + (2 if dx > 0 else -1)), 1, 0)
    if 'wings_l' in feats and not back:
        for dx in (-1, 1):
            add_taper(mask, (cx + dx * 4, cy - 4), (cx + dx * 15, cy - 8), 6, 3)
    if 'pincers' in feats:
        add_taper(mask, (cx - w - 1, cy - w), (cx - w - 6, cy - w - 4), 2, 1)
        add_taper(mask, (cx - w - 1, cy - w + 2), (cx - w - 6, cy - w + 5), 2, 1)
    if 'mushroom' in feats:
        add_ell(mask, cx - w + 2, cy - w + 1, int(6 * s) + 2, int(4 * s))
    return mask, (cx - w + 2, cy - w + 1), ('face', cx - w + 2, cy - w + 1)

def a_worm(s, feats, back):
    mask = set()
    pts = [(44, 30), (36, 34), (28, 33), (20, 34), (14, 29), (12, 22)]
    for i in range(len(pts) - 1):
        add_taper(mask, pts[i], pts[i + 1], int(4 * s) + 1, int(4 * s))
    head = (14, 22)
    add_ell(mask, head[0], head[1] - 4, int(6 * s) + 1, int(6 * s))
    if 'antenna' in feats or 'worm' in feats:
        add_taper(mask, (head[0] - 3, head[1] - 7), (head[0] - 5, head[1] - 12), 1, 0)
        add_taper(mask, (head[0] + 3, head[1] - 7), (head[0] + 5, head[1] - 12), 1, 0)
    return mask, head, ('face', head[0], head[1] - 4)

def a_serpent(s, feats, back):
    mask = set()
    big = s >= 1.2
    w = int(6 * s)
    pts = [(46, 40), (40, 34), (42, 26), (34, 22), (26, 24), (20, 20), (16, 14), (20, 9), (28, 8)]
    for i in range(len(pts) - 1):
        add_taper(mask, pts[i], pts[i + 1], w, int(w * 0.7))
    hx, hy = 28, 8
    add_ell(mask, hx, hy, w + 2, w)                     # head
    if 'hood' in feats:
        add_ell(mask, hx, hy + 4, w + 4, w + 3)
        mask -= {(x, y) for (x, y) in mask if y > hy + 8}
    if 'horn' in feats:
        add_taper(mask, (hx - 2, hy - w), (hx - 4, hy - w - 5), 1, 0)
        add_taper(mask, (hx + 2, hy - w), (hx + 4, hy - w - 5), 1, 0)
    if 'fin' in feats:
        add_taper(mask, (hx, hy - w - 1), (hx, hy - w - 6), 2, 0)
    return mask, (hx, hy), ('face', hx, hy)

def a_fish(s, feats, back):
    mask = set()
    cx, cy = 28, 30
    rx, ry = int(10 * s) + 2, int(7 * s) + 1
    add_ell(mask, cx, cy, rx, ry)
    # tail fin + top fin
    add_taper(mask, (cx + rx - 2, cy), (cx + rx + 8, cy + 5), 4, 1)
    add_taper(mask, (cx + rx - 2, cy), (cx + rx + 8, cy - 5), 4, 1)
    if 'fin' in feats or True:
        add_taper(mask, (cx - 2, cy - ry), (cx + 4, cy - ry - 7), 3, 0)
    # side fin
    add_taper(mask, (cx, cy + 2), (cx - 7, cy + 7), 2, 0)
    if 'pout' in feats:
        add_taper(mask, (cx - rx, cy), (cx - rx - 4, cy), 2, 1)
    hx, hy = cx - int(rx * 0.45), cy - 1
    return mask, (hx, hy), ('face', hx, hy)

def a_blob(s, feats, back):
    mask = set()
    cx, cy = 28, int(32 - 2 * s)
    rx, ry = int(13 * s) + 2, int(11 * s) + 2
    add_ell(mask, cx, cy, rx, ry)
    if 'ears_L' in feats:
        add_taper(mask, (cx - 5, cy - ry + 2), (cx - 10, cy - ry - 6), 3, 1)
        add_taper(mask, (cx + 5, cy - ry + 2), (cx + 10, cy - ry - 6), 3, 1)
    if 'ears_r' in feats:
        add_ell(mask, cx - 5, cy - ry, 3, 3); add_ell(mask, cx + 5, cy - ry, 3, 3)
    if 'curl' in feats:
        add_taper(mask, (cx + rx - 2, cy + 2), (cx + rx + 6, cy - 4), 3, 1)
    if 'ghost' in feats:
        # wavy bottom
        for x in range(cx - rx, cx + rx + 1):
            for y in range(cy + ry - 6, cy + ry + 1):
                if (x, y) in mask: mask.discard((x, y))
            if (x - (cx - rx)) % 6 < 3:
                for y in range(cy + ry - 6, cy + ry + 1): mask.add((x, y))
    return mask, (cx, cy), ('face', cx, cy - 2)

def a_ghost(s, feats, back):
    mask = set()
    cx, cy = 28, 22
    r = int(14 * s) + 2
    add_ell(mask, cx, cy, r, r)
    add_ell(mask, cx, cy + r - 2, r, int(r * 0.8))     # trailing body
    for i, dy in enumerate((4, 8, 12)):
        lx = cx - r + 2 + i * 2
        add_taper(mask, (cx - r + 2, cy + 6 + i * 3), (cx - r - 6, cy + 10 + i * 3), 3, 1)
        add_taper(mask, (cx + r - 2, cy + 6 + i * 3), (cx + r + 6, cy + 10 + i * 3), 3, 1)
    mask.discard  # noop
    return mask, (cx, cy), ('gloweyes', cx, cy)

def a_rock(s, feats, back):
    mask = set()
    cx, cy = 28, 30
    r = int(12 * s) + 2
    # angular boulder: polygon fill
    pts = [(cx - r, cy + int(r * .5)), (cx - int(r * .8), cy - int(r * .6)), (cx, cy - r),
           (cx + int(r * .9), cy - int(r * .5)), (cx + r, cy + int(r * .4)), (cx, cy + int(r * .8))]
    minx = min(p[0] for p in pts); maxx = max(p[0] for p in pts)
    miny = min(p[1] for p in pts); maxy = max(p[1] for p in pts)
    def inpoly(x, y):
        inside = False
        j = len(pts) - 1
        for i in range(len(pts)):
            xi, yi = pts[i]; xj, yj = pts[j]
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi:
                inside = not inside
            j = i
        return inside
    for x in range(minx, maxx + 1):
        for y in range(miny, maxy + 1):
            if inpolygon := inpoly(x, y): mask.add((x, y))
    if 'arms' in feats:
        for dx in (-1, 1):
            add_taper(mask, (cx + dx * r, cy), (cx + dx * (r + 6), cy + 5), 2, 1)
    if 'spikes' in feats:
        for ang in (60, 120, 200, 340):
            ax = cx + int(r * math.cos(math.radians(ang)))
            ay = cy + int(r * math.sin(math.radians(ang)))
            bx = cx + int((r + 5) * math.cos(math.radians(ang)))
            by = cy + int((r + 5) * math.sin(math.radians(ang)))
            add_taper(mask, (ax, ay), (bx, by), 1, 0)
    if 'face' in feats:
        return mask, (cx, cy - 2), ('gloweyes', cx, cy - 2)
    return mask, (cx, cy), ('face', cx, cy - 2)

def a_crab(s, feats, back):
    mask = set()
    cx, cy = 28, 30
    rx, ry = int(9 * s) + 2, int(6 * s) + 1
    add_ell(mask, cx, cy, rx, ry)
    eyes_y = cy - ry - 3
    mask.add; add_rect(mask, cx - 5, eyes_y, 2, 4); add_rect(mask, cx + 3, eyes_y, 2, 4)
    for dx in (-1, 1):
        px = cx + dx * (rx + 2)
        add_ell(mask, px + dx * 3, cy - 3, int(4 * s) + 2, int(4 * s) + 1)  # claw
        mask.discard((px + dx * 5, cy - 6))
    for dx in (-1, 1):
        for k in range(3):
            add_taper(mask, (cx + dx * rx, cy + k * 3), (cx + dx * (rx + 6), cy + k * 3 + 3), 1, 0)
    return mask, (cx, cy - 4), ('stalk', cx, eyes_y)

def a_plant(s, feats, back):
    mask = set()
    cx, cy = 28, int(30 + 4 * s)
    r = int(9 * s) + 3
    add_ell(mask, cx, cy, r, r)                          # seed body
    add_rect(mask, cx - 6, cy + r - 2, 4, int(5 * s))    # legs
    add_rect(mask, cx + 2, cy + r - 2, 4, int(5 * s))
    for dx in (-6, 2):                                   # arms
        add_taper(mask, (cx + dx, cy - 1), (cx + dx - 3, cy + 4), 2, 1)
    hy = cy - r - int(4 * s)
    add_ell(mask, cx, hy, int(6 * s) + 1, int(5 * s) + 1) # head
    if 'leaves' in feats:
        for dx in (-1, 1):
            add_taper(mask, (cx + dx * 3, hy - 4), (cx + dx * 9, hy - 9), 2, 3)
    if 'bud' in feats:
        add_ell(mask, cx, hy - 6, 4, 4)
    if 'flower' in feats:
        for ang in range(0, 360, 60):
            fx = cx + 9 * math.cos(math.radians(ang)); fy = hy - 7 + 9 * math.sin(math.radians(ang))
            add_ell(mask, int(fx), int(fy), 3, 3)
        add_ell(mask, cx, hy - 7, 3, 3)
    return mask, (cx, hy), ('face', cx, hy)

def a_mammal_aqua(s, feats, back):
    mask = set()
    cx, cy = 28, 28
    rx, ry = int(13 * s) + 2, int(9 * s) + 2
    add_ell(mask, cx, cy, rx, ry)
    hx, hy = cx - int(rx * 0.55), cy - int(ry * 0.55)
    add_ell(mask, hx, hy, int(6 * s) + 1, int(5 * s) + 1)
    if 'ears_p' in feats:
        add_taper(mask, (hx + 2, hy - 4), (hx + 5, hy - 8), 1, 0)
    if 'fin' in feats:
        add_taper(mask, (cx - 2, cy - ry), (cx + 2, cy - ry - 8), 3, 0)
    # flippers
    add_taper(mask, (cx - rx + 4, cy + ry - 4), (cx - rx - 4, cy + ry), 2, 1)
    add_taper(mask, (cx + rx - 4, cy - 2), (cx + rx + 5, cy + 2), 3, 1)
    # tail fluke
    add_taper(mask, (cx + rx - 2, cy + 6), (cx + rx + 7, cy + 2), 2, 0)
    add_taper(mask, (cx + rx - 2, cy + 6), (cx + rx + 7, cy + 11), 2, 0)
    if 'shell' in feats:
        add_rect(mask, cx - int(rx * 0.6) + 2, cy - 2, int(rx * 1.3), int(ry * 0.9))
    return mask, (hx, hy), ('face', hx, hy)

def a_bat(s, feats, back):
    mask = set()
    cx, cy = 28, 26
    r = int(11 * s) + 1
    add_ell(mask, cx, cy, r, int(r * 0.85))
    hy = cy - r + 3
    add_ell(mask, cx, hy, int(r * .6), int(r * .5))
    # membrane wings with scalloped bottom
    for dx in (-1, 1):
        add_taper(mask, (cx + dx * 4, cy - 2), (cx + dx * (r + 8), cy - 4), 5, 3)
        for k in (0, 1):
            sx = cx + dx * (r + 1 + k * 6)
            add_taper(mask, (sx, cy - 4 + k), (sx - dx * 4, cy + 4 + k * 3), 2, 0)
    if 'fangs' in feats and not back:
        pass
    return mask, (cx, hy), ('face', cx, hy)

def a_star(s, feats, back):
    mask = set()
    cx, cy = 28, 28; R = int(16 * s) + 2; r = int(5 * s) + 1
    for i in range(10):
        ang1 = -90 + i * 36 - 18
        ang2 = -90 + (i + 1) * 36 - 18
        p1 = (cx + (R if i % 2 == 0 else r) * math.cos(math.radians(ang1)), cy + (R if i % 2 == 0 else r) * math.sin(math.radians(ang1)))
        p2 = (cx + (R if (i + 1) % 2 == 0 else r) * math.cos(math.radians(ang2)), cy + (R if (i + 1) % 2 == 0 else r) * math.sin(math.radians(ang2)))
        for j in range(6):
            t = j / 5
            add_ell(mask, int(cx + (p1[0] - cx) * (1 - t)), int(cy + (p1[1] - cy) * (1 - t)), 3, 3)
    add_ell(mask, cx, cy, R - 2, R - 2)
    return mask, (cx, cy), ('gloweyes', cx, cy)

def a_ball(s, feats, back):
    mask = set()
    cx, cy = 28, 30; r = int(15 * s) + 1
    add_ell(mask, cx, cy, r, r)
    if 'bolt' in feats:
        return mask, (cx, cy), ('ballface', cx, cy, 'bolt')
    return mask, (cx, cy), ('ballface', cx, cy, 'ball')

def a_multi3(s, feats, back):
    """Three sub-units (Dugtrio / Magneton style)."""
    mask = set()
    r = int(8 * s) + 2
    positions = [(16, 30), (40, 32), (28, 20)]
    for (x, y) in positions:
        add_ell(mask, x, y, r, r)
    faces = [(p[0], p[1] - 2, int(r * 0.7)) for p in positions]
    return mask, positions[2], ('multiface', faces)

def a_egg(s, feats, back):
    mask = set()
    cx, cy = 28, 30
    add_ell(mask, cx, cy, int(11 * s) + 2, int(13 * s) + 2)
    if 'crack' in feats:
        pts = [(cx - 8, cy - 2), (cx - 3, cy + 2), (cx + 2, cy - 3), (cx + 7, cy + 3)]
        for i in range(len(pts) - 1):
            add_taper(mask, pts[i], pts[i + 1], 1, 0)
    return mask, (cx, cy), ('face', cx, cy)

def a_horse(s, feats, back):
    """Equine: tall legs, arched neck, mane, flame/feature tail via quad tail flags."""
    mask = set()
    cx = 28; body_y = int(26 + 4 * s); w = int(12 * s); h = int(8 * s)
    add_ell(mask, cx, body_y, w, h)
    # long neck up-left
    add_taper(mask, (cx - w + 4, body_y - 3), (cx - w - 2, body_y - int(12 * s)), max(2, int(3 * s)), max(2, int(2 * s)))
    hx, hy = cx - w - 2, body_y - int(12 * s)
    add_ell(mask, hx, hy, int(4 * s) + 1, int(3.5 * s) + 1)
    # mane along neck
    for k in range(4):
        add_rect(mask, hx + 3 + k * 2, hy + 2 + k * int(3 * s), 2, 3)
    # long legs
    for dx in (-1, 0, 1):
        lx = cx + int(dx * w * 0.7)
        add_rect(mask, lx - 2, body_y + h - 4, 4, int(14 * s))
    # hooves
    for dx in (-1, 0, 1):
        lx = cx + int(dx * w * 0.7)
        add_rect(mask, lx - 2, body_y + h - 4 + int(14 * s), 4, 2)
    # tail
    tx = cx + w - 2
    if 'tail_flame' in feats:
        add_taper(mask, (tx, body_y - 2), (tx + 4, body_y - 10), 3, 1)
    else:
        add_taper(mask, (tx, body_y - 4), (tx + 5, body_y + int(6 * s)), 3, 1)
    if 'horn' in feats:
        add_taper(mask, (hx + 1, hy - 4), (hx + 3, hy - 9), 1, 0)
    return mask, (hx, hy), ('face', hx, hy)

ARCH = {
    'quad': a_quad, 'biped': a_biped, 'bird': a_bird, 'bug': a_bug, 'worm': a_worm,
    'serpent': a_serpent, 'fish': a_fish, 'blob': a_blob, 'ghost': a_ghost,
    'rock': a_rock, 'crab': a_crab, 'plant': a_plant, 'aqua': a_mammal_aqua,
    'bat': a_bat, 'star': a_star, 'ball': a_ball, 'multi3': a_multi3, 'egg': a_egg,
    'horse': a_horse,
}
