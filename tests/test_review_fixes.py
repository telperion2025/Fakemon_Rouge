"""Regression tests for the 2026-11-22 playtest round:
- no map cell renders fully transparent (item balls sit on real ground now)
- whiteout respawns in front of the player's house, and the 'heal' op
  records the last healed spot as the respawn point
- the lab rival does not start a battle before the player has a FAKEMON
  (previously: instant whiteout to the map edge)
- no draw_text call ever extends outside the 160x144 buffer
"""
import os, sys
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')

import random
import pygame
import pytest
from conftest import press, hold, A, B, START, UP, DOWN, LEFT, RIGHT

from engine.game import Game
from engine.renderer import Renderer, VW, VH, TILE
from overworld.scene import OverworldScene
from overworld.map import GameMap
from battle.engine import BattleScene
from battle.pokemon import Pokemon


def _transparent_cells(m):
    surf = m.render_surface()
    out = []
    for y in range(m.h):
        for x in range(m.w):
            sub = surf.subsurface(pygame.Rect(x * TILE, y * TILE, TILE, TILE))
            if pygame.mask.from_surface(sub).count() == 0:
                out.append((x, y))
    return out


def test_no_blank_map_cells(game):
    for mid in ('pallet_town', 'player_house', 'oak_lab', 'viridian_city',
                'viridian_mart', 'route1', 'mt_moon', 'pewter_gym'):
        m = GameMap(game.data, mid)
        assert _transparent_cells(m) == [], (mid, _transparent_cells(m))


def test_item_balls_sit_on_ground_layer(game):
    m = GameMap(game.data, 'route1')
    assert m.layers['objects'][10][2][1] == 'pokeball'
    assert m.layers['ground'][10][2][1] != 'pokeball'   # ground beneath renders
    lab = GameMap(game.data, 'oak_lab')
    assert lab.layers['objects'][3][5][1] == 'pokeball'  # starter balls visible
    pallet = GameMap(game.data, 'pallet_town')
    assert pallet.layers['ground'][5][8][1] == 'sign'     # lab sign, not a ball


def test_whiteout_respawns_at_home(game):
    g = game
    g.start_overworld('viridian_city', 5, 10, 'S')
    ow = g.scenes.top()
    ow.whiteout()
    g.tick()
    assert g.state.map_id == 'pallet_town'
    assert (g.state.x, g.state.y) == (4, 6)          # in front of the house
    m = ow.world.get_map('pallet_town')
    assert not m.solid(4, 6), 'respawn tile must be walkable'


def test_heal_records_last_center(game):
    g = game
    g.start_overworld('viridian_center', 4, 7, 'S')
    ow = g.scenes.top()
    ow.run_script([['heal']])
    for _ in range(10):
        g.tick()
    assert g.state.last_center == ['viridian_center', 4, 7]
    ow.whiteout()
    g.tick()
    assert (g.state.map_id, g.state.x, g.state.y) == ('viridian_center', 4, 7)


def test_rival_no_battle_before_starter(game):
    g = game
    g.start_overworld('oak_lab', 5, 6, 'S')
    ow = g.scenes.top()
    assert 'got_starter' not in g.state.flags
    ow.run_script(ow.map.scripts['rival_greeting'])
    for _ in range(200):
        press(g, A)
        if not (ow.runner and not ow.runner.done):
            break
    assert not isinstance(g.scenes.top(), BattleScene), \
        'rival must not battle a player with no FAKEMON (was instant whiteout)'
    assert 'rival1_done' not in g.state.flags
    # with a starter, the same script does start the battle
    g.state.party.append(Pokemon(4, 5, ot='TESTER', rng=random.Random(3)))
    g.state.flags['got_starter'] = True
    ow.run_script(ow.map.scripts['rival_greeting'])
    for _ in range(200):
        press(g, A)
        if isinstance(g.scenes.top(), BattleScene):
            break
    assert isinstance(g.scenes.top(), BattleScene)


def test_no_text_outside_buffer(game):
    """Every draw_text call in every UI scene must stay inside 160x144."""
    violations = []
    orig = Renderer.draw_text
    def patched(self, x, y, s, idx=3, scale=1):
        w = self.text_width(s, scale)
        if x < 0 or y < 0 or x + w > VW or y + 7 * scale > VH:
            violations.append((x, y, scale, s))
        return orig(self, x, y, s, idx, scale)
    Renderer.draw_text = patched
    try:
        g = game
        for _ in range(10):
            g.tick()                                   # title
        press(g, START)
        for _ in range(10):
            g.tick()                                   # name entry
        press(g, START)
        for _ in range(10):
            g.tick()                                   # overworld
        g.state.party.append(Pokemon(4, 5, ot='TESTER', rng=random.Random(1)))
        g.state.bag.update({'potion': 3, 'poke_ball': 2, 'escape_rope': 1})
        g.state.pokedex_seen.update({1, 4, 16, 19, 25})
        from ui.startmenu import StartMenuScene
        from ui.bag import BagScene
        from ui.party import PartyScene
        from ui.pokedex import PokedexScene
        from ui.shop import ShopScene
        from ui.pc import PCScene
        from ui.options import OptionsScene
        from ui.dialogue import DialogueScene
        scenes = [StartMenuScene(g), BagScene(g), PartyScene(g), PokedexScene(g),
                  ShopScene(g, ['potion', 'super_potion', 'poke_ball', 'great_ball',
                                'antidote', 'parlyz_heal', 'burn_heal', 'ice_heal',
                                'awakening', 'repel', 'escape_rope']),
                  PCScene(g), OptionsScene(g),
                  DialogueScene(g, ["RIVAL: Wait, TESTER! Let's check out our FAKEMON! Come on, I'll take you on!"])]
        for sc in scenes:
            g.scenes.push(sc)
            for k in (UP, DOWN, LEFT, RIGHT, A, B, START):
                press(g, k)
            for _ in range(4):
                g.tick()
            if g.scenes.top() is sc:
                g.scenes.pop()
        g.start_battle(trainer_id='rival1_squirtle')
        for _ in range(120):
            g.tick()
            if isinstance(g.scenes.top(), BattleScene):
                press(g, A)
    finally:
        Renderer.draw_text = orig
    assert violations == [], violations[:10]
