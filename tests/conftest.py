import os, sys, random
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

random.seed(1234)   # deterministic IVs etc. for any code path that falls back to the global RNG

import pygame
import pytest

pygame.init()
pygame.display.set_mode((160, 144))

from engine.game import Game

@pytest.fixture
def game():
    g = Game(headless=True, sound=False, seed=1234)
    g.new_game('TESTER')
    return g

@pytest.fixture
def ow(game):
    game.start_overworld('player_house', 4, 6, 'S')
    return game.scenes.top()

def press(g, key, ticks=1):
    """Inject a key press for `ticks` ticks."""
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key))
    for _ in range(ticks):
        g.tick()
    pygame.event.post(pygame.event.Event(pygame.KEYUP, key=key))
    g.tick()

def hold(g, key, ticks):
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key))
    for _ in range(ticks):
        g.tick()
    pygame.event.post(pygame.event.Event(pygame.KEYUP, key=key))
    g.tick()

A = pygame.K_z
B = pygame.K_x
START = pygame.K_m
UP = pygame.K_UP
DOWN = pygame.K_DOWN
LEFT = pygame.K_LEFT
RIGHT = pygame.K_RIGHT

def walk(g, direction, tiles):
    """Walk exactly `tiles` tiles (tile-accurate: count arrivals, stop when blocked)."""
    from overworld.scene import OverworldScene
    key = {'up': UP, 'down': DOWN, 'left': LEFT, 'right': RIGHT}[direction]
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key))
    moved = 0
    idle = 0
    last = None
    while moved < tiles and idle < 24:   # one tile = up to 16 ticks at walk speed
        g.tick()
        top = g.scenes.top()
        if isinstance(top, OverworldScene):
            pos = (top.player.x, top.player.y, g.state.map_id)
            if last is None:
                last = pos
            if pos != last:
                moved += 1
                last = pos
                idle = 0
            else:
                idle += 1
        else:
            idle += 1
    pygame.event.post(pygame.event.Event(pygame.KEYUP, key=key))
    g.tick()

def auto_battle(g, max_ticks=4000):
    """Drive the top battle scene: always FIGHT + first move, until it ends."""
    from battle.engine import BattleScene
    n = 0
    while isinstance(g.scenes.top(), BattleScene) and n < max_ticks:
        bs = g.scenes.top()
        if bs.phase == 'menu':
            press(g, A)
        elif bs.phase == 'fight':
            press(g, A)
        elif bs.phase == 'msg':
            press(g, A)
        else:
            g.tick()
        n += 1
    return n
