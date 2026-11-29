"""Hall of Fame scene (endgame)."""
from engine.scene import Scene
from engine.renderer import VW, VH

class HallOfFameScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.t = 0
        self.lines = ['HALL OF FAME', ''] + [m.name.upper() for m in game.state.party] + ['', 'CONGRATULATIONS!']
    def update(self, dt):
        self.t += 1
    def handle_input(self, inp):
        if inp.was_pressed('a') or inp.was_pressed('b') or inp.was_pressed('start'):
            from ui.credits import CreditsScene
            self.game.scenes.push(CreditsScene(self.game))
    def render(self, ren):
        ren.clear(0)
        off = max(0, self.t - 30)
        for i, line in enumerate(self.lines):
            y = 20 + i * 12 - off // 2
            if 0 <= y < VH:
                ren.draw_text_c(y, line, 3)
        if self.t > 30 + len(self.lines) * 12 + 90:
            from ui.credits import CreditsScene
            self.game.scenes.push(CreditsScene(self.game))
