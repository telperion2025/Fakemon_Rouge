"""Pokedex: 151 scrolling list, seen/caught markers (doc 7)."""
from engine.scene import Scene
from engine.renderer import VW, VH

class PokedexScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.idx = 0
        self.top = 0
        self.mode = 'list'

    def handle_input(self, inp):
        st = self.game.state
        if self.mode == 'list':
            if inp.was_pressed('up'):
                self.idx = max(0, self.idx - 1)
                self.game.audio.play_sfx('cursor')
            if inp.was_pressed('down'):
                self.idx = min(150, self.idx + 1)
                self.game.audio.play_sfx('cursor')
            if self.idx < self.top:
                self.top = self.idx
            if self.idx >= self.top + 9:
                self.top = self.idx - 8
            if inp.was_pressed('a'):
                if (self.idx + 1) in st.pokedex_seen:
                    self.mode = 'entry'
                    self.game.audio.play_sfx('select')
            if inp.was_pressed('b'):
                self.game.scenes.pop()
        else:
            if inp.was_pressed('a') or inp.was_pressed('b'):
                self.mode = 'list'

    def render(self, ren):
        st = self.game.state
        ren.clear(0)
        if self.mode == 'entry':
            d = self.idx + 1
            sp = self.game.data.species(d)
            ren.draw_text(8, 8, '%03d %s' % (d, sp['name'].upper()[:8]), 3, scale=2)
            ren.draw_text(8, 34, 'TYPE: ' + '/'.join(sp['types']), 3)
            b = sp['base']
            ren.draw_text(8, 48, 'HP %d ATK %d DEF %d' % (b['hp'], b['atk'], b['def']), 3)
            ren.draw_text(8, 60, 'SPA %d SPD %d SPE %d' % (b['spa'], b['spd'], b['spe']), 3)
            ren.draw_text(8, 72, 'CAUGHT' if d in st.pokedex_caught else ('SEEN' if d in st.pokedex_seen else '---'), 3)
            ren.draw_text(8, 136, 'B: BACK', 2)
            return
        ren.draw_text(8, 4, 'FAKEDEX  %d/%d' % (len(st.pokedex_seen), 151), 3)
        for row in range(9):
            d = self.top + row + 1
            if d > 151:
                break
            y = 18 + row * 13
            if d - 1 == self.idx:
                ren.draw_text(4, y, '▶', 3)
            sp = self.game.data.species(d)
            mark = '●' if d in st.pokedex_caught else ('○' if d in st.pokedex_seen else ' ')
            name = sp['name'].upper() if d in st.pokedex_seen else '----------'
            ren.draw_text(12, y, '%s %03d %s' % (mark, d, name), 3)
