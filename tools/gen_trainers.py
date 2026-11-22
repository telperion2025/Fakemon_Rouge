"""56x56 trainer battle sprites (player, rival, gym leaders, Elite Four, Oak),
derived look from the overworld character set, drawn at battle scale."""
import os
from gfxlib import Canvas, to_ascii
from gen_tiles import GB, L, LG, DG, DK

def draw_trainer(opts, back=False):
    c = Canvas(56, 56, GB, fill=-1)
    skin, cloth, cloth2, hair = L, LG, DG, DK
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
        c.rect(cx - hw - 1, hy, hw * 2 + 2, 3, DK)
        c.rect(cx - hw - 2, hy + 3, hw * 2 + 4, 2, DK)
        c.rect(cx - 3, hy + 1, 6, 1, DG)
    fy = hy + 5
    c.rect(cx - 8, fy, 16, 6, skin)
    if not back:
        c.rect(cx - 5, fy + 2, 2, 2, DK); c.rect(cx + 3, fy + 2, 2, 2, DK)
        c.px(cx - 5, fy + 2, L); c.px(cx + 3, fy + 2, L)
        if opts.get('mask'):
            c.rect(cx - 8, fy, 16, 3, DK)
        c.px(cx - 1, fy + 5, DK); c.px(cx, fy + 5, DK)
    else:
        c.rect(cx - 8, fy, 16, 6, hair)
        if hat: c.rect(cx - hw - 2, hy, hw * 2 + 4, 8, DK)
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
        c.rect(cx - 8, by + 6, 16, 5, DG)       # tank shading
    # arms
    for dx in (-1, 1):
        ax = cx + dx * 13
        c.rect(ax, by + 3, 3, 9, cloth)
        c.rect(ax, by + 12, 3, 3, skin)         # hands
    # legs + shoes
    ly = by + 16
    if outfit != 'dress':
        c.rect(cx - 9, ly, 7, 12, DG); c.rect(cx + 2, ly, 7, 12, DG)
        c.rect(cx - 10, ly + 12, 9, 3, DK); c.rect(cx + 2, ly + 12, 9, 3, DK)
    else:
        c.rect(cx - 4, ly + 4, 3, 6, skin); c.rect(cx + 2, ly + 4, 3, 6, skin)
        c.rect(cx - 5, ly + 10, 4, 2, DK); c.rect(cx + 2, ly + 10, 4, 2, DK)
    # pose accents
    if opts.get('belt'):
        c.rect(cx - 11, by + 9, 22, 2, DK); c.px(cx, by + 9, L)
    if opts.get('pokeball'):
        c.px(cx + 7, by + 13, DK); c.px(cx + 8, by + 13, DK); c.px(cx + 7, by + 14, L); c.px(cx + 8, by + 14, DK)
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
        draw_trainer(opts, False).save(os.path.join(d, fname + '.png'))
        draw_trainer(opts, True).save(os.path.join(d, fname + '_back.png'))
    print('trainer battle sprites:', len(TRAINERS) * 2)

if __name__ == '__main__':
    import sys
    build(sys.argv[1] if len(sys.argv) > 1 else 'out')
