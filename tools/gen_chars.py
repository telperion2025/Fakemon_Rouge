"""Overworld (16x16) and battle (56x56) trainer character sprites, hand-authored
procedural pixel art in the classic style. Amiga-grade upgrade: each character gets
its own 8-color palette (skin/cloth/pants/hair/hat/dark/white/badge) via gfxlib.char_pal;
sprite geometry is unchanged."""
import os, json
from gfxlib import Canvas, to_ascii, char_pal
from gen_tiles import GB, L, LG, DG, DK

# per-character colors: skin, cloth (shirt/dress), hair, hat (None = no hat color)
CHAR_COLORS = {
    'player':      dict(skin=(0xf8,0xc8,0xa0), cloth=(0xe8,0x38,0x20), hair=(0x58,0x30,0x18), hat=(0xe8,0x38,0x20), pants=(0x30,0x50,0xc8)),
    'rival':       dict(skin=(0xf0,0xc0,0x90), cloth=(0x30,0x50,0xc8), hair=(0x20,0x20,0x20), pants=(0x38,0x38,0x40)),
    'mother':      dict(skin=(0xf8,0xc8,0xa0), cloth=(0xe8,0x88,0xb8), hair=(0xb8,0x78,0x38)),
    'oak':         dict(skin=(0xf0,0xc8,0xa0), cloth=(0xe8,0xe8,0xe8), hair=(0xc8,0xc8,0xc8)),
    'nurse':       dict(skin=(0xf8,0xc8,0xa0), cloth=(0xf8,0xf8,0xf8), hair=(0xe8,0xb8,0x78)),
    'mart_clerk':  dict(skin=(0xf8,0xc8,0xa0), cloth=(0x38,0xb8,0xa8), hair=(0x58,0x30,0x18)),
    'gym_guide':   dict(skin=(0xf8,0xc8,0xa0), cloth=(0xc8,0xa0,0x38), hair=(0x58,0x30,0x18)),
    'youngster':   dict(skin=(0xf8,0xc8,0xa0), cloth=(0xf8,0xf8,0xf8), hair=(0x58,0x30,0x18), hat=(0xe8,0x38,0x20)),
    'lass':        dict(skin=(0xf8,0xc8,0xa0), cloth=(0xf8,0x98,0xc8), hair=(0xf8,0xd0,0x38)),
    'bug_catcher': dict(skin=(0xf8,0xc8,0xa0), cloth=(0xd8,0xc8,0x90), hair=(0x58,0x30,0x18), hat=(0x58,0xb8,0x38)),
    'fisher':      dict(skin=(0xf8,0xc8,0xa0), cloth=(0x48,0x98,0xd8), hair=(0x58,0x30,0x18)),
    'hiker':       dict(skin=(0xf8,0xc8,0xa0), cloth=(0xa8,0x68,0x38), hair=(0x40,0x18,0x08)),
    'rocker':      dict(skin=(0xf8,0xc8,0xa0), cloth=(0x28,0x28,0x28), hair=(0xc8,0x28,0x28)),
    'psychic':     dict(skin=(0xf8,0xc8,0xa0), cloth=(0x70,0x38,0xb8), hair=(0x18,0x10,0x18)),
    'gentleman':   dict(skin=(0xf8,0xc8,0xa0), cloth=(0x38,0x38,0x48), hair=(0x10,0x10,0x18), hat=(0x28,0x28,0x38)),
    'officer':     dict(skin=(0xf8,0xc8,0xa0), cloth=(0x28,0x48,0xb8), hair=(0x38,0x28,0x18), hat=(0x28,0x48,0xb8)),
    'guard':       dict(skin=(0xf8,0xc8,0xa0), cloth=(0x30,0x50,0xc8), hair=(0xc8,0xc8,0xc8)),
    'girl_twin':   dict(skin=(0xf8,0xc8,0xa0), cloth=(0x98,0xd8,0xf8), hair=(0xf8,0xb8,0x38)),
    'gym_leader_brock':   dict(skin=(0xf8,0xc8,0xa0), cloth=(0xa8,0x98,0x78), hair=(0x58,0x30,0x18)),
    'gym_leader_misty':   dict(skin=(0xf8,0xc8,0xa0), cloth=(0x58,0xb8,0xf8), hair=(0xf8,0xd0,0x38)),
    'gym_leader_surge':   dict(skin=(0xf8,0xc8,0xa0), cloth=(0xb8,0xb8,0x98), hair=(0xe8,0xe8,0xe8)),
    'gym_leader_erika':   dict(skin=(0xf8,0xc8,0xa0), cloth=(0x98,0xd8,0x58), hair=(0xe8,0x78,0x38)),
    'gym_leader_koga':    dict(skin=(0xf8,0xc8,0xa0), cloth=(0x48,0x30,0x38), hair=(0x18,0x10,0x18), hat=(0x58,0x30,0x48)),
    'gym_leader_sabrina': dict(skin=(0xf8,0xc8,0xa0), cloth=(0xd8,0x58,0xb8), hair=(0x28,0x28,0x28)),
    'gym_leader_blaine':  dict(skin=(0xf8,0xc8,0xa0), cloth=(0xd8,0x68,0x38), hair=(0xc8,0xc8,0xc8)),
    'gym_leader_giovanni': dict(skin=(0xf8,0xc8,0xa0), cloth=(0x38,0x38,0x38), hair=(0x18,0x18,0x18), hat=(0x28,0x28,0x28)),
    'elite_lorelei':      dict(skin=(0xf8,0xd8,0xe8), cloth=(0x98,0xd8,0xf8), hair=(0xe8,0xf8,0xf8)),
    'elite_bruno':        dict(skin=(0xd8,0xa0,0x70), cloth=(0xc8,0x78,0x38), hair=(0x18,0x18,0x18)),
    'elite_agatha':       dict(skin=(0xf0,0xd0,0xd8), cloth=(0x98,0x58,0xc8), hair=(0xe8,0xe8,0xf8)),
    'elite_lance':        dict(skin=(0xf8,0xc8,0xa0), cloth=(0x48,0x58,0xc8), hair=(0x28,0x28,0x28)),
}

def char_palette(name):
    cc = CHAR_COLORS.get(name)
    if cc is None:
        return list(GB) + [(0x10,0x20,0x10,255), (0x10,0x20,0x10,255), (255,255,255,255), (0xf8,0xd0,0x38,255)]
    return char_pal(cc['skin'], cc['cloth'], cc['hair'], cc.get('hat'), pants=cc.get('pants'))

def draw_overworld(opts, direction, frame, pal=None):
    """16x16 Canvas; direction in NESW; frame 0=stand, 1/2=walk.
    pal: 8-slot palette, slots 0=skin 1=cloth 2=cloth-dark 3=hair 4=hat 5=dark 6=white 7=accent."""
    if pal is None:
        pal = list(GB) + [(0x10,0x20,0x10,255), (0x10,0x20,0x10,255), (255,255,255,255), (0xf8,0xd0,0x38,255)]
    c = Canvas(16, 16, pal, fill=-1)
    skin, cloth, cloth2, hair, hatc, darkc, white, accent = range(8)
    hat = opts.get('hat')
    hair_style = opts.get('hair', 'short')
    outfit = opts.get('outfit')
    hx, hy = 5, 1
    c.rect(hx, hy, 6, 1, hair)
    hair_rows = 2
    c.rect(hx, hy + 1, 6, hair_rows, hair)
    if hair_style == 'spiky':
        c.px(hx - 1, hy, hair); c.px(hx + 6, hy, hair)
        c.px(hx, hy - 1, hair); c.px(hx + 3, hy - 1, hair); c.px(hx + 5, hy - 1, hair)
        c.px(hx - 1, hy + 1, hair); c.px(hx + 6, hy + 1, hair)
    if hair_style == 'long':
        c.rect(hx - 1, hy + 1, 1, 6, hair); c.rect(hx + 6, hy + 1, 1, 6, hair)
    if hair_style == 'bun':
        c.px(hx + 2, hy - 1, hair); c.px(hx + 3, hy - 1, hair)
        c.px(hx - 1, hy + 2, hair); c.px(hx + 6, hy + 2, hair)
    if hair_style == 'gray_sides':
        c.rect(hx - 1, hy + 2, 1, 4, hair); c.rect(hx + 6, hy + 2, 1, 4, hair)
        c.rect(hx + 1, hy, 4, 1, cloth2)
    if hat == 'cap_side':
        c.rect(hx - 1, hy, 8, 2, hatc)
        c.rect(hx - 1, hy + 2, 3, 1, darkc)
        c.px(hx + 1, hy + 1, white)
    elif hat == 'cap_front':
        c.rect(hx - 1, hy, 8, 2, hatc)
        c.rect(hx - 1, hy + 2, 8, 1, darkc)
        c.px(hx + 2, hy + 1, white)
    fy = hy + (3 if hat else 3)
    c.rect(hx, fy, 6, 2, skin)
    if direction == 'S':
        c.px(hx + 1, fy + 1, darkc); c.px(hx + 4, fy + 1, darkc)
    elif direction == 'N':
        c.rect(hx, fy, 6, 2, hair)
        if hat == 'cap_side' or hat == 'cap_front':
            c.rect(hx - 1, hy, 8, 4, hatc)
    else:
        c.px(hx + (3 if direction == 'E' else 2), fy + 1, darkc)
    by = fy + 3
    body_h = 4
    c.rect(hx - 1, by, 8, 1, cloth2)
    c.rect(hx - 1, by + 1, 8, body_h - 1, cloth)
    swing = (1 if frame == 1 else -1) if frame else 0
    c.rect(hx - 1, by + 1 + swing, 1, 3, cloth)
    c.rect(hx + 6, by + 1 - swing, 1, 3, cloth)
    if opts.get('badge'):
        c.px(hx + 1, by + 2, accent)
    if outfit == 'dress':
        c.rect(hx - 2, by + body_h, 10, 2, cloth)
        legs_y = by + body_h + 2
        if direction in 'SN' or True:
            c.rect(hx, legs_y, 2, 2, cloth2); c.rect(hx + 4, legs_y, 2, 2, cloth2)
        return c
    if outfit == 'coat':
        c.rect(hx - 1, by + body_h, 8, 2, cloth)
        c.rect(hx + 2, by + body_h, 1, 2, cloth2)
        legs_y = by + body_h + 2
    else:
        legs_y = by + body_h
    lx = hx
    if direction in ('S', 'N'):
        if frame == 0:
            c.rect(lx, legs_y, 2, 3, cloth2); c.rect(lx + 4, legs_y, 2, 3, cloth2)
        elif frame == 1:
            c.rect(lx - 1, legs_y, 2, 2, cloth2); c.rect(lx + 5, legs_y + 1, 2, 2, cloth2)
        else:
            c.rect(lx + 1, legs_y + 1, 2, 2, cloth2); c.rect(lx + 4, legs_y, 2, 2, cloth2)
    else:
        if frame == 0:
            c.rect(lx + 1, legs_y, 3, 3, cloth2)
        elif frame == 1:
            c.rect(lx, legs_y, 3, 2, cloth2); c.px(lx + 3, legs_y + 1, cloth2)
        else:
            c.rect(lx + 2, legs_y, 3, 2, cloth2); c.px(lx + 1, legs_y + 1, cloth2)
    return c

def flip_x(c):
    f = Canvas(c.w, c.h, c.palette, fill=-1)
    f.g = [row[::-1] for row in c.g]
    return f

CHARACTERS = {
    'player':      {'hat': 'cap_side', 'hair': 'short', 'outfit': 'shorts'},
    'rival':       {'hair': 'spiky', 'outfit': 'shorts'},
    'mother':      {'hair': 'bun', 'outfit': 'dress'},
    'oak':         {'hair': 'gray_sides', 'outfit': 'coat', 'badge': True},
    'nurse':       {'hair': 'bun', 'outfit': 'dress'},
    'mart_clerk':  {'hair': 'short', 'outfit': 'shorts'},
    'gym_guide':   {'hair': 'short', 'outfit': 'coat', 'badge': True},
    'youngster':   {'hat': 'cap_side', 'outfit': 'shorts'},
    'lass':        {'hair': 'long', 'outfit': 'dress'},
    'bug_catcher': {'hat': 'cap_side', 'outfit': 'shorts'},
    'fisher':      {'hair': 'short', 'outfit': 'shorts'},
    'hiker':       {'hair': 'short', 'outfit': 'coat'},
    'rocker':      {'hair': 'spiky', 'outfit': 'shorts'},
    'psychic':     {'hair': 'short', 'outfit': 'coat'},
    'gentleman':   {'hat': 'cap_front', 'outfit': 'coat'},
    'officer':     {'hat': 'cap_front', 'outfit': 'coat', 'badge': True},
    'guard':       {'hair': 'gray_sides', 'outfit': 'suit' if False else 'coat'},
    'girl_twin':   {'hair': 'long', 'outfit': 'dress'},
    'gym_leader_brock':   {'hair': 'short', 'outfit': 'shorts'},
    'gym_leader_misty':   {'hair': 'long', 'outfit': 'dress'},
    'gym_leader_surge':   {'hair': 'short', 'outfit': 'shorts'},
    'gym_leader_erika':   {'hair': 'long', 'outfit': 'dress'},
    'gym_leader_koga':    {'hat': 'cap_side', 'outfit': 'coat'},
    'gym_leader_sabrina': {'hair': 'long', 'outfit': 'dress'},
    'gym_leader_blaine':  {'hair': 'gray_sides', 'outfit': 'coat'},
    'gym_leader_giovanni': {'hat': 'cap_front', 'outfit': 'coat', 'badge': True},
    'elite_lorelei':      {'hair': 'long', 'outfit': 'dress'},
    'elite_bruno':        {'hair': 'short', 'outfit': 'shorts'},
    'elite_agatha':       {'hair': 'bun', 'outfit': 'dress'},
    'elite_lance':        {'hair': 'spiky', 'outfit': 'coat'},
}

def build(outroot):
    d = os.path.join(outroot, 'assets', 'gfx', 'overworld')
    os.makedirs(d, exist_ok=True)
    for name, opts in CHARACTERS.items():
        pal = char_palette(name)
        frames = {}
        for direction in 'NESW':
            for frame in (0, 1, 2):
                c = draw_overworld(opts, direction, frame, pal)
                key = '%s_%d' % (direction, frame)
                frames[key] = c
        # sheet: rows = directions NESW, cols = frames 0..2
        W, H = 16, 16
        sheet = Canvas(16 * 3, 16 * 4, pal, fill=-1)
        for r, dirc in enumerate('NESW'):
            for col, f in enumerate((0, 1, 2)):
                c = frames['%s_%d' % (dirc, f)]
                for j in range(H):
                    for i in range(W):
                        v = c.g[j][i]
                        sheet.g[r * H + j][col * W + i] = v
        sheet.save(os.path.join(d, name + '.png'))
        # also individual frames for the engine
        fdir = os.path.join(d, name)
        os.makedirs(fdir, exist_ok=True)
        for k, c in frames.items():
            # canonical: right-facing = flipped left-facing
            src = c
            if k[0] == 'E':
                w = draw_overworld(opts, 'W', int(k[-1]), pal)
                src = flip_x(w)
            src.save(os.path.join(fdir, k + '.png'))
    print('overworld:', len(CHARACTERS), 'characters x 4 dirs x 3 frames')

if __name__ == '__main__':
    import sys
    build(sys.argv[1] if len(sys.argv) > 1 else 'out')
