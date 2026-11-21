"""Generic vertical menu overlay with cursor."""
from engine.scene import Scene
from engine.renderer import VW, VH

class MenuScene(Scene):
    def __init__(self, game, options, on_choice=None, on_cancel=None, x=None, y=8, title=None):
        super().__init__(game)
        self.options = options
        self.on_choice = on_choice
        self.on_cancel = on_cancel
        self.idx = 0
        self.x = x if x is not None else VW - 8 - max(ren_w for ren_w in [max(len(o) for o in options) * 6 + 12])
        self.y = y
        self.title = title

    def handle_input(self, inp):
        if inp.was_pressed('up'):
            self.idx = (self.idx - 1) % len(self.options)
            self.game.audio.play_sfx('cursor')
        if inp.was_pressed('down'):
            self.idx = (self.idx + 1) % len(self.options)
            self.game.audio.play_sfx('cursor')
        if inp.was_pressed('a'):
            self.game.audio.play_sfx('select')
            cb = self.on_choice
            if cb:
                self.game.scenes.pop()
                cb(self.idx)
        elif inp.was_pressed('b'):
            self.game.audio.play_sfx('select')
            if self.on_cancel:
                self.game.scenes.pop()
                self.on_cancel()

    def render(self, ren):
        w = max(len(o) for o in self.options) * 6 + 12
        h = len(self.options) * 10 + (12 if self.title else 6)
        ren.rect(self.x, self.y, w, h, 0)
        ren.rect(self.x, self.y, w, h, 3, fill=False)
        yy = self.y + 4
        if self.title:
            ren.draw_text(self.x + 6, yy, self.title, 0)
            yy += 10
        for i, o in enumerate(self.options):
            if i == self.idx:
                ren.draw_text(self.x + 3, yy + i * 10, '▶', 0)
            ren.draw_text(self.x + 9, yy + i * 10, o, 0)
