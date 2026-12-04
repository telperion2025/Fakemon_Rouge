"""Title screen + name entry (doc 7 flow): logo, PRESS START, NEW GAME / CONTINUE."""
import os
import pygame
from engine.scene import Scene
from engine.renderer import VW, VH
from engine import save as save_mod

class TitleScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.tick = 0
        self.menu = 0
        self.has_save = os.path.exists(save_mod.SAVE_FILE)
        self.options = ['NEW GAME'] + (['CONTINUE'] if self.has_save else [])
        self.game.audio.play_music('title')

    def handle_input(self, inp):
        if inp.was_pressed('start') or inp.was_pressed('a'):
            self.game.audio.play_sfx('select')
            choice = self.options[self.menu]
            if choice == 'NEW GAME':
                self.game.scenes.push(NameScene(self.game))
            else:
                data = save_mod.load_game(save_mod.SAVE_FILE)
                if data and isinstance(data.get('state'), dict):
                    try:
                        self.game.state.deserialize(data['state'])
                    except (KeyError, TypeError, ValueError):
                        return  # malformed state dict: stay on the title screen
                    from battle.pokemon import Pokemon
                    Pokemon._nostalgia = self.game.state.options.get('nostalgia', False)
                    self.game.audio.play_music('pallet')
                    self.game.start_overworld()

    def update(self, dt):
        self.tick += 1

    def render(self, ren):
        ren.clear(0)
        ren.draw_text_c(24, 'FAKEMON', 3, scale=3)
        ren.draw_text_c(52, 'ROUGE', 3, scale=2)
        ren.draw_text_c(76, 'A KANTO TRIBUTE', 3)
        if (self.tick // 30) % 2 == 0:
            ren.draw_text_c(96, 'PRESS START', 3)
        ren.draw_text_c(128, 'v1.0 (c) FAKEMON PROJECT', 1)

class NameScene(Scene):
    """Text entry: type letters, BACKSPACE/B deletes, START/ENTER confirms."""
    def __init__(self, game, default='ROUGE'):
        super().__init__(game)
        self.text = default
        self.done = False

    def enter(self):
        self.game.input.text_mode = True

    def exit(self):
        self.game.input.text_mode = False

    def handle_input(self, inp):
        for ch in inp.chars:
            if len(self.text) < 10:
                self.text += ch.upper()
        if inp.was_pressed('b'):
            self.text = self.text[:-1]
        # START (ENTER/M) confirms; A also confirms once a name exists
        if inp.was_pressed('start') or (inp.was_pressed('a') and self.text):
            self._finish()

    def _finish(self):
        name = self.text.strip() or 'ROUGE'
        self.game.state.name = name
        from battle.pokemon import Pokemon
        Pokemon._nostalgia = False
        self.game.audio.play_music('pallet')
        self.game.start_overworld('player_house', 4, 6, 'S')

    def render(self, ren):
        ren.clear(0)
        ren.draw_text_c(40, 'YOUR NAME?', 3, scale=2)
        ren.rect(40, 80, 80, 16, 0)
        ren.rect(40, 80, 80, 16, 3, fill=False)
        ren.draw_text(46, 84, self.text + ('_' if (pygame.time.get_ticks() // 500) % 2 else ''), 3)
        ren.draw_text_c(110, 'ENTER: OK', 2)
