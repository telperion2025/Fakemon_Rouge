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
