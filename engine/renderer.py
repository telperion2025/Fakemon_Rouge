"""Renderer: 160x144 internal buffer (original GB resolution), nearest-neighbour
scale to the window (doc 2.2), camera, palette + palette swap option.
Palettes now carry 16 UI colors (Amiga-1200-grade): slots 0..3 keep the classic
4-shade roles (0=lightest bg, 3=darkest ink) so all existing code/tests are
unchanged; 4=bevel highlight, 5=bevel shadow, 6/7/8=HP green/yellow/red, 9..15=
spare themed accents."""
import pygame
from engine.font import glyph, GLYPH_W, GLYPH_H, ADVANCE

VW, VH = 160, 144   # Game Boy LCD resolution
TILE = 16

# classic GB green-grey palette (lightest -> darkest) + extended UI slots
PALETTES = {
    'classic': [(0xE8, 0xF8, 0xD8), (0x88, 0xC0, 0x70), (0x34, 0x68, 0x56), (0x08, 0x18, 0x20),
                (0xC8, 0xE8, 0xA8), (0x1C, 0x38, 0x28),          # 4 bevel-hi, 5 bevel-lo
                (0x38, 0xC8, 0x38), (0xE8, 0xD0, 0x38), (0xE8, 0x38, 0x28),  # 6/7/8 HP
                (0x38, 0x98, 0xE8), (0xF8, 0xF8, 0xF8), (0xA8, 0xA8, 0xA8),
                (0xF8, 0xA0, 0x38), (0xB8, 0x68, 0xE8), (0x58, 0xC8, 0xC8), (0x00, 0x00, 0x00)],
    'red':     [(0xF8, 0xE8, 0xE0), (0xE8, 0x98, 0x78), (0xB0, 0x50, 0x38), (0x38, 0x10, 0x18),
                (0xF8, 0xC8, 0xB0), (0x70, 0x18, 0x18),
                (0x48, 0xC8, 0x48), (0xE8, 0xD0, 0x38), (0xD8, 0x28, 0x28),
                (0x48, 0x78, 0xE8), (0xF8, 0xF8, 0xF8), (0xA8, 0x98, 0x98),
                (0xF8, 0xA0, 0x38), (0xC8, 0x68, 0xE8), (0x58, 0xC8, 0xC8), (0x10, 0x08, 0x08)],
    'blue':    [(0xE8, 0xF0, 0xF8), (0x78, 0xA8, 0xE8), (0x38, 0x58, 0xB0), (0x10, 0x18, 0x38),
                (0xB8, 0xD8, 0xF8), (0x18, 0x28, 0x48),
                (0x38, 0xC8, 0x38), (0xE8, 0xD0, 0x38), (0xE8, 0x38, 0x28),
                (0x28, 0x68, 0xD8), (0xF8, 0xF8, 0xF8), (0x98, 0x98, 0xB8),
                (0xF8, 0xA0, 0x38), (0xA8, 0x68, 0xE8), (0x48, 0xC8, 0xD8), (0x08, 0x08, 0x10)],
}

class Renderer:
    def __init__(self, scale=3, fullscreen=False, palette='classic'):
        self.scale = scale
        self.buffer = pygame.Surface((VW, VH))
        flags = pygame.SCALED | (pygame.FULLSCREEN if fullscreen else 0)
        self.screen = pygame.display.set_mode((VW * scale, VH * scale), flags)
        pygame.display.set_caption('FakeMon Rouge')
        self.set_palette(palette)
        self.cam_x = 0
        self.cam_y = 0

    def set_palette(self, name):
        self.palette = PALETTES.get(name, PALETTES['classic'])
        self.colors = [pygame.Color(*c) for c in self.palette]

    def clear(self, idx=0):
        self.buffer.fill(self.colors[idx])

    def blit(self, surf, x, y, src_rect=None):
        self.buffer.blit(surf, (x - self.cam_x, y - self.cam_y), src_rect)

    def rect(self, x, y, w, h, idx, fill=True):
        r = pygame.Rect(x - self.cam_x, y - self.cam_y, w, h)
        if fill:
            self.buffer.fill(self.colors[idx], r)
        else:
            pygame.draw.rect(self.buffer, self.colors[idx], r, 1)

    def rect_rgb(self, x, y, w, h, rgba, fill=True):
        """rect() with an explicit RGBA color (for effects like cave darkness)."""
        r = pygame.Rect(x - self.cam_x, y - self.cam_y, w, h)
        c = pygame.Color(*rgba)
        if fill:
            self.buffer.fill(c, r)
        else:
            pygame.draw.rect(self.buffer, c, r, 1)

    def box(self, x, y, w, h, fill=0, border=3):
        """Amiga-style beveled window: fill, dark outer border, then an inner
        bevel (slot 4 light on top/left, slot 5 dark on bottom/right)."""
        self.rect(x, y, w, h, fill)
        self.rect(x, y, w, h, border, fill=False)
        if w > 2 and h > 2:
            self.rect(x + 1, y + 1, w - 2, 1, 4)
            self.rect(x + 1, y + 1, 1, h - 2, 4)
            self.rect(x + 1, y + h - 2, w - 2, 1, 5)
            self.rect(x + w - 2, y + 1, 1, h - 2, 5)

    def px(self, x, y, idx):
        sx, sy = int(x) - self.cam_x, int(y) - self.cam_y
        if 0 <= sx < VW and 0 <= sy < VH:
            self.buffer.set_at((sx, sy), self.colors[idx])

    def draw_text(self, x, y, s, idx=3, scale=1):
        """Draw string with the built-in 5x7 font. idx is palette index of ink.
        Clipped to the 160x144 buffer (text can never run off the screen)."""
        cx = x
        for ch in s:
            if ch == '\n':
                cx = x
                y += (GLYPH_H + 1) * scale
                continue
            g = glyph(ch)
            for j, row in enumerate(g):
                py = int(y + j * scale) - self.cam_y
                if not (0 <= py < VH):
                    continue
                for i, c in enumerate(row):
                    if c == '#':
                        px = int(cx + i * scale) - self.cam_x
                        if not (0 <= px < VW):
                            continue
                        if scale == 1:
                            self.buffer.set_at((px, py), self.colors[idx])
                        else:
                            self.buffer.fill(self.colors[idx], pygame.Rect(px, py, scale, scale))
            cx += ADVANCE * scale
        return cx

    def text_width(self, s, scale=1):
        return max(0, (len(s) * ADVANCE - 1) * scale)

    def draw_text_c(self, y, s, idx=3, scale=1):
        """Horizontally centered text."""
        return self.draw_text((VW - self.text_width(s, scale)) // 2, y, s, idx, scale)

    def present(self):
        pygame.transform.scale(self.buffer, self.screen.get_size(), self.screen)
        pygame.display.flip()
