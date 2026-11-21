"""GB-accurate START menu: four-corner layout (doc 7): DEX / MON / BAG / name / SAVE / OPTION."""
import os
from engine.scene import Scene
from engine.renderer import VW, VH
from engine import save as save_mod

class StartMenuScene(Scene):
    ITEMS = [('DEX', 'pokedex'), ('FAKEMON', 'party'), ('BAG', 'bag'), ('NAME', 'name'),
             ('SAVE', 'save'), ('OPTION', 'options')]

    def __init__(self, game):
        super().__init__(game)
        self.idx = 0

    def handle_input(self, inp):
        if inp.was_pressed('left') or inp.was_pressed('right'):
            self.idx = (self.idx + (2 if inp.was_pressed('right') else -2)) % 6
            self.game.audio.play_sfx('cursor')
        if inp.was_pressed('up') or inp.was_pressed('down'):
            self.idx = (self.idx + (3 if inp.was_pressed('down') else -3)) % 6
            self.game.audio.play_sfx('cursor')
        if inp.was_pressed('a') or inp.was_pressed('start'):
            self.game.audio.play_sfx('select')
            kind = self.ITEMS[self.idx][1]
            if kind == 'pokedex':
                from ui.pokedex import PokedexScene
                self.game.scenes.push(PokedexScene(self.game))
            elif kind == 'party':
                from ui.party import PartyScene
                self.game.scenes.push(PartyScene(self.game, battle=False))
            elif kind == 'bag':
                from ui.bag import BagScene
                self.game.scenes.push(BagScene(self.game, battle=False))
            elif kind == 'name':
                from ui.dialogue import DialogueScene
                self.game.scenes.push(DialogueScene(self.game, ['%s\'s stats:' % self.game.state.name,
                    'Badges: %d/8  Money: ¥%d' % (self.game.state.badge_count(), self.game.state.money),
                    'Dex: %d seen, %d caught' % (self.game.state.poke_count('seen'), self.game.state.poke_count('caught'))]))
            elif kind == 'save':
                save_mod.save_game(save_mod.SAVE_FILE, self.game.state.serialize())
                from ui.dialogue import DialogueScene
                self.game.audio.play_sfx('save')
                self.game.scenes.push(DialogueScene(self.game, ['Saved the game!'], on_done=self.game.scenes.pop))
            elif kind == 'options':
                from ui.options import OptionsScene
                self.game.scenes.push(OptionsScene(self.game))
        elif inp.was_pressed('b'):
            self.game.audio.play_sfx('select')
            self.game.scenes.pop()

    def render(self, ren):
        st = self.game.state
        w, h = 64, 52
        x, y = VW - w - 8, 8
        ren.rect(x, y, w, h, 0)
        ren.rect(x, y, w, h, 3, fill=False)
        for i, (label, _k) in enumerate(self.ITEMS):
            col, row = i % 2, i // 2
            txt = st.name.upper() if label == 'NAME' else label
            ren.draw_text(x + 8 + col * 30, y + 8 + row * 14, txt[:5], 0)
        ren.draw_text(x + 3 + (self.idx % 2) * 30, y + 8 + (self.idx // 2) * 14, '▶', 0)
