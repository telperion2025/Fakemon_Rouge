"""Part 2 of the species painter: accents, spec table, build."""
from gen_pokemon import (ARCH, add_ell, add_rect, add_taper, eyes, mouth, colorize, smooth, a_quad, GB, L, LG, DG, DK, species_pal)
import os, json

# --- accent painters + species spec table + build -------------------------------------

def draw_accents(c, face, back=False):
    kind = face[0]
    if back and kind in ('face', 'ballface', 'multiface', 'stalk'):
        return
    if kind == 'face':
        _, x, y = face
        eyes(c, x - 4, y - 1, x + 3)
        mouth(c, x, y + 3, 4)
    elif kind == 'gloweyes':
        _, x, y = face
        for ex in (x - 5, x + 3):
            c.px(ex, y, 4); c.px(ex + 1, y, 4); c.px(ex, y + 1, 4); c.px(ex + 1, y + 1, 4)
            c.px(ex, y - 1, 3); c.px(ex + 1, y + 2, 3)
    elif kind == 'stalk':
        _, x, y = face
        eyes(c, x - 1, y, x + 2, 1)
    elif kind == 'ballface':
        _, x, y, mode = face
        # seam + button like the classic item ball motif (generic object-mon)
        if mode == 'bolt':
            pts = [(x-1, y-10), (x-3, y-2), (x, y-3), (x+1, y-11)]
            for i in range(len(pts)-1):
                for t in range(8):
                    px = int(pts[i][0] + (pts[i+1][0]-pts[i][0]) * t/7)
                    py = int(pts[i][1] + (pts[i+1][1]-pts[i][1]) * t/7)
                    c.px(px, py, 3)
            eyes(c, x - 4, y - 2, x + 3)
        else:
            c.rect(x - 9, y - 1, 19, 2, 3)
            c.rect(x - 2, y - 2, 5, 4, 3); c.px(x, y, 4)
            eyes(c, x - 4, y - 6, x + 3, 1)
    elif kind == 'multiface':
        _, faces = face
        for (fx, fy, fr) in faces:
            eyes(c, fx - 2, fy - 2, fx + 2, 1)

# species spec: dex -> (archetype, scale s, feature tokens tuple)
SPEC = {
1:('plant',0.7,('bulb','leaves')), 2:('plant',0.9,('bud','leaves')), 3:('plant',1.2,('flower','leaves')),
4:('biped',0.75,('tail_flame',)), 5:('biped',0.9,('tail_flame','horn')), 6:('biped',1.15,('tail_flame','wings_l')),
7:('biped',0.7,('shell','tail')), 8:('biped',0.85,('ears_p','shell','tail')), 9:('biped',1.1,('shell','crest')),
10:('worm',0.7,('antenna',)), 11:('blob',0.8,()), 12:('bug',1.0,('wings_l',)),
13:('worm',0.7,('antenna',)), 14:('blob',0.8,()), 15:('bug',1.0,('wings_l','pincers')),
16:('bird',0.7,()), 17:('bird',0.85,('crest',)), 18:('bird',1.1,('crest','plume3')),
19:('quad',0.7,()), 20:('quad',0.9,()),
21:('bird',0.7,('wings_l',)), 22:('bird',0.95,('wings_l','plume3')),
23:('serpent',0.8,()), 24:('serpent',1.1,('hood',)),
25:('quad',0.65,('ears_L','tail_puff')), 26:('quad',0.9,('ears_L','tail_puff')),
27:('quad',0.65,('plates',)), 28:('quad',0.75,('spikeback',)),
29:('quad',0.65,('ears_L','horn')), 30:('quad',0.85,('ears_L','horn')),
31:('quad',1.0,('ears_L','horn','plates')), 32:('quad',0.65,('ears_L','horn')),
33:('quad',0.85,('ears_L','horn')), 34:('quad',1.0,('ears_L','horn','spikeback')),
35:('blob',0.7,()), 36:('blob',0.9,()),
37:('quad',0.7,('tail_puff',)), 38:('quad',0.95,('mane','tail_puff')),
39:('blob',0.7,('ears_L','curl')), 40:('blob',0.9,('ears_L','curl')),
41:('bat',0.7,()), 42:('bat',1.0,('fangs',)),
43:('blob',0.7,('leaves',)), 44:('blob',0.85,('flower',)), 45:('blob',1.05,('flower',)),
46:('bug',0.7,()), 47:('bug',0.9,('mushroom',)), 48:('bug',0.75,()),
49:('bug',0.95,('wings_l',)),
50:('worm',0.6,()), 51:('multi3',0.7,()),
52:('quad',0.7,('tail_puff',)), 53:('quad',0.95,('tail_puff',)),
54:('biped',0.75,()), 55:('biped',0.95,('crest',)),
56:('biped',0.7,()), 57:('biped',0.9,('crest',)),
58:('quad',0.75,()), 59:('quad',1.05,('mane',)),
60:('blob',0.7,('curl',)), 61:('blob',0.85,('curl',)), 62:('blob',1.0,('curl',)),
63:('biped',0.7,('ears_p',)), 64:('biped',0.9,('ears_p','tail')), 65:('biped',1.0,('ears_p',)),
66:('biped',0.7,()), 67:('biped',0.9,()), 68:('biped',1.05,()),
69:('plant',0.7,('leaves',)), 70:('plant',0.85,('leaves',)), 71:('plant',1.05,('leaves',)),
72:('blob',0.6,()), 73:('blob',0.85,()),
74:('rock',0.8,('arms','face')), 75:('rock',1.0,('arms',)), 76:('rock',1.1,()),
77:('horse',0.85,('tail_flame',)), 78:('horse',1.1,('tail_flame','horn')),
79:('quad',0.85,()), 80:('quad',1.0,('shell',)),
81:('ball',0.7,('bolt',)), 82:('multi3',0.7,('bolt',)),
83:('bird',0.75,('crest',)), 84:('bird',0.9,()), 85:('bird',1.05,('plume3',)),
86:('aqua',0.85,('ears_p',)), 87:('aqua',1.05,('fin','horn')),
88:('blob',0.8,()), 89:('blob',1.05,()),
90:('egg',0.7,('spikes_shell',)), 91:('egg',0.95,('spikes_shell','horn')),
92:('ghost',0.9,()), 93:('ghost',1.0,()), 94:('ghost',1.1,('spikeback',)),
95:('serpent',1.2,('horn','plates')),
96:('biped',0.8,('ears_L',)), 97:('biped',0.95,('ears_L',)),
98:('crab',0.75,()), 99:('crab',1.0,()),
100:('ball',0.8,()), 101:('ball',1.0,()), 102:('egg',0.8,()), 103:('plant',1.1,('leaves',)),
104:('quad',0.7,()), 105:('quad',0.9,('crest',)),
106:('biped',0.9,()), 107:('biped',0.9,()), 108:('quad',0.9,('tail_long','tongue')),
109:('ball',0.8,('spikes',)), 110:('multi3',0.95,()),
111:('quad',0.95,('horn','plates')), 112:('biped',1.05,('horn','plates')),
113:('blob',0.9,('pouch',)), 114:('blob',0.85,('vine',)),
115:('quad',1.05,('pouch','ears_p')),
116:('fish',0.6,('fin',)), 117:('fish',0.8,('fin',)), 118:('fish',0.75,()), 119:('fish',0.95,('horn',)),
120:('star',0.8,()), 121:('star',1.0,()),
122:('biped',0.8,()), 123:('bug',1.0,('wings_l','pincers')),
124:('biped',0.8,('hair_r',)), 125:('biped',0.95,('horns_bull',)), 126:('biped',0.95,('crest',)),
127:('bug',0.95,('pincers',)), 128:('quad',1.05,('horn2',)),
129:('fish',0.8,()), 130:('serpent',1.3,('horn',)),
131:('aqua',1.15,('shell','fin')),
132:('blob',0.7,()), 133:('quad',0.7,('ears_L','tail_puff')),
134:('quad',0.9,('fin','tail_fin')), 135:('quad',0.9,('spikeback',)), 136:('quad',0.9,('tail_flame','mane')),
137:('bird',0.85,()),
138:('aqua',0.6,('tentacle',)), 139:('aqua',0.8,('tentacle','spikeback')),
140:('egg',0.6,()), 141:('biped',0.95,('wings_l','pincers')),
142:('bird',1.1,('wings_l','horn2','fangs')),
143:('blob',1.3,()), 144:('bird',1.1,('crest','wings_l')), 145:('bird',1.1,('crest','wings_l')),
146:('bird',1.1,('crest','wings_l','tail_flame')),
147:('serpent',0.7,()), 148:('serpent',0.95,('horn',)), 149:('biped',1.2,('wings_l','horn2')),
150:('biped',1.05,('tail',)), 151:('blob',0.7,('earsp_',)),
}

def draw_species(dex, back=False, pal=None):
    arch, s, feats = SPEC[dex]
    fn = ARCH[arch]
    mask, head, face = fn(s, set(feats), back)
    if pal is None:
        pal = species_pal(dex)
    c, allm = colorize(smooth(mask), pal)
    draw_accents(c, face, back)
    if not back:
        # simple ground shadow
        minx = min(x for x, y in allm); maxx = max(x for x, y in allm)
        maxy = max(y for x, y in allm)
        for x in range(minx, maxx + 1):
            if x % 2 == 0:
                c.px(x, min(55, maxy + 2), 2)
    else:
        # back sprites: flip horizontally (creature seen from behind)
        c.g = [row[::-1] for row in c.g]
    return c

def build(outroot):
    for side in ('front', 'back'):
        d = os.path.join(outroot, 'assets', 'gfx', 'battle', side)
        os.makedirs(d, exist_ok=True)
    missing = []
    for dex in range(1, 152):
        if dex not in SPEC:
            missing.append(dex); continue
        draw_species(dex, False).save(os.path.join(outroot, 'assets', 'gfx', 'battle', 'front', '%03d.png' % dex))
        draw_species(dex, True).save(os.path.join(outroot, 'assets', 'gfx', 'battle', 'back', '%03d.png' % dex))
    print('sprites: front+back for', len(SPEC), 'species; missing:', missing)
    json.dump({str(k): {'arch': v[0], 'scale': v[1], 'features': list(v[2])} for k, v in SPEC.items()},
              open(os.path.join(outroot, 'data', 'species_spec.json'), 'w'), indent=1)

def build_data(outroot):
    os.makedirs(os.path.join(outroot, 'data'), exist_ok=True)

if __name__ == '__main__':
    import sys
    root = sys.argv[1] if len(sys.argv) > 1 else 'out'
    import os
    os.makedirs(os.path.join(root, 'data'), exist_ok=True)
    build(root)
