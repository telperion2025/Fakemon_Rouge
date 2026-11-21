"""Keyboard mapping + D-pad emulation with key repeat (design doc 3, C.1).

GB buttons: D-pad, A, B, START, SELECT.
Keyboard: arrows/WASD = D-pad, Z/K = A, X/L = B, Return = START, RShift/Tab = SELECT, Esc = soft reset combo helper.
"""
import pygame

KEYMAP = {
    pygame.K_UP: 'up', pygame.K_w: 'up',
    pygame.K_DOWN: 'down', pygame.K_s: 'down',
    pygame.K_LEFT: 'left', pygame.K_a: 'left',
    pygame.K_RIGHT: 'right', pygame.K_d: 'right',
    pygame.K_z: 'a', pygame.K_k: 'a', pygame.K_RETURN: 'a',
    pygame.K_x: 'b', pygame.K_l: 'b', pygame.K_BACKSPACE: 'b',
    pygame.K_m: 'start',
    pygame.K_RSHIFT: 'select', pygame.K_TAB: 'select', pygame.K_LSHIFT: 'select',
}
# RETURN = A (confirm), KP_ENTER/M = START
KEYMAP[pygame.K_KP_ENTER] = 'start'
KEYMAP[pygame.K_RETURN] = 'a'

DPAD = ('up', 'down', 'left', 'right')

class Input:
    def __init__(self):
        self.held = set()
        self.pressed = set()   # cleared each frame after update
        self.chars = []        # printable unicode from KEYDOWN this frame
        self._repeat = {}      # button -> frames until repeat fires
        self.repeat_delay = 24  # frames before auto-repeat starts
        self.repeat_rate = 6
        self.text_mode = False  # name entry: letters type instead of pressing buttons

    # GB: only the D-pad auto-repeats; A/B/START/SELECT fire once per tap
    NO_REPEAT = ('a', 'b', 'start', 'select')

    def handle_event(self, ev):
        if ev.type == pygame.KEYDOWN:
            if self.text_mode:
                # only Backspace/Esc (=B) and Enter/M (=START) act as buttons;
                # every other printable key is text input, never a GB button
                if ev.key in (pygame.K_BACKSPACE, pygame.K_ESCAPE):
                    b = 'b'
                elif ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_m):
                    b = 'start'
                else:
                    b = None
                if b:
                    if b not in self.held:
                        self.pressed.add(b)
                    self.held.add(b)
                elif getattr(ev, 'unicode', '') and ev.unicode.isprintable():
                    self.chars.append(ev.unicode)
                return
            b = KEYMAP.get(ev.key)
            if b:
                if b not in self.held:
                    self.pressed.add(b)
                    if b not in self.NO_REPEAT:
                        self._repeat[b] = self.repeat_delay
                self.held.add(b)
            if getattr(ev, 'unicode', '') and ev.unicode.isprintable():
                self.chars.append(ev.unicode)
        elif ev.type == pygame.KEYUP:
            b = KEYMAP.get(ev.key)
            if b:
                self.held.discard(b)
                self._repeat.pop(b, None)

    def update(self):
        """Call once per fixed tick. Returns nothing; pressed persists until end_frame."""
        for b in list(self._repeat):
            if b in self.held:
                self._repeat[b] -= 1
                if self._repeat[b] <= 0:
                    self.pressed.add(b)
                    self._repeat[b] = self.repeat_rate
            else:
                del self._repeat[b]

    def end_frame(self):
        self.pressed.clear()
        self.chars.clear()

    def is_held(self, b):
        return b in self.held

    def was_pressed(self, b):
        return b in self.pressed

    def dpad(self):
        """Current dpad direction as one of 'up/down/left/right'/None (held or repeated)."""
        for b in ('up', 'down', 'left', 'right'):
            if b in self.held or b in self.pressed:
                return b
        return None

    def any_pressed(self, *bs):
        return any(b in self.pressed for b in bs)
