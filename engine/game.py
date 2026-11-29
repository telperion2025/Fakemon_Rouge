"""Game: fixed 60 Hz timestep loop, delta accumulation (doc 2.2/3), and GameState -
the whole player save state (party, PC, bag, flags, badges, pokedex, options)."""
import time
import random
import pygame
from data import get_data
from engine.input import Input
from engine.renderer import Renderer
from engine.audio import Audio
from engine.scene import SceneManager
from battle.pokemon import Pokemon

FPS = 60
STEP = 1.0 / FPS

class GameState:
    def __init__(self):
        self.name = 'ROUGE'
        self.rival_name = 'RUSTY'
        self.map_id = 'player_house'
        self.x, self.y = 4, 6
        self.direction = 'S'
        self.party = []          # list[Pokemon]
        self.pc = [[] for _ in range(12)]  # 12 boxes x 20 (doc C.3)
        self.bag = {}            # item_id -> count (20 slots, stacks count once - C.3)
        self.money = 3000
        self.badges = []
        self.flags = {}
        self.pokedex_seen = set()
        self.pokedex_caught = set()
        self.options = {'text_speed': 1, 'battle_anim': True, 'sound': True,
                        'palette': 'classic', 'nostalgia': False, 'reusable_tm': True, 'exp_all': False}
        self.last_center = ['pallet_town', 4, 6]   # in front of the player's house
        self.visited_centers = []
        self.play_time = 0.0
        self.repel_steps = 0
        self.safari_steps = 0
        self.safari_balls = 0
        self.safari_mode = False
        self.flying_ticks = 0
        self.rival_starter = None

    # ---- inventory ----
    def count_item(self, item_id: str) -> int:
        return self.bag.get(item_id, 0)

    def has_item(self, item_id: str, n: int = 1) -> bool:
        return self.count_item(item_id) >= n

    def add_item(self, item_id: str, n: int = 1) -> bool:
        if item_id not in self.bag and len(self.bag) >= 20:
            return False  # bag full (20 slots)
        self.bag[item_id] = min(99, self.bag.get(item_id, 0) + n)
        return True

    def remove_item(self, item_id: str, n: int = 1) -> bool:
        if self.count_item(item_id) < n:
            return False
        self.bag[item_id] -= n
        if self.bag[item_id] <= 0:
            del self.bag[item_id]
        return True

    # ---- pokemon ----
    def add_mon(self, mon: 'Pokemon') -> str | None:
        if len(self.party) < 6:
            self.party.append(mon)
            return 'party'
        for box in self.pc:
            if len(box) < 20:
                box.append(mon)
                return 'pc'
        return None

    def first_alive(self) -> 'Pokemon | None':
        for m in self.party:
            if not m.fainted:
                return m
        return None

    def heal_party(self) -> None:
        for m in self.party:
            m.cure_status()
            m.hp = m.max_hp()
            for mv in m.moves:
                mv['pp'] = mv['max_pp']

    def poke_count(self, kind: str) -> int:
        return len(self.pokedex_seen) if kind == 'seen' else len(self.pokedex_caught)

    def badge_count(self) -> int:
        return len(self.badges)

    # ---- serialization ----
    def serialize(self) -> dict:
        return {
            'name': self.name, 'rival_name': self.rival_name, 'map_id': self.map_id,
            'x': self.x, 'y': self.y, 'direction': self.direction,
            'party': [p.to_dict() for p in self.party],
            'pc': [[p.to_dict() if p else None for p in box] for box in self.pc],
            'bag': self.bag, 'money': self.money, 'badges': self.badges, 'flags': self.flags,
            'pokedex_seen': sorted(self.pokedex_seen), 'pokedex_caught': sorted(self.pokedex_caught),
            'options': self.options, 'last_center': self.last_center, 'visited_centers': self.visited_centers,
            'play_time': self.play_time, 'repel_steps': self.repel_steps, 'safari_steps': self.safari_steps, 'safari_balls': self.safari_balls, 'safari_mode': self.safari_mode, 'flying_ticks': self.flying_ticks,
            'rival_starter': self.rival_starter,
        }

    def deserialize(self, d: dict) -> None:
        self.name = d['name']; self.rival_name = d.get('rival_name', 'RUSTY')
        self.map_id = d['map_id']; self.x = d['x']; self.y = d['y']; self.direction = d.get('direction', 'S')
        Pokemon._nostalgia = d.get('options', {}).get('nostalgia', False)
        self.party = [Pokemon.from_dict(p) for p in d['party']]
        self.pc = [[Pokemon.from_dict(p) if p else None for p in box] for box in d['pc']]
        self.bag = d['bag']; self.money = d['money']; self.badges = d['badges']; self.flags = d['flags']
        self.pokedex_seen = set(d['pokedex_seen']); self.pokedex_caught = set(d['pokedex_caught'])
        self.options = d['options']; self.last_center = d['last_center']
        self.visited_centers = d.get('visited_centers', [])
        self.play_time = d.get('play_time', 0.0); self.repel_steps = d.get('repel_steps', 0); self.flying_ticks = d.get('flying_ticks', 0); self.safari_steps = d.get('safari_steps', 0); self.safari_balls = d.get('safari_balls', 0); self.safari_mode = d.get('safari_mode', False)
        self.rival_starter = d.get('rival_starter')

class Game:
    def __init__(self, scale=3, fullscreen=False, headless=False, sound=True, seed=None):
        if headless:
            import os
            os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
            os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
        pygame.init()
        pygame.display.set_caption('FakeMon Rouge')
        self.data = get_data()
        self.headless = headless
        self.renderer = Renderer(scale=scale, fullscreen=fullscreen) if not headless else Renderer(scale=1)
        self.input = Input()
        self.rng = random.Random(seed)
        self.audio = Audio(self.data.root.replace('/data', '/assets'), enabled=sound and not headless)
        self.scenes = SceneManager(self)
        self.state = GameState()
        self.running = False
        self.clock = None
        self._acc = 0.0
        self.on_battle_end = None  # set by event interpreter while a scripted battle runs

    @property
    def nostalgia(self):
        return self.state.options.get('nostalgia', False)

    def new_game(self, name: str = 'ROUGE') -> None:
        from ui.title import TitleScene
        self.state = GameState()
        self.state.name = name
        Pokemon._nostalgia = False
        self.scenes.push(TitleScene(self))

    def start_overworld(self, map_id: str | None = None, x: int | None = None, y: int | None = None, direction: str = 'S') -> None:
        from overworld.scene import OverworldScene
        if map_id:
            self.state.map_id = map_id
        if x is not None:
            self.state.x, self.state.y = x, y
        self.state.direction = direction
        self.scenes.reset(OverworldScene(self))

    def start_battle(self, trainer_id=None, wild=None, on_end=None, back_to=None) -> None:
        from battle.engine import BattleScene
        if not any(m.hp > 0 for m in self.state.party):
            # no living FAKEMON: cannot battle (would crash the battle scene);
            # resolve immediately as a loss so scripted battles can whiteout
            if on_end:
                on_end(False)
            return
        scene = BattleScene(self, trainer_id=trainer_id, wild=wild, on_end=on_end)
        self.scenes.push(scene)

    def tick(self) -> None:
        """One fixed 60 Hz step: input -> scene logic -> render (doc 3)."""
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                self.running = False
            else:
                self.input.handle_event(ev)
        self.input.update()
        self.scenes.handle_input(self.input)
        self.scenes.update(STEP)
        self.state.play_time += STEP
        if getattr(self.state, 'flying_ticks', 0) > 0:
            self.state.flying_ticks -= 1
        self.renderer.clear(0)
        self.renderer.cam_x = 0
        self.renderer.cam_y = 0
        self.scenes.render(self.renderer)
        if not self.headless:
            self.renderer.present()
        self.input.end_frame()

    def run(self) -> None:
        self.running = True
        self.clock = pygame.time.Clock()
        while self.running:
            self._acc += self.clock.tick(FPS) / 1000.0
            steps = 0
            while self._acc >= STEP and steps < 5:
                self._acc -= STEP
                steps += 1
                self.tick()
            if self._acc > STEP:
                self._acc = 0.0
        pygame.quit()
