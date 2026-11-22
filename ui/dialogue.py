"""Dialogue overlay: letter-by-letter reveal, A fast-forward/advance, B skip (doc 3)."""
from engine.scene import Scene
from engine.text import TextBox, wrap
from engine.renderer import VW, VH

class DialogueScene(Scene):
    def __init__(self, game, lines, tokens=None, on_done=None, speed=1):
        super().__init__(game)
        self.lines = list(lines)
        self.tokens = tokens or {}
        self.on_done = on_done
        self.speed = speed
        self.idx = 0
        self.tb = None
        self._advance_line()

    def _advance_line(self):
        if self.idx >= len(self.lines):
            self._close()
            return
        self.tb = TextBox(self.lines[self.idx], speed=[0, 1, 2, 4][min(3, self.speed)], tokens=self.tokens)

    def _close(self):
        cb = self.on_done
        self.game.scenes.pop()
        if cb:
            cb()

    def handle_input(self, inp):
        if self.tb is None:
            return
        if inp.was_pressed('a') or inp.was_pressed('b'):
            if not self.tb.done:
                self.tb.skip()
            else:
                self.idx += 1
                self.game.audio.play_sfx('select')
                self._advance_line()

    def update(self, dt):
        if self.tb and not self.tb.done:
            self.tb.update()

    def render(self, ren):
        ren.rect(0, 96, VW, 48, 0)
        ren.rect(0, 96, VW, 48, 3, fill=False)
        if self.tb:
            lines = wrap(self.tb.visible(), 24)
            start = max(0, len(lines) - 3)   # scroll window follows the latest lines
            for i, line in enumerate(lines[start:start + 3]):
                ren.draw_text(8, 104 + i * 9, line, 3)
            if self.tb.done:
                ren.draw_text(VW - 12, 136, '▼', 3)
