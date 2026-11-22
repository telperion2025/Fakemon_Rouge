"""Spritesheet loading + frame indexing (design doc 2.1). Indexed PNGs are
converted once to RGBA surfaces; frames are addressed by grid."""
import os
import pygame

_cache = {}

def load_image(path):
    if path not in _cache:
        img = pygame.image.load(path)
        img = img.convert_alpha() if pygame.display.get_surface() else img
        _cache[path] = img
    return _cache[path]

class Sheet:
    """A grid of equal-size frames cut from one image."""
    def __init__(self, path, fw, fh):
        self.img = load_image(path)
        self.fw, self.fh = fw, fh
        self.cols = self.img.get_width() // fw
        self.rows = self.img.get_height() // fh

    def frame(self, col, row):
        r = pygame.Rect(col * self.fw, row * self.fh, self.fw, self.fh)
        return self.img.subsurface(r).copy()

    def frames_row(self, row):
        return [self.frame(c, row) for c in range(self.cols)]

class OverworldChar:
    """gfx/overworld/{name}/{DIR}_{frame}.png individual frames (validator contract)."""
    DIRS = ('N', 'E', 'S', 'W')
    def __init__(self, data, name):
        base = data.gfx('overworld', name)
        self.frames = {}
        for d in self.DIRS:
            for f in (0, 1, 2):
                self.frames[(d, f)] = load_image(os.path.join(base, f'{d}_{f}.png'))

    def frame(self, direction, step):
        return self.frames[(direction, step)]

def battle_sprite(data, dex, back=False):
    side = 'back' if back else 'front'
    return load_image(data.gfx('battle', side, f'{dex:03d}.png'))

def trainer_sprite(data, name, back=False):
    suffix = '_back' if back else ''
    path = data.gfx('battle', 'trainers', name + suffix + '.png')
    if not os.path.exists(path):
        # never crash a battle over a missing portrait: fall back to the
        # overworld character sheet image
        path = data.gfx('overworld', name + '.png')
    return load_image(path)
