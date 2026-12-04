"""Contact sheets (montages) + asset validation per doc 9.1 naming contract."""
import os, json, struct, zlib
from gfxlib import Canvas, save_png
from gen_tiles import GB

def load_indexed(path):
    data = open(path, 'rb').read()
    assert data[:8] == b'\x89PNG\r\n\x1a\n', path
    pos = 8; w = h = None; depth = ctype = None; idat = b''; plte = None; trns = None
    while pos < len(data):
        ln, = struct.unpack('>I', data[pos:pos+4])
        tag = data[pos+4:pos+8]
        body = data[pos+8:pos+8+ln]
        if tag == b'IHDR':
            w, h, depth, ctype = struct.unpack('>IIBB', body[:10])
        elif tag == b'IDAT':
            idat += body
        elif tag == b'PLTE':
            plte = [(body[i], body[i+1], body[i+2]) for i in range(0, len(body), 3)]
        elif tag == b'tRNS':
            trns = body
        pos += 12 + ln
    raw = zlib.decompress(idat)
    rows = []
    stride = w
    for j in range(h):
        base = j * (w + 1) + 1
        rows.append(list(raw[base:base+w]))
    return w, h, depth, ctype, plte, trns, rows

def rgb_rows(plte, trns, rows):
    def cv(v):
        r, g, b = plte[v]
        if trns and v == 0: return (0, 0, 0, 0)
        return (r, g, b, 255)
    return [[cv(v) for v in row] for row in rows]

def montage(paths, cols, tile_w, tile_h, out, scale=1):
    n = len(paths)
    rows = (n + cols - 1) // cols
    canvas = [[(0, 0, 0, 0)] * (cols * tile_w * scale) for _ in range(rows * tile_h * scale)]
    def put(px, x, y):
        if 0 <= y < len(canvas) and 0 <= x < len(canvas[0]) and px[3]:
            canvas[y][x] = px
    for idx, p in enumerate(paths):
        w, h, depth, ctype, plte, trns, rows = load_indexed(p)
        rgb = rgb_rows(plte, trns, rows)
        ox = (idx % cols) * tile_w * scale
        oy = (idx // cols) * tile_h * scale
        for j in range(tile_h * scale):
            for i in range(tile_w * scale):
                sx, sy = i // scale, j // scale
                if sx < w and sy < h:
                    put(rgb[sy][sx], ox + i, oy + j)
    save_png(out, len(canvas[0]), len(canvas), canvas)

def sheet_from_dir(dirpath, cols, tw, th, out, filter_=None, scale=1):
    files = sorted(os.listdir(dirpath))
    if filter_:
        files = [f for f in files if filter_(f)]
    paths = [os.path.join(dirpath, f) for f in files]
    montage(paths, cols, tw, th, out, scale)
    return len(paths)

def validate(root):
    problems = []
    backs = sorted(os.listdir(os.path.join(root, 'assets/gfx/battle/back')))
    fronts = sorted(os.listdir(os.path.join(root, 'assets/gfx/battle/front')))
    for d in range(1, 152):
        for side in (fronts, backs):
            pass
        f = '%03d.png' % d
        if f not in fronts: problems.append('missing front ' + f)
        if f not in backs: problems.append('missing back ' + f)
    for t in os.listdir(os.path.join(root, 'assets/gfx/tilesets')):
        j = t.replace('.png', '.json')
        if not os.path.exists(os.path.join(root, 'data/tilesets', j)):
            problems.append('missing tileset json for ' + t)
    for name in os.listdir(os.path.join(root, 'assets/gfx/overworld')):
        p = os.path.join(root, 'assets/gfx/overworld', name)
        if os.path.isdir(p):
            expect = ['%s_%d.png' % (d, k) for d in ' NESW'.strip() for k in (0, 1, 2)]
            for e in expect:
                if not os.path.exists(os.path.join(p, e)):
                    problems.append('missing frame ' + name + '/' + e)
    # pixel-level checks: valid indexed PNG with <=16 colours (+transparent), correct size
    for f in ['assets/gfx/battle/front/025.png', 'assets/gfx/battle/back/151.png', 'assets/gfx/tilesets/overworld.png']:
        w, h, depth, ctype, plte, trns, rows = load_indexed(os.path.join(root, f))
        if depth != 8 or ctype != 3: problems.append(f + ' not 8-bit indexed')
        if len(plte) > 17: problems.append(f + ' palette too big')   # 16 colours + transparent idx 0
        if w != 56 and 'battle' in f: problems.append(f + ' wrong size')
    return problems

if __name__ == '__main__':
    import sys
    root = sys.argv[1] if len(sys.argv) > 1 else 'out'
    probs = validate(root)
    print('validation problems:', probs if probs else 'NONE')
    prev = os.path.join(root, 'assets', 'gfx', '_previews')
    os.makedirs(prev, exist_ok=True)
    n = sheet_from_dir(os.path.join(root, 'assets/gfx/battle/front'), 13, 56, 56,
                       os.path.join(prev, 'dex_front_contact_sheet.png'))
    print('front sheet:', n)
    sheet_from_dir(os.path.join(root, 'assets/gfx/battle/back'), 13, 56, 56,
                   os.path.join(prev, 'dex_back_contact_sheet.png'))
    sheet_from_dir(os.path.join(root, 'assets/gfx/battle/trainers'), 5, 56, 56,
                   os.path.join(prev, 'trainers_contact_sheet.png'))
    sheet_from_dir(os.path.join(root, 'assets/gfx/tilesets'), 4, 16, 16,
                   os.path.join(prev, 'tilesets_contact_sheet.png'), scale=4)
    sheet_from_dir(os.path.join(root, 'assets/gfx/overworld'), 6, 16, 48,
                   os.path.join(prev, 'overworld_contact_sheet.png'),
                   filter_=lambda f: f.endswith('.png'), scale=2)
    print('previews done')
