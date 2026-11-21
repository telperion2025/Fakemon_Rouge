"""Scripted headless playthrough (doc 10 integration test): new game -> intro ->
starter -> rival battle -> route 1 wild battle + catch -> warp/connection graph
validation -> mart errand -> parcel delivery -> Pewter gym badge."""
import random
import pygame
import pytest
from conftest import press, hold, walk, A, B, START, UP, DOWN, LEFT, RIGHT
from battle.pokemon import Pokemon
from battle.engine import BattleScene
from overworld.scene import OverworldScene
from ui.dialogue import DialogueScene
from ui.menu import MenuScene
from ui.shop import ShopScene
from ui.pc import PCScene

def set_level(mon, level):
    """Set a mon's level properly: exp threshold + fresh moveset with full PP."""
    from battle.pokemon import _growth_exp
    mon.exp = _growth_exp(mon.species['growth'], level)
    mon.level = level
    mon.moves = []
    for mv in mon.default_moves(level):
        m = mon.data.move(mv)
        mon.moves.append({'name': mon.data.move_name(mv), 'pp': m['pp'], 'max_pp': m['pp']})
    mon.hp = mon.max_hp()

def drive(g, max_ticks=30000):
    """Advance dialogue/menus/battles until the overworld is idle again."""
    n = 0
    while n < max_ticks:
        top = g.scenes.top()
        if isinstance(top, DialogueScene):
            press(g, A)
        elif isinstance(top, MenuScene):
            press(g, A)
        elif isinstance(top, (ShopScene, PCScene)):
            press(g, B)
        elif isinstance(top, BattleScene):
            if top.phase == 'menu':
                press(g, A)          # FIGHT
            elif top.phase == 'fight':
                # pick the highest-power move that still has PP
                mon = top.player_side.current
                best = max(range(len(mon.moves)),
                           key=lambda i: g.data.move(mon.moves[i]['name'])['power'] if mon.moves[i]['pp'] > 0 else -1)
                top.move_idx = best
                press(g, A)
            elif top.phase == 'msg':
                press(g, A)
            else:
                g.tick()
        elif isinstance(top, OverworldScene):
            if top.runner is None or top.runner.done:
                return True
            g.tick()
        else:
            g.tick()
        n += 1
    return False

def test_full_playthrough(game):
    g = game
    press(g, START)              # title: NEW GAME
    press(g, START)              # name entry: confirm default
    assert isinstance(g.scenes.top(), OverworldScene)
    assert g.state.map_id == 'player_house'

    # walk down through the door -> pallet_town
    walk(g, 'down', 2)
    assert g.state.map_id == 'pallet_town', g.state.map_id
    assert (g.state.x, g.state.y) == (4, 6)

    # walk to the lab door (12,5): from (4,6) right 8 -> (12,6), up 1
    walk(g, 'right', 8)
    walk(g, 'up', 1)
    assert g.state.map_id == 'oak_lab', g.state.map_id

    # stand at (5,4), face the ball at (5,3), choose the starter
    walk(g, 'up', 3)             # (5,7) -> (5,4)
    press(g, UP)
    press(g, A)
    assert drive(g), 'starter sequence completed'
    assert len(g.state.party) == 1, 'starter given'
    starter = g.state.party[0]
    assert starter.dex in (1, 4, 7)
    assert g.state.flags.get('rival1_done'), 'rival battle won'
    set_level(g.state.party[0], 20)   # overlevel for the rest of the scripted run
    print('starter:', starter.name, 'level', starter.level)

    # leave the lab: down to (5,8) -> pallet (12,6)
    walk(g, 'down', 4)
    assert g.state.map_id == 'pallet_town', g.state.map_id
    assert (g.state.x, g.state.y) == (12, 6)

    # cross the north edge into Route 1 via map connection (seamless, doc 4.2)
    walk(g, 'left', 3)           # (12,6) -> (9,6)
    walk(g, 'up', 7)             # (9,6) -> (9,0) -> across into route1
    assert g.state.map_id == 'route1', g.state.map_id
    assert g.state.y == 19, g.state.y

    # step onto tall grass at (2,17) with a forced encounter roll
    ow = g.scenes.top()
    walk(g, 'up', 2)             # (4,19) -> (4,17)
    walk(g, 'left', 2)           # -> (2,17)
    m = ow.world.get_map('route1')
    assert m.encounter_zone(2, 17) is not None
    ow.encounters.on_step = lambda zone: {'species': 16, 'level': 3, 'weight': 100}
    walk(g, 'right', 1)
    walk(g, 'left', 1)           # arrive on (2,17) -> battle
    assert isinstance(g.scenes.top(), BattleScene), 'wild battle triggered'
    assert not g.scenes.top().is_trainer
    exp_before = g.state.party[0].exp
    drive(g)
    assert not isinstance(g.scenes.top(), BattleScene)
    assert g.state.party[0].exp > exp_before or g.state.party[0].level > 20

    # catching: give balls, force a wild battle, throw a ball from the BAG
    g.state.add_item('poke_ball', 10)
    wild = Pokemon(16, 3, ot='TESTER', rng=random.Random(1))
    wild.hp = 1   # near-catch: makes the ball deterministic (doc A.5 saturation)
    g.start_battle(wild=wild, on_end=lambda won: None)
    n = 0
    while isinstance(g.scenes.top(), BattleScene) and n < 3000:
        bs = g.scenes.top()
        if bs.phase == 'menu':
            press(g, DOWN)   # BAG
            press(g, A)
        elif bs.phase == 'bag':
            press(g, A)      # first item
        elif bs.phase == 'msg':
            press(g, A)
        else:
            g.tick()
        n += 1
    assert 16 in g.state.pokedex_caught or len(g.state.party) >= 2, 'caught the Pidgey'

    # warp graph + connection crossings (doc 10: every warp bidirectional, edges seamless)
    for c in g.data.connections:
        cross(g, c['a'], c['edge_a'], c['b'])

    # viridian mart errand: talk to the clerk across the counter
    g.start_overworld('viridian_mart', 4, 7, 'S')
    walk(g, 'up', 4)             # (4,7) -> (4,3)
    press(g, UP)
    press(g, A)
    assert drive(g)
    assert g.state.flags.get('has_parcel'), 'parcel received'
    assert g.state.has_item('oaks_parcel')

    # deliver the parcel to Oak -> pokedex (approach from the west: (4,2) facing E)
    g.start_overworld('oak_lab', 5, 7, 'S')
    walk(g, 'left', 1)           # -> (4,7)
    walk(g, 'up', 5)             # -> (4,2)
    press(g, RIGHT)              # face oak at (5,2)
    press(g, A)
    assert drive(g)
    assert g.state.flags.get('pokedex_received'), sorted(g.state.flags.keys())
    assert g.state.has_item('town_map')

    # Pewter gym: beat Brock -> Boulder Badge + TM34
    set_level(g.state.party[0], 40)
    g.start_overworld('pewter_gym', 6, 8, 'S')
    walk(g, 'up', 6)             # -> (6,2)
    press(g, UP)                 # face brock at (6,1)
    press(g, A)
    assert drive(g), 'brock sequence completed'
    assert 'boulder' in g.state.badges, g.state.badges
    assert g.state.flags.get('brock_defeated')
    assert g.state.has_item('tm34')
    print('PLAYTHROUGH OK: starter=%s badges=%s caught=%d flags=%d' % (
        g.state.party[0].name, g.state.badges, len(g.state.pokedex_caught), len(g.state.flags)))

def cross(g, a_map, edge, b_map):
    g.start_overworld(a_map, 0, 0, 'S')
    ow = g.scenes.top()
    m = ow.world.get_map(a_map)
    dirs = {'N': ('up', 0, -1), 'S': ('down', 0, 1), 'E': ('right', 1, 0), 'W': ('left', -1, 0)}
    dname, dx, dy = dirs[edge]
    found = False
    if edge in ('N', 'S'):
        y = 0 if edge == 'N' else m.h - 1
        for x in range(m.w):
            if not m.solid(x, y) and not any(n.x == x and n.y == y and n.visible(g.state.flags) for n in ow.npcs.values()):
                g.start_overworld(a_map, x, y, {'N': 'N', 'S': 'S'}[edge])
                walk(g, dname, 1)
                if g.state.map_id == b_map:
                    found = True
                    break
    else:
        x = m.w - 1 if edge == 'E' else 0
        for y in range(m.h):
            if not m.solid(x, y) and not any(n.x == x and n.y == y and n.visible(g.state.flags) for n in ow.npcs.values()):
                g.start_overworld(a_map, x, y, {'E': 'E', 'W': 'W'}[edge])
                walk(g, dname, 1)
                if g.state.map_id == b_map:
                    found = True
                    break
    assert found, ('connection crossing failed', a_map, edge, b_map)
