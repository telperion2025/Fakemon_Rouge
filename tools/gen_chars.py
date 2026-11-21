"""Overworld (16x16) and battle (56x56) trainer character sprites, GB 4-shade,
hand-authored procedural pixel art (original drawings in the classic style)."""
import os, json
from gfxlib import Canvas, to_ascii
from gen_tiles import GB, L, LG, DG, DK

def draw_overworld(opts, direction, frame):
    """16x16 Canvas; direction in NESW; frame 0=stand, 1/2=walk."""
    c = Canvas(16, 16, GB, fill=-1)
    skin, cloth, cloth2, hair = L, LG, DG, DK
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
        c.rect(hx + 1, hy, 4, 1, DG)
    if hat == 'cap_side':
        c.rect(hx - 1, hy, 8, 2, DK)
        c.rect(hx - 1, hy + 2, 3, 1, DK)
        c.px(hx + 1, hy + 1, DG)
    elif hat == 'cap_front':
        c.rect(hx - 1, hy, 8, 2, DK)
        c.rect(hx - 1, hy + 2, 8, 1, DK)
        c.px(hx + 2, hy + 1, DG)
    fy = hy + (3 if hat else 3)
    c.rect(hx, fy, 6, 2, skin)
    if direction == 'S':
        c.px(hx + 1, fy + 1, DK); c.px(hx + 4, fy + 1, DK)
    elif direction == 'N':
        c.rect(hx, fy, 6, 2, hair)
        if hat == 'cap_side' or hat == 'cap_front':
            c.rect(hx - 1, hy, 8, 4, DK)
    else:
        c.px(hx + (3 if direction == 'E' else 2), fy + 1, DK)
    by = fy + 3
    body_h = 4
    c.rect(hx - 1, by, 8, 1, cloth2)
    c.rect(hx - 1, by + 1, 8, body_h - 1, cloth)
    swing = (1 if frame == 1 else -1) if frame else 0
    c.rect(hx - 1, by + 1 + swing, 1, 3, cloth)
    c.rect(hx + 6, by + 1 - swing, 1, 3, cloth)
    if opts.get('badge'):
        c.px(hx + 1, by + 2, DK)
    if outfit == 'dress':
        c.rect(hx - 2, by + body_h, 10, 2, cloth)
        legs_y = by + body_h + 2
        if direction in 'SN' or True:
            c.rect(hx, legs_y, 2, 2, DG); c.rect(hx + 4, legs_y, 2, 2, DG)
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
            c.rect(lx, legs_y, 2, 3, DG); c.rect(lx + 4, legs_y, 2, 3, DG)
        elif frame == 1:
            c.rect(lx - 1, legs_y, 2, 2, DG); c.rect(lx + 5, legs_y + 1, 2, 2, DG)
        else:
            c.rect(lx + 1, legs_y + 1, 2, 2, DG); c.rect(lx + 4, legs_y, 2, 2, DG)
    else:
        if frame == 0:
            c.rect(lx + 1, legs_y, 3, 3, DG)
        elif frame == 1:
            c.rect(lx, legs_y, 3, 2, DG); c.px(lx + 3, legs_y + 1, DG)
        else:
            c.rect(lx + 2, legs_y, 3, 2, DG); c.px(lx + 1, legs_y + 1, DG)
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
        frames = {}
        for direction in 'NESW':
            for frame in (0, 1, 2):
                c = draw_overworld(opts, direction, frame)
                key = '%s_%d' % (direction, frame)
                frames[key] = c
        # sheet: rows = directions NESW, cols = frames 0..2
        rows = [(c for c in [])]
        keys = [(dirc, f) for dirc in 'NESW' for f in (0, 1, 2)]
        W, H = 16, 16
        sheet = Canvas(16 * 3, 16 * 4, GB, fill=-1)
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
                w = draw_overworld(opts, 'W', int(k[-1]))
                src = flip_x(w)
            src.save(os.path.join(fdir, k + '.png'))
    print('overworld:', len(CHARACTERS), 'characters x 4 dirs x 3 frames')

if __name__ == '__main__':
    import sys
    build(sys.argv[1] if len(sys.argv) > 1 else 'out')
