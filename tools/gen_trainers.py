"""56x56 trainer battle sprites (player, rival, gym leaders, Elite Four, Oak),
derived look from the overworld character set, drawn at battle scale.
Amiga-grade upgrade: per-trainer 8-color palettes via gfxlib.char_pal (same slot
layout as the overworld chars); geometry unchanged."""
import os
from gfxlib import Canvas, to_ascii, char_pal
from gen_tiles import GB, L, LG, DG, DK

TRAINER_COLORS = {
    'player':      dict(skin=(0xf8,0xc8,0xa0), cloth=(0xe8,0x38,0x20), hair=(0x58,0x30,0x18), hat=(0xe8,0x38,0x20), pants=(0x30,0x50,0xc8)),
    'rival':       dict(skin=(0xf0,0xc0,0x90), cloth=(0x30,0x50,0xc8), hair=(0x20,0x20,0x20), pants=(0x38,0x38,0x40)),
    'oak':         dict(skin=(0xf0,0xc8,0xa0), cloth=(0xe8,0xe8,0xe8), hair=(0xc8,0xc8,0xc8)),
    'brock':       dict(skin=(0xf8,0xc8,0xa0), cloth=(0xa8,0x98,0x78), hair=(0x58,0x30,0x18)),
    'misty':       dict(skin=(0xf8,0xc8,0xa0), cloth=(0x58,0xb8,0xf8), hair=(0xf8,0xd0,0x38)),
    'surge':       dict(skin=(0xf8,0xc8,0xa0), cloth=(0xb8,0xb8,0x98), hair=(0xe8,0xe8,0xe8)),
    'erika':       dict(skin=(0xf8,0xc8,0xa0), cloth=(0x98,0xd8,0x58), hair=(0xe8,0x78,0x38)),
    'koga':        dict(skin=(0xf8,0xc8,0xa0), cloth=(0x48,0x30,0x38), hair=(0x18,0x10,0x18), hat=(0x58,0x30,0x48)),
    'sabrina':     dict(skin=(0xf8,0xc8,0xa0), cloth=(0xd8,0x58,0xb8), hair=(0x28,0x28,0x28)),
    'blaine':      dict(skin=(0xf8,0xc8,0xa0), cloth=(0xd8,0x68,0x38), hair=(0xc8,0xc8,0xc8)),
    'giovanni':    dict(skin=(0xf8,0xc8,0xa0), cloth=(0x38,0x38,0x38), hair=(0x18,0x18,0x18), hat=(0x28,0x28,0x28)),
    'lorelei':     dict(skin=(0xf8,0xd8,0xe8), cloth=(0x98,0xd8,0xf8), hair=(0xe8,0xf8,0xf8)),
    'bruno':       dict(skin=(0xd8,0xa0,0x70), cloth=(0xc8,0x78,0x38), hair=(0x18,0x18,0x18)),
    'agatha':      dict(skin=(0xf0,0xd0,0xd8), cloth=(0x98,0x58,0xc8), hair=(0xe8,0xe8,0xf8)),
    'lance':       dict(skin=(0xf8,0xc8,0xa0), cloth=(0x48,0x58,0xc8), hair=(0x28,0x28,0x28)),
    'youngster':   dict(skin=(0xf8,0xc8,0xa0), cloth=(0xf8,0xf8,0xf8), hair=(0x58,0x30,0x18), hat=(0xe8,0x38,0x20)),
    'lass':        dict(skin=(0xf8,0xc8,0xa0), cloth=(0xf8,0x98,0xc8), hair=(0xf8,0xd0,0x38)),
    'bug_catcher': dict(skin=(0xf8,0xc8,0xa0), cloth=(0xd8,0xc8,0x90), hair=(0x58,0x30,0x18), hat=(0x58,0xb8,0x38)),
    'rocker':      dict(skin=(0xf8,0xc8,0xa0), cloth=(0x28,0x28,0x28), hair=(0xc8,0x28,0x28), hat=(0x28,0x28,0x28)),
}

def trainer_pal(name):
    cc = TRAINER_COLORS.get(name)
    if cc is None:
        return list(GB) + [(0x10,0x20,0x10,255), (0x10,0x20,0x10,255), (255,255,255,255), (0xf8,0xd0,0x38,255)]
    return char_pal(cc['skin'], cc['cloth'], cc['hair'], cc.get('hat'), pants=cc.get('pants'))

def draw_trainer(opts, back=False, pal=None):
    """pal slots: 0=skin 1=cloth 2=cloth-dark/pants 3=hair 4=hat 5=dark 6=white 7=accent."""
    if pal is None:
        pal = list(GB) + [(0x10,0x20,0x10,255), (0x10,0x20,0x10,255), (255,255,255,255), (0xf8,0xd0,0x38,255)]
    c = Canvas(56, 56, pal, fill=-1)
    skin, cloth, cloth2, hair, hatc, darkc, white, accent = range(8)
    hat = opts.get('hat'); hair_style = opts.get('hair', 'short')
    outfit = opts.get('outfit')
    cx = 28
    # head
    hy = 8; hw = 10
    c.rect(cx - hw, hy, hw * 2, 4, hair)
    if hair_style == 'spiky':
        for i in range(-4, 5, 2):
            c.px(cx + i, hy - 1, hair); c.px(cx + i, hy + 1, hair)
    if hair_style == 'long':
        c.rect(cx - hw - 1, hy, 2, 14, hair); c.rect(cx + hw - 1, hy, 2, 14, hair)
    if hair_style == 'bun':
        c.rect(cx - 2, hy - 2, 4, 2, hair)
    if hair_style == 'gray_sides':
        c.rect(cx - hw, hy + 3, 2, 3, hair); c.rect(cx + hw - 2, hy + 3, 2, 3, hair)
    if hat:
        c.rect(cx - hw - 1, hy, hw * 2 + 2, 3, hatc)
        c.rect(cx - hw - 2, hy + 3, hw * 2 + 4, 2, darkc)
        c.rect(cx - 3, hy + 1, 6, 1, white)
    fy = hy + 5
    c.rect(cx - 8, fy, 16, 6, skin)
    if not back:
        c.rect(cx - 5, fy + 2, 2, 2, darkc); c.rect(cx + 3, fy + 2, 2, 2, darkc)
        c.px(cx - 5, fy + 2, white); c.px(cx + 3, fy + 2, white)
        if opts.get('mask'):
            c.rect(cx - 8, fy, 16, 3, darkc)
        c.px(cx - 1, fy + 5, darkc); c.px(cx, fy + 5, darkc)
    else:
        c.rect(cx - 8, fy, 16, 6, hair)
        if hat: c.rect(cx - hw - 2, hy, hw * 2 + 4, 8, hatc)
    # neck + torso
    by = fy + 7
    c.rect(cx - 12, by, 24, 2, cloth2)          # collar
    c.rect(cx - 11, by + 2, 22, 12, cloth)      # torso
    c.rect(cx - 11, by + 2, 22, 1, cloth2)
    if outfit == 'dress':
        for dy in range(6):
            c.rect(cx - 12 - dy, by + 14 + dy, 24 + dy * 2, 1, cloth)
        c.rect(cx - 2, by + 12, 4, 8, cloth2)
    if outfit == 'coat':
        c.rect(cx - 11, by + 2, 22, 14, cloth)
        c.rect(cx - 1, by + 2, 2, 14, cloth2)   # coat opening
    if outfit == 'sleeveless' or opts.get('muscle'):
        c.rect(cx - 11, by + 2, 22, 10, cloth)
        c.rect(cx - 8, by + 6, 16, 5, cloth2)   # tank shading
    # arms
    for dx in (-1, 1):
        ax = cx + dx * 13
        c.rect(ax, by + 3, 3, 9, cloth)
        c.rect(ax, by + 12, 3, 3, skin)         # hands
    # legs + shoes
    ly = by + 16
    if outfit != 'dress':
        c.rect(cx - 9, ly, 7, 12, cloth2); c.rect(cx + 2, ly, 7, 12, cloth2)
        c.rect(cx - 10, ly + 12, 9, 3, darkc); c.rect(cx + 2, ly + 12, 9, 3, darkc)
    else:
        c.rect(cx - 4, ly + 4, 3, 6, skin); c.rect(cx + 2, ly + 4, 3, 6, skin)
        c.rect(cx - 5, ly + 10, 4, 2, darkc); c.rect(cx + 2, ly + 10, 4, 2, darkc)
    # pose accents
    if opts.get('belt'):
        c.rect(cx - 11, by + 9, 22, 2, darkc); c.px(cx, by + 9, accent)
    if opts.get('pokeball'):
        c.px(cx + 7, by + 13, accent); c.px(cx + 8, by + 13, accent)
        c.px(cx + 7, by + 14, white); c.px(cx + 8, by + 14, darkc)
    return c

TRAINERS = {
    # name: (opts, filename)
    'player': ({'hat': True, 'hair': 'short', 'outfit': 'shorts', 'pokeball': True}, 'player'),
    'rival': ({'hair': 'spiky', 'outfit': 'shorts', 'pokeball': True}, 'rival'),
    'oak': ({'hair': 'gray_sides', 'outfit': 'coat', 'belt': True}, 'oak'),
    'brock': ({'hair': 'short', 'outfit': 'coat'}, 'gym_brock'),
    'misty': ({'hair': 'long', 'outfit': 'dress'}, 'gym_misty'),
    'surge': ({'hair': 'short', 'outfit': 'coat', 'belt': True}, 'gym_surge'),
    'erika': ({'hair': 'long', 'outfit': 'dress', 'pokeball': True}, 'gym_erika'),
    'koga': ({'hat': True, 'hair': 'short', 'outfit': 'coat'}, 'gym_koga'),
    'sabrina': ({'hair': 'long', 'outfit': 'dress'}, 'gym_sabrina'),
    'blaine': ({'hair': 'gray_sides', 'outfit': 'coat'}, 'gym_blaine'),
    'giovanni': ({'hat': True, 'hair': 'short', 'outfit': 'coat', 'belt': True}, 'gym_giovanni'),
    'lorelei': ({'hair': 'long', 'outfit': 'coat', 'pokeball': True}, 'elite_lorelei'),
    'bruno': ({'hair': 'short', 'outfit': 'sleeveless', 'muscle': True, 'belt': True}, 'elite_bruno'),
    'agatha': ({'hair': 'bun', 'outfit': 'dress'}, 'elite_agatha'),
    'lance': ({'hair': 'spiky', 'outfit': 'coat', 'belt': True}, 'elite_lance'),
    # generic trainer classes (used by route trainers in data/trainers.json)
    'youngster': ({'hair': 'short', 'outfit': 'shorts'}, 'youngster'),
    'lass': ({'hair': 'long', 'outfit': 'dress'}, 'lass'),
    'bug_catcher': ({'hat': True, 'hair': 'short', 'outfit': 'shorts'}, 'bug_catcher'),
    'rocker': ({'hat': True, 'hair': 'spiky', 'outfit': 'sleeveless'}, 'rocker'),
}

def build(outroot):
    d = os.path.join(outroot, 'assets', 'gfx', 'battle', 'trainers')
    os.makedirs(d, exist_ok=True)
    for name, (opts, fname) in TRAINERS.items():
        pal = trainer_pal(name)
        draw_trainer(opts, False, pal).save(os.path.join(d, fname + '.png'))
        draw_trainer(opts, True, pal).save(os.path.join(d, fname + '_back.png'))
    print('trainer battle sprites:', len(TRAINERS) * 2)

if __name__ == '__main__':
    import sys
    build(sys.argv[1] if len(sys.argv) > 1 else 'out')
