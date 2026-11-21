"""Minimal indexed/RGBA PNG writer + pixel canvas helpers (stdlib only)."""
import zlib, struct

def save_png(path, width, height, pixels):
    """pixels: list of rows, each row list of (r,g,b,a) tuples."""
    raw = b''.join(b'\x00' + b''.join(struct.pack('4B', *px) for px in row) for row in pixels)
    def chunk(tag, data):
        c = tag + data
        return struct.pack('>I', len(data)) + c + struct.pack('>I', zlib.crc32(c) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(raw, 9))
    png += chunk(b'IEND', b'')
    open(path, 'wb').write(png)

def save_png_indexed(path, width, height, indices, palette):
    """indices: rows of palette-indices; palette: list of RGBA tuples (index 0 may be used as transparent)."""
    raw = b''.join(b'\x00' + bytes(row) for row in indices)
    pal = b''.join(struct.pack('4B', *c) for c in palette)
    trns = b''
    if palette and palette[0][3] == 0:
        trns = b'\x00'
    def chunk(tag, data):
        c = tag + data
        return struct.pack('>I', len(data)) + c + struct.pack('>I', zlib.crc32(c) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 3, 0, 0, 0))
    png += chunk(b'PLTE', b''.join(struct.pack('3B', *c[:3]) for c in palette))
    if trns:
        png += chunk(b'tRNS', trns)
    png += chunk(b'IDAT', zlib.compress(raw, 9))
    png += chunk(b'IEND', b'')
    open(path, 'wb').write(png)

class Canvas:
    """Grid of palette indices with -1 = transparent. Palette: list of RGBA."""
    def __init__(self, w, h, palette, fill=-1):
        self.w, self.h, self.palette = w, h, palette
        self.g = [[fill] * w for _ in range(h)]
    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.g[y][x] = c
    def rect(self, x, y, w, h, c):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.px(i, j, c)
    def copy_from(self, other, dx, dy, transparent=-1):
        for j in range(other.h):
            for i in range(other.w):
                v = other.g[j][i]
                if v != transparent:
                    self.px(dx + i, dy + j, v)
    def outline(self, c, diag=False, bg=-1):
        """Add 1px outline around non-transparent pixels (in-place)."""
        add = []
        for j in range(self.h):
            for i in range(self.w):
                if self.g[j][i] == bg:
                    for a, b in ((0,1),(0,-1),(1,0),(-1,0)) + (((1,1),(1,-1),(-1,1),(-1,-1)) if diag else ()):
                        y, x = j+b, i+a
                        if 0 <= y < self.h and 0 <= x < self.w and self.g[y][x] != bg and self.g[y][x] != c:
                            add.append((i, j)); break
        for i, j in add: self.g[j][i] = c
    def flip_x(self):
        return [row[::-1] for row in self.g]
    def save(self, path, indexed=True):
        palette = [(0, 0, 0, 0)] + list(self.palette)  # index 0 = transparent
        rows = [[(v + 1) if v >= 0 else 0 for v in row] for row in self.g]
        if indexed:
            save_png_indexed(path, self.w, self.h, rows, palette)
        else:
            rows = [[palette[v] for v in row] for row in rows]
            save_png(path, self.w, self.h, rows)
    def to_rows_rgba(self):
        return [[(0,0,0,0) if v < 0 else self.palette[v] for v in row] for row in self.g]

def canvas_from(rows, palette):
    c = Canvas(len(rows[0]), len(rows), palette, fill=-1)
    c.g = [row[:] for row in rows]
    return c

def sprite_from_ascii(art, palette, mapping, outline=None):
    """art: list of strings; mapping: char->palette index (-1 default for '.')."""
    h, w = len(art), max(len(r) for r in art)
    c = Canvas(w, h, [(-1,-1,-1,0)] if False else list(palette), fill=-1)
    for j, row in enumerate(art):
        for i, ch in enumerate(row):
            c.g[j][i] = mapping.get(ch, -1)
    if outline is not None:
        c.outline(outline)
    return c

def to_ascii(c):
    chars = 'LMDK#%*+='
    # L=0 M=1 D=2 K=3 (GB shades)
    out = []
    for row in c.g:
        line = ''
        for v in row:
            line += '.' if v < 0 else chars[v % len(chars)]
        out.append(line)
    return '\n'.join(out)
