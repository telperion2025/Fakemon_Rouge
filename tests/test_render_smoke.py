"""Render smoke test: every scene must render without crashing (the old
buffer.draw bug only showed in windowed mode). Headless games render to the
dummy display every tick now, so this drives title -> name -> overworld ->
START menu sub-screens -> a battle, all with render() active."""
import random
import pytest
from conftest import press, A, B, START, DOWN, UP, LEFT, RIGHT
from battle.engine import BattleScene
from battle.pokemon import Pokemon
from overworld.scene import OverworldScene
from ui.dialogue import DialogueScene
from ui.menu import MenuScene

def test_render_smoke(game):
    g = game
    for _ in range(30):
        g.tick()                      # title renders
    press(g, START)                   # -> name entry
    for _ in range(10):
        g.tick()
    press(g, START)                   # confirm name -> overworld
    assert isinstance(g.scenes.top(), OverworldScene)
    for _ in range(30):
        g.tick()                      # overworld renders (map, player, npcs)

    # every UI scene renders without crashing
    from ui.startmenu import StartMenuScene
    from ui.pokedex import PokedexScene
    from ui.party import PartyScene
    from ui.bag import BagScene
    from ui.options import OptionsScene
    from ui.shop import ShopScene
    from ui.pc import PCScene
    from ui.dialogue import DialogueScene
    from ui.menu import MenuScene
    g.state.party.append(Pokemon(1, 10, ot='TESTER', rng=random.Random(1)))
    g.state.add_item('potion', 3)
    g.state.add_item('poke_ball', 5)
    scenes = [
        StartMenuScene(g), PokedexScene(g), PartyScene(g, battle=False),
        BagScene(g, battle=False), OptionsScene(g),
        ShopScene(g, ['potion', 'poke_ball', 'tm34']), PCScene(g),
        DialogueScene(g, ['Hello!', 'Second line.']),
        MenuScene(g, ['YES', 'NO']),
    ]
    for sc in scenes:
        g.scenes.push(sc)
        for _ in range(12):
            g.tick()
        if isinstance(sc, MenuScene):
            press(g, DOWN)
            for _ in range(6):
                g.tick()
        g.scenes.pop()
        for _ in range(4):
            g.tick()

    # a wild battle renders (sprites, HP boxes, menus, text)
    g.start_battle(wild=Pokemon(16, 3, ot='WILD', rng=random.Random(2)))
    n = 0
    while isinstance(g.scenes.top(), BattleScene) and n < 4000:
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
    assert not isinstance(g.scenes.top(), BattleScene)


def test_map_edges_no_black(game):
    """Gap cells between connected maps must be transparent, not opaque black:
    the composed map surface is SRCALPHA and the renderer clears to the light
    background, so out-of-map areas blend into the background."""
    import pygame
    from data import get_data
    from overworld.map import World
    w = World(get_data())
    w.set_current('pallet_town')
    surf = w.composed()['surface']
    assert surf.get_flags() & pygame.SRCALPHA
    black = pygame.Color(0, 0, 0, 255)
    assert not any(surf.get_at((x, y)) == black
                   for x in range(0, surf.get_width(), 4)
                   for y in range(0, surf.get_height(), 4)), 'opaque black gap pixels in composed map'
    g = game
    press(g, START)
    press(g, START)
    g.start_overworld('pallet_town', 9, 1, 'N')   # north seam with route1
    for _ in range(10):
        g.tick()
    g.renderer.clear(0)
    g.scenes.render(g.renderer)
    buf = g.renderer.buffer
    assert not any(buf.get_at((x, y)) == black for x in range(160) for y in range(144)), \
        'black pixels in the rendered viewport'


def test_only_water_animates(game):
    """Gen 1: only water tiles animate. Grass/path must stay static between
    animation frames (they used to flicker, looking erratic)."""
    from battle.pokemon import Pokemon
    import random
    g = game
    press(g, START)
    press(g, START)
    g.state.party.append(Pokemon(1, 20, ot='TESTER', rng=random.Random(1)))
    g.start_overworld('route2', 6, 12, 'S')     # grass/path map, no water
    ow = g.scenes.top()
    for _ in range(5):
        g.tick()
    assert ow.world.get_map('route2')._anim_tiles == []
    g.renderer.clear(0)
    g.scenes.render(g.renderer)
    a = g.renderer.buffer.copy()
    for _ in range(20):
        g.tick()
    g.renderer.clear(0)
    g.scenes.render(g.renderer)
    b = g.renderer.buffer.copy()
    assert all(a.get_at((x, y)) == b.get_at((x, y)) for x in range(0, 160, 2) for y in range(0, 144, 2)), \
        'non-water tiles must not flicker'
    g.start_overworld('cerulean_city', 10, 14, 'S')   # has water
    ow = g.scenes.top()
    for _ in range(5):
        g.tick()
    assert ow.world.get_map('cerulean_city')._anim_tiles, 'water should animate'
