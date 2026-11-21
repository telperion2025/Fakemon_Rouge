"""Options menu (doc 7): text speed, battle animations, sound, palette,
Nostalgia mode, reusable TMs."""
from engine.scene import Scene
from engine.renderer import VW, VH

ROWS = [
    ('TEXT SPEED', ['SLOW', 'MID', 'FAST'], 'text_speed', [1, 2, 3]),
    ('BATTLE ANIM', ['ON', 'OFF'], 'battle_anim', [True, False]),
    ('SOUND', ['ON', 'OFF'], 'sound', [True, False]),
    ('PALETTE', ['CLASSIC', 'RED', 'BLUE'], 'palette', ['classic', 'red', 'blue']),
    ('NOSTALGIA', ['OFF', 'ON'], 'nostalgia', [False, True]),
    ('REUSABLE TM', ['ON', 'OFF'], 'reusable_tm', [True, False]),
]

class OptionsScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.idx = 0

    def _cur(self, key, vals):
        v = self.game.state.options.get(key)
        return vals.index(v) if v in vals else 0

    def handle_input(self, inp):
        if inp.was_pressed('up'):
            self.idx = (self.idx - 1) % len(ROWS)
            self.game.audio.play_sfx('cursor')
        if inp.was_pressed('down'):
            self.idx = (self.idx + 1) % len(ROWS)
            self.game.audio.play_sfx('cursor')
        if inp.was_pressed('left') or inp.was_pressed('right'):
            label, _opts, key, vals = ROWS[self.idx]
            cur = self._cur(key, vals)
            cur = (cur + (1 if inp.was_pressed('right') else -1)) % len(vals)
            self.game.state.options[key] = vals[cur]
            if key == 'sound':
                self.game.audio.set_enabled(vals[cur])
            if key == 'palette':
                self.game.renderer.set_palette(vals[cur])
            if key == 'nostalgia':
                from battle.pokemon import Pokemon
                Pokemon._nostalgia = vals[cur]
            self.game.audio.play_sfx('cursor')
        if inp.was_pressed('b') or inp.was_pressed('start'):
            self.game.audio.play_sfx('select')
            self.game.scenes.pop()

    def render(self, ren):
        ren.clear(0)
        ren.draw_text(40, 12, 'OPTION', 3, scale=2)
        for i, (label, opts, key, vals) in enumerate(ROWS):
            y = 44 + i * 14
            ren.draw_text(24, y, label, 3)
            cur = self._cur(key, vals)
            ren.draw_text(96, y, '< %s >' % opts[cur], 0 if i == self.idx else 3)
        if True:
            ren.draw_text(24, 136, 'B: BACK', 2)
