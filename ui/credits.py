"""Simple scrolling credits scene (endgame)."""
from engine.scene import Scene
from engine.renderer import VW, VH

class CreditsScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.t = 0
        self.lines = [
            'FAKEMON ROUGE',
            '',
            'CONGRATULATIONS!',
            'You are the CHAMPION!',
            '',
            'Thank you for playing!',
            '',
            'THE END',
        ]
    def update(self, dt):
        self.t += 1
    def handle_input(self, inp):
        if inp.was_pressed('a') or inp.was_pressed('b') or inp.was_pressed('start'):
            self.game.running = False
    def render(self, ren):
        ren.clear(0)
        off = max(0, self.t - 60)
        for i, line in enumerate(self.lines):
            y = VH - off + i * 12
            if 0 <= y < VH:
                ren.draw_text_c(y, line, 3)
        if self.t > 60 + len(self.lines) * 12 + 120:
            self.game.running = False
