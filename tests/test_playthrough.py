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

def find_tile(g, map_id, tile_name):
    """Find (x, y, face_dir) of a walkable tile next to a tile with the given name."""
    ow = g.scenes.top()
    m = ow.world.get_map(map_id)
    dirs = {'N': (0, -1), 'S': (0, 1), 'W': (-1, 0), 'E': (1, 0)}
    for y in range(m.mdef['height']):
        for x in range(m.mdef['width']):
            for ln in m.layers:
                t = m.tile_at(ln, x, y)
                if t and t[1] == tile_name:
                    for d, (dx, dy) in dirs.items():
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < m.mdef['width'] and 0 <= ny < m.mdef['height']:
                            pr = m.props_at(nx, ny)
                            if not pr.get('solid') and not pr.get('water') and not m.warp_at(nx, ny) \
                                    and not any(n.x == nx and n.y == ny for n in ow.npcs.values()):
                                return nx, ny, {'N': 'S', 'S': 'N', 'W': 'E', 'E': 'W'}[d]
    return None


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
            elif top.phase == 'pokemon':
                # switch to the first alive, non-active mon
                mons = top.player_side.mons
                target = next((i for i, m in enumerate(mons) if not m.fainted and i != top.player_side.active), None)
                if target is None:
                    press(g, B)
                else:
                    while top.party_idx != target:
                        press(g, DOWN)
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

    # Viridian City: talk to the old man by the north gate -> HM05 Flash
    g.start_overworld('viridian_city', 11, 2, 'N')
    om = g.scenes.top().npcs['old_man']
    g.start_overworld('viridian_city', om.x, om.y + 1, 'N')   # stand below him, facing him
    press(g, UP)
    press(g, A)
    assert drive(g), 'old man sequence completed'
    assert g.state.has_item('hm05') and g.state.flags.get('got_hm05'), 'HM05 Flash received'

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

    # Cerulean Gym: Misty -> Cascade Badge + TM11
    g.start_overworld('cerulean_gym', 6, 8, 'S')
    walk(g, 'up', 6)             # -> (6,2)
    press(g, UP)                 # face misty at (6,1)
    press(g, A)
    assert drive(g), 'misty sequence completed'
    assert 'cascade' in g.state.badges, g.state.badges
    assert g.state.flags.get('misty_defeated')
    assert g.state.has_item('tm11')
    walk(g, 'down', 7)           # exit warp (6,9) -> cerulean_city (11,8)
    assert g.state.map_id == 'cerulean_city', g.state.map_id

    # In-game trade in Cerulean: give a MACHOP for an ABRA
    g.state.party.append(Pokemon(66, 20, ot='TESTER', rng=random.Random(9)))
    g.start_overworld('cerulean_city', 5, 15, 'S')
    walk(g, 'down', 1)           # door (5,16) -> cerulean_house (4,7)
    assert g.state.map_id == 'cerulean_house', g.state.map_id
    walk(g, 'left', 3)           # -> (1,7)
    walk(g, 'up', 4)             # -> (1,3)
    press(g, RIGHT)              # face the trader at (2,3)
    press(g, A)
    from ui.party import PartyScene
    from ui.dialogue import DialogueScene as _DS
    n = 0
    while not isinstance(g.scenes.top(), PartyScene) and n < 3000:
        if isinstance(g.scenes.top(), _DS):
            press(g, A)
        else:
            g.tick()
        n += 1
    assert isinstance(g.scenes.top(), PartyScene), 'trade picker opened'
    ps = g.scenes.top()
    machop_idx = [i for i, m in enumerate(g.state.party) if m.dex == 66][0]
    for _ in range(machop_idx):
        press(g, DOWN)           # cursor -> the MACHOP
    assert ps.idx == machop_idx
    press(g, A)
    assert drive(g), 'trade completed'
    dexes = [m.dex for m in g.state.party]
    assert 66 not in dexes and 63 in dexes, dexes
    abra = [m for m in g.state.party if m.dex == 63][0]
    assert abra.ot == 'TRADER' and abra.level == 20
    walk(g, 'down', 4)           # (1,3) -> (1,7)
    walk(g, 'right', 3)          # -> (4,7)
    walk(g, 'down', 1)           # exit warp (4,8) -> cerulean_city (5,17)
    assert g.state.map_id == 'cerulean_city', g.state.map_id
    g.start_overworld('cerulean_city', 11, 8, 'S')

    # cross the south seam into Route 5 (connection cerulean.S <-> route5.N)
    walk(g, 'down', 11)          # (11,8) -> (11,19)
    walk(g, 'down', 1)           # across the seam
    assert g.state.map_id == 'route5', g.state.map_id
    assert (g.state.x, g.state.y) == (5, 0), (g.state.x, g.state.y)

    # Route 5: trigger the sightline lass, then enter the Underground Path house
    g.state.heal_party()        # deterministic win vs the route-5 trainer
    walk(g, 'down', 5)           # (5,0) -> (5,5)
    walk(g, 'right', 3)          # -> (8,5), inside her sight cone
    for _ in range(60):          # exclaim timer (40 ticks) -> battle starts
        g.tick()
    assert isinstance(g.scenes.top(), BattleScene), 'route5 sight battle triggered'
    drive(g)
    assert g.state.flags.get('r5a_done'), 'route5 lass beaten'
    walk(g, 'left', 3)           # back to the path (5,5)
    walk(g, 'down', 13)          # -> (5,18)
    walk(g, 'right', 4)          # -> (9,18), in front of the entrance house
    walk(g, 'up', 1)             # door (9,17) -> underground_path (2,3)
    assert g.state.map_id == 'underground_path', g.state.map_id

    # warp round-trip: underground_path west end -> route5 house door and back
    walk(g, 'left', 1)           # (1,3) -> warp to route5 (9,18)
    assert g.state.map_id == 'route5' and (g.state.x, g.state.y) == (9, 18), \
        (g.state.map_id, g.state.x, g.state.y)
    walk(g, 'up', 1)             # onto the door again -> underground_path (2,3)
    assert g.state.map_id == 'underground_path'
    walk(g, 'right', 12)         # (2,3) -> (14,3) east hole -> route6 (6,6)
    assert g.state.map_id == 'route6', g.state.map_id
    assert (g.state.x, g.state.y) == (6, 6), (g.state.x, g.state.y)

    # Route 6 south seam into Vermilion City (route6.S <-> vermilion_city.N)
    walk(g, 'down', 13)          # (6,6) -> (6,19)
    walk(g, 'down', 1)           # across the seam
    assert g.state.map_id == 'vermilion_city', g.state.map_id
    assert (g.state.x, g.state.y) == (12, 0), (g.state.x, g.state.y)

    # Vermilion mart works
    g.start_overworld('vermilion_mart', 4, 7, 'S')
    walk(g, 'up', 4)
    press(g, UP)
    press(g, A)
    assert drive(g), 'vermilion mart sequence completed'

    # S.S. Anne: board at the pier, get HM01 (Cut) from the captain
    g.start_overworld('vermilion_city', 22, 5, 'N')
    walk(g, 'up', 1)             # pier (22,4) -> ss_anne (6,8)
    assert g.state.map_id == 'ss_anne', g.state.map_id
    walk(g, 'up', 6)             # (6,8) -> (6,2)
    press(g, UP)                 # face the captain at (6,1)
    press(g, A)
    assert drive(g), 'captain sequence completed'
    assert g.state.has_item('hm01') and g.state.flags.get('got_cut')
    walk(g, 'down', 7)           # gangway (6,9) -> vermilion_city (22,5)
    assert g.state.map_id == 'vermilion_city', g.state.map_id

    # HM01 Cut: cut a border tree in Vermilion City (Cascade Badge + HM01 + Cut known)
    g.state.party[0].moves.append({'name': 'Cut', 'pp': 30, 'max_pp': 30})
    spot = find_tile(g, 'vermilion_city', 'tree')
    assert spot, 'vermilion_city has a cuttable tree'
    g.start_overworld('vermilion_city', spot[0], spot[1], spot[2])
    ow = g.scenes.top()
    assert ow.hm_field_possible('hm01')
    ow.use_hm('hm01')
    assert drive(g)
    assert any(f.startswith('cut|vermilion_city|') for f in g.state.flags), 'tree cut in vermilion'

    # Vermilion Gym: Lt. Surge -> Thunder Badge + TM24
    set_level(g.state.party[0], 45)
    g.start_overworld('vermilion_city', 11, 8, 'S')
    walk(g, 'up', 1)             # gym door (11,7) -> vermilion_gym (6,8)
    assert g.state.map_id == 'vermilion_gym', g.state.map_id
    walk(g, 'up', 6)             # -> (6,2)
    press(g, UP)                 # face surge at (6,1)
    press(g, A)
    assert drive(g), 'surge sequence completed'
    assert 'thunder' in g.state.badges, g.state.badges
    assert g.state.flags.get('surge_defeated')
    assert g.state.has_item('tm24')

    # Vermilion east seam into Route 11 (vermilion_city.E <-> route11.W)
    g.start_overworld('vermilion_city', 23, 9, 'E')
    walk(g, 'right', 1)
    assert g.state.map_id == 'route11', g.state.map_id

    # Route 11 east seam into Route 12, then south into Lavender Town
    walk(g, 'right', 11)         # (0,9) -> (11,9)
    walk(g, 'right', 1)          # across the seam
    assert g.state.map_id == 'route12', g.state.map_id
    assert (g.state.x, g.state.y) == (0, 9), (g.state.x, g.state.y)
    walk(g, 'right', 5)          # -> (5,9)
    walk(g, 'down', 10)          # -> (5,19)
    walk(g, 'down', 1)           # south seam into lavender_town
    assert g.state.map_id == 'lavender_town', g.state.map_id
    assert (g.state.x, g.state.y) == (11, 0), (g.state.x, g.state.y)

    # Pokemon Tower: enter from Lavender, beat RIVAL at the top
    set_level(g.state.party[0], 50)
    g.state.heal_party()
    walk(g, 'down', 2)           # (11,0) -> (11,2) (tower roof blocks the direct line)
    walk(g, 'left', 3)           # -> (8,2)
    walk(g, 'down', 7)           # -> (8,9) (west of the tower)
    walk(g, 'right', 3)          # -> (11,9)
    walk(g, 'up', 2)             # -> tower door (11,7) -> pokemon_tower (4,16)
    assert g.state.map_id == 'pokemon_tower', g.state.map_id
    assert (g.state.x, g.state.y) == (4, 16), (g.state.x, g.state.y)
    walk(g, 'up', 14)            # -> (4,2)
    press(g, UP)                 # face rival4 at (4,1)
    press(g, A)
    assert drive(g), 'rival4 sequence completed'
    assert g.state.flags.get('rival4_done'), 'rival4 beaten at the tower top'
    walk(g, 'down', 15)          # (4,2) -> exit warp (4,17) -> lavender_town (11,8)
    assert g.state.map_id == 'lavender_town', g.state.map_id

    # Mr. Fuji's house: HM02 Fly, then FLY back to a visited town
    g.start_overworld('lavender_town', 18, 15, 'S')
    walk(g, 'down', 1)           # door (18,16) -> lavender_house2 (4,7)
    assert g.state.map_id == 'lavender_house2', g.state.map_id
    walk(g, 'right', 4)          # -> (8,7)
    walk(g, 'up', 4)             # -> (8,3)
    walk(g, 'left', 1)           # -> (7,3)
    press(g, LEFT)               # face fuji at (6,3)
    press(g, A)
    assert drive(g), 'fuji sequence completed'
    assert g.state.has_item('hm02') and g.state.flags.get('got_hm02'), 'HM02 Fly received'
    g.state.party[0].moves.append({'name': 'Fly', 'pp': 15, 'max_pp': 15})
    ow = g.scenes.top()
    assert ow.hm_field_possible('hm02')
    ow.use_hm('hm02')
    assert drive(g), 'fly menu chosen'
    assert g.state.map_id in ow.fly_spots, g.state.map_id   # landed in a visited town
    g.start_overworld('lavender_town', 11, 8, 'S')   # resume the Route 10 leg

    # Lavender south seam into Route 10 (lavender_town.S <-> route10.N)
    walk(g, 'down', 11)          # (11,8) -> (11,19)
    walk(g, 'down', 1)           # across the seam
    assert g.state.map_id == 'route10', g.state.map_id
    assert (g.state.x, g.state.y) == (5, 0), (g.state.x, g.state.y)

    # Route 10: walk south into the Rock Tunnel mouth warp
    walk(g, 'down', 17)          # (5,0) -> (5,17) warp -> rock_tunnel (2,5)
    assert g.state.map_id == 'rock_tunnel', g.state.map_id
    assert (g.state.x, g.state.y) == (2, 5), (g.state.x, g.state.y)

    # HM05 Flash: light up Rock Tunnel (Boulder Badge from Pewter + HM05 + Flash known)
    g.state.party[0].moves.append({'name': 'Flash', 'pp': 20, 'max_pp': 20})
    ow = g.scenes.top()
    assert ow.hm_field_possible('hm05')
    ow.use_hm('hm05')
    assert drive(g)
    assert g.state.flags.get('flashed|rock_tunnel'), 'Rock Tunnel lit by Flash'

    # Rock Tunnel: fight the hiker guarding the corridor, then exit east
    g.state.heal_party()
    ow = g.scenes.top()
    ow.encounters.on_step = lambda zone: None   # scripted corridor walk: no wild battles
    walk(g, 'right', 6)          # (2,5) -> (8,5), inside rta's sight cone
    for _ in range(60):          # exclaim timer (40 ticks) -> battle starts
        g.tick()
    assert isinstance(g.scenes.top(), BattleScene), 'rock tunnel sight battle triggered'
    drive(g)
    assert g.state.flags.get('rta_done'), 'tunnel hiker beaten'
    walk(g, 'right', 10)         # (8,5) -> (18,5) warp -> route9 (17,4)
    assert g.state.map_id == 'route9', g.state.map_id
    assert (g.state.x, g.state.y) == (17, 4), (g.state.x, g.state.y)

    # Route 9: fight the bug catcher on the corridor, then west seam to Cerulean
    walk(g, 'left', 9)           # (17,4) -> (8,4), inside r9a's sight cone
    for _ in range(60):
        g.tick()
    assert isinstance(g.scenes.top(), BattleScene), 'route9 sight battle triggered'
    drive(g)
    assert g.state.flags.get('r9a_done'), 'route9 bug catcher beaten'
    walk(g, 'left', 8)           # -> (0,4)
    walk(g, 'left', 1)           # west seam into cerulean_city
    assert g.state.map_id == 'cerulean_city', g.state.map_id
    assert (g.state.x, g.state.y) == (23, 9), (g.state.x, g.state.y)

    # Backtrack: Cerulean -> Route 9 -> Rock Tunnel -> Route 10 -> Lavender
    walk(g, 'right', 1)          # (23,9) -> route9 (0,4)
    assert g.state.map_id == 'route9', g.state.map_id
    assert (g.state.x, g.state.y) == (0, 4), (g.state.x, g.state.y)
    walk(g, 'right', 18)         # -> (18,4) warp -> rock_tunnel (17,5)
    assert g.state.map_id == 'rock_tunnel', g.state.map_id
    assert (g.state.x, g.state.y) == (17, 5), (g.state.x, g.state.y)
    g.scenes.top().encounters.on_step = lambda zone: None   # no wild battles on the scripted corridor
    walk(g, 'left', 16)          # -> (1,5) warp -> route10 (5,16)
    assert g.state.map_id == 'route10', g.state.map_id
    assert (g.state.x, g.state.y) == (5, 16), (g.state.x, g.state.y)
    walk(g, 'up', 16)            # -> (5,0)
    walk(g, 'up', 1)             # north seam -> lavender_town (11,19)
    assert g.state.map_id == 'lavender_town', g.state.map_id
    assert (g.state.x, g.state.y) == (11, 19), (g.state.x, g.state.y)

    # Lavender east seam into Route 8, then east seam into Celadon City
    walk(g, 'up', 10)            # (11,19) -> (11,9)
    walk(g, 'right', 12)         # -> (23,9)
    walk(g, 'right', 1)          # east seam -> route8 (0,9)
    assert g.state.map_id == 'route8', g.state.map_id
    assert (g.state.x, g.state.y) == (0, 9), (g.state.x, g.state.y)
    walk(g, 'right', 11)         # -> (11,9)
    walk(g, 'right', 1)          # east seam -> celadon_city (0,9)
    assert g.state.map_id == 'celadon_city', g.state.map_id
    assert (g.state.x, g.state.y) == (0, 9), (g.state.x, g.state.y)

    # Celadon Gym: Erika -> Rainbow Badge + TM19
    set_level(g.state.party[0], 55)
    g.state.heal_party()
    walk(g, 'right', 11)         # (0,9) -> (11,9)
    walk(g, 'up', 2)             # gym door (11,7) -> celadon_gym (6,8)
    assert g.state.map_id == 'celadon_gym', g.state.map_id
    walk(g, 'up', 6)             # -> (6,2)
    press(g, UP)                 # face erika at (6,1)
    press(g, A)
    assert drive(g), 'erika sequence completed'
    assert 'rainbow' in g.state.badges, g.state.badges
    assert g.state.flags.get('erika_defeated')
    assert g.state.has_item('tm19')
    walk(g, 'down', 7)           # exit warp (6,9) -> celadon_city (11,8)
    assert g.state.map_id == 'celadon_city', g.state.map_id

    # Celadon east seam into Route 7, then east seam into Saffron City
    walk(g, 'down', 1)           # (11,8) -> (11,9)
    walk(g, 'right', 12)         # -> (23,9)
    walk(g, 'right', 1)          # east seam -> route7 (0,9)
    assert g.state.map_id == 'route7', g.state.map_id
    assert (g.state.x, g.state.y) == (0, 9), (g.state.x, g.state.y)
    walk(g, 'right', 11)         # -> (11,9)
    walk(g, 'right', 1)          # east seam -> saffron_city (0,9)
    assert g.state.map_id == 'saffron_city', g.state.map_id
    assert (g.state.x, g.state.y) == (0, 9), (g.state.x, g.state.y)

    # Saffron Gym: Sabrina -> Marsh Badge + TM46
    set_level(g.state.party[0], 60)
    g.state.heal_party()
    walk(g, 'right', 11)         # (0,9) -> (11,9)
    walk(g, 'up', 2)             # gym door (11,7) -> saffron_gym (6,8)
    assert g.state.map_id == 'saffron_gym', g.state.map_id
    walk(g, 'up', 6)             # -> (6,2)
    press(g, UP)                 # face sabrina at (6,1)
    press(g, A)
    assert drive(g), 'sabrina sequence completed'
    assert 'marsh' in g.state.badges, g.state.badges
    assert g.state.flags.get('sabrina_defeated')
    assert g.state.has_item('tm46')
    walk(g, 'down', 7)           # exit warp (6,9) -> saffron_city (11,8)
    assert g.state.map_id == 'saffron_city', g.state.map_id

    # Silph Co. tower: 1F grunt -> 2F grunt + LIFT KEY -> 3F CARD KEY gate ->
    # GIOVANNI boss -> PRESIDENT's MASTER BALL, then back down to Saffron City
    set_level(g.state.party[0], 75)
    g.state.heal_party()
    walk(g, 'down', 10)          # (11,8) -> (11,18)
    walk(g, 'right', 7)          # -> (18,18)
    walk(g, 'up', 2)             # -> (18,16) door -> saffron_silph (4,7)
    assert g.state.map_id == 'saffron_silph', g.state.map_id
    assert (g.state.x, g.state.y) == (4, 7)
    walk(g, 'up', 2)             # -> (4,5)
    walk(g, 'right', 2)          # -> (6,5)
    press(g, RIGHT)              # face grunt1 at (7,5)
    press(g, A)
    assert drive(g), 'silph grunt 1 sequence'
    assert g.state.flags.get('silph_r1_done')
    walk(g, 'left', 2)           # -> (4,5)
    walk(g, 'up', 4)             # stairs -> silph_f2 (4,7)
    assert g.state.map_id == 'silph_f2'
    walk(g, 'up', 2)             # -> (4,5)
    walk(g, 'left', 1)           # -> (3,5)
    press(g, LEFT)               # face grunt2 at (2,5)
    press(g, A)
    assert drive(g), 'silph grunt 2 sequence'
    assert g.state.flags.get('silph_r2_done')
    walk(g, 'right', 5)          # -> (8,5)
    walk(g, 'down', 1)           # -> (8,6)
    press(g, DOWN)               # face the LIFT KEY ball at (8,7)
    press(g, A)
    assert drive(g)
    assert g.state.has_item('lift_key')
    walk(g, 'left', 4)           # -> (4,6)
    walk(g, 'up', 5)             # stairs -> silph_f3 (4,7)
    assert g.state.map_id == 'silph_f3'
    walk(g, 'up', 6)             # -> (4,1) card_gate: locked without the CARD KEY
    assert drive(g)
    assert g.state.map_id == 'silph_f3', 'card gate stays locked without the key'
    walk(g, 'down', 6)           # -> (4,7)
    walk(g, 'up', 3)             # -> (4,4)
    walk(g, 'right', 3)          # -> (7,4)
    press(g, UP)                 # face the scientist at (7,3)
    press(g, A)
    assert drive(g), 'scientist card key sequence'
    assert g.state.flags.get('got_card_key') and g.state.has_item('card_key')
    walk(g, 'left', 3)           # -> (4,4)
    walk(g, 'down', 1)           # -> (4,5)
    walk(g, 'left', 1)           # -> (3,5)
    press(g, LEFT)               # face grunt3 at (2,5)
    press(g, A)
    assert drive(g), 'silph grunt 3 sequence'
    assert g.state.flags.get('silph_r3_done')
    walk(g, 'right', 5)          # -> (8,5)
    walk(g, 'down', 1)           # -> (8,6)
    press(g, DOWN)               # face the ULTRA BALL x3 at (8,7)
    press(g, A)
    assert drive(g)
    assert g.state.count_item('ultra_ball') >= 3
    walk(g, 'left', 4)           # -> (4,6)
    walk(g, 'up', 5)             # card gate opens -> silph_top (4,7)
    assert drive(g)
    assert g.state.map_id == 'silph_top', g.state.map_id
    walk(g, 'up', 5)             # -> (4,2)
    g.state.heal_party()        # fresh for the boss (grunts above wore us down)
    press(g, UP)                 # face GIOVANNI at (4,1)
    press(g, A)
    assert drive(g), 'giovanni (silph) sequence'
    assert g.state.flags.get('giovanni_silph_defeated')
    assert g.state.flags.get('silph_cleared')
    walk(g, 'right', 3)          # -> (7,2)
    press(g, UP)                 # face the PRESIDENT at (7,1)
    press(g, A)
    assert drive(g), 'president sequence'
    assert g.state.flags.get('got_master_ball') and g.state.has_item('master_ball')
    walk(g, 'left', 3)           # -> (4,2)
    walk(g, 'down', 6)           # -> (4,8) -> silph_f3 (4,2)
    assert g.state.map_id == 'silph_f3'
    walk(g, 'down', 6)           # -> silph_f2 (4,2)
    assert g.state.map_id == 'silph_f2'
    walk(g, 'down', 6)           # -> saffron_silph (4,2)
    assert g.state.map_id == 'saffron_silph'
    walk(g, 'down', 6)           # exit -> saffron_city (18,17)
    assert g.state.map_id == 'saffron_city'
    assert (g.state.x, g.state.y) == (18, 17)

    # Backtrack to Celadon, then south: Route 16 -> Route 17 -> Fuchsia City
    g.start_overworld('celadon_city', 11, 8, 'S')
    walk(g, 'down', 11)          # (11,8) -> (11,19)
    walk(g, 'down', 1)           # south seam -> route16 (5,0)
    assert g.state.map_id == 'route16', g.state.map_id
    assert (g.state.x, g.state.y) == (5, 0), (g.state.x, g.state.y)
    walk(g, 'down', 19)          # -> (5,19)
    walk(g, 'down', 1)           # south seam -> route17 (5,0)
    assert g.state.map_id == 'route17', g.state.map_id
    assert (g.state.x, g.state.y) == (5, 0), (g.state.x, g.state.y)
    walk(g, 'down', 19)          # -> (5,19)
    walk(g, 'down', 1)           # south seam -> fuchsia_city (11,0)
    assert g.state.map_id == 'fuchsia_city', g.state.map_id
    assert (g.state.x, g.state.y) == (11, 0), (g.state.x, g.state.y)

    # Fuchsia Gym: Koga -> Soul Badge + TM06
    set_level(g.state.party[0], 65)
    g.state.heal_party()
    walk(g, 'down', 1)           # (11,0) -> (11,1) (gym roof + sign block the direct line)
    walk(g, 'left', 3)           # -> (8,1)
    walk(g, 'down', 7)           # -> (8,8) (west of the gym)
    walk(g, 'right', 3)          # -> (11,8)
    walk(g, 'up', 1)             # gym door (11,7) -> fuchsia_gym (6,8)
    assert g.state.map_id == 'fuchsia_gym', g.state.map_id
    walk(g, 'up', 6)             # -> (6,2)
    press(g, UP)                 # face koga at (6,1)
    press(g, A)
    assert drive(g), 'koga sequence completed'
    assert 'soul' in g.state.badges, g.state.badges
    assert g.state.flags.get('koga_defeated')
    assert g.state.has_item('tm06')
    walk(g, 'down', 7)           # exit warp (6,9) -> fuchsia_city (11,8)
    assert g.state.map_id == 'fuchsia_city', g.state.map_id

    # Safari Zone: pay the warden (¥500 -> 500 steps + 30 safari balls), walk
    # through the north gate into the zone, fight a wild mon, then burn the
    # step counter -> Safari Game over -> warped back to the lobby
    g.state.money = max(g.state.money, 600)
    g.state.heal_party()
    g.start_overworld('fuchsia_city', 18, 15, 'S')
    walk(g, 'down', 1)           # safari door (18,16) -> fuchsia_safari (4,7)
    assert g.state.map_id == 'fuchsia_safari', g.state.map_id
    walk(g, 'up', 5)             # -> (4,2)
    press(g, UP)                 # face the warden at (4,1)
    press(g, A)                  # warden script: menu YES (idx 0)
    assert drive(g), 'safari gate sequence completed'
    assert g.state.flags.get('safari_active'), 'paid entry flag set'
    assert g.state.vars.get('safari_steps') == 500
    assert g.state.count_item('safari_ball') >= 30
    walk(g, 'right', 1)          # -> (5,2)
    walk(g, 'up', 2)             # (5,0) gate warp event -> safari_zone (12,16)
    assert g.state.map_id == 'safari_zone', g.state.map_id
    # walk onto the tall grass until a wild battle triggers, then fight it out
    walk(g, 'up', 2)             # (12,16) -> (12,14) path crossing
    walk(g, 'left', 3)           # -> (9,14), next to the grass patch (4,11)-(9,15)
    battled = False
    for _ in range(60):
        walk(g, 'down', 1)       # -> (9,15) tall grass
        walk(g, 'up', 1)         # -> (9,14) path
        if isinstance(g.scenes.top(), BattleScene):
            battled = True
            break
    assert battled, 'safari wild battle triggered'
    assert drive(g), 'safari battle completed'
    assert g.state.map_id == 'safari_zone'
    # burn the remaining steps (3-step encounter grace after a battle, so the
    # next two steps cannot trigger another battle)
    g.state.vars['safari_steps'] = 2
    walk(g, 'up', 1)
    walk(g, 'down', 1)           # steps hit 0 -> Safari Game over
    assert drive(g), 'safari game-over sequence completed'
    assert g.state.map_id == 'fuchsia_safari', g.state.map_id
    assert not g.state.flags.get('safari_active'), 'safari flag cleared at game over'
    g.start_overworld('fuchsia_city', 11, 8, 'S')

    # Fuchsia east seam into Route 18, then east seam into Cinnabar Island
    walk(g, 'down', 1)           # (11,8) -> (11,9)
    walk(g, 'right', 12)         # -> (23,9)
    walk(g, 'right', 1)          # east seam -> route18 (0,9)
    assert g.state.map_id == 'route18', g.state.map_id
    assert (g.state.x, g.state.y) == (0, 9), (g.state.x, g.state.y)
    walk(g, 'right', 11)         # -> (11,9)
    walk(g, 'right', 1)          # east seam -> cinnabar_island (0,9)
    assert g.state.map_id == 'cinnabar_island', g.state.map_id
    assert (g.state.x, g.state.y) == (0, 9), (g.state.x, g.state.y)

    # Cinnabar Gym: Blaine -> Volcano Badge + TM38
    set_level(g.state.party[0], 70)
    g.state.heal_party()
    walk(g, 'right', 11)         # (0,9) -> (11,9)
    walk(g, 'up', 2)             # gym door (11,7) -> cinnabar_gym (6,8)
    assert g.state.map_id == 'cinnabar_gym', g.state.map_id
    walk(g, 'up', 6)             # -> (6,2)
    press(g, UP)                 # face blaine at (6,1)
    press(g, A)
    assert drive(g), 'blaine sequence completed'
    assert 'volcano' in g.state.badges, g.state.badges
    assert g.state.flags.get('blaine_defeated')
    assert g.state.has_item('tm38')
    walk(g, 'down', 7)           # exit warp (6,9) -> cinnabar_island (11,8)
    assert g.state.map_id == 'cinnabar_island', g.state.map_id

    # Pokemon Mansion: 1F -> 2F (burglar + scientist) -> top floor; catch MEWTWO
    # with the MASTER BALL from Silph Co., then back down to Cinnabar Island
    set_level(g.state.party[0], 78)
    g.state.heal_party()
    walk(g, 'down', 10)          # (11,8) -> (11,18)
    walk(g, 'right', 7)          # -> (18,18)
    walk(g, 'up', 2)             # -> (18,16) door -> cinnabar_mansion (4,7)
    assert g.state.map_id == 'cinnabar_mansion', g.state.map_id
    ow = g.scenes.top()
    ow.encounters.on_step = lambda zone: None   # scripted route: no random battles
    walk(g, 'up', 6)             # stairs -> mansion_f2 (4,7)
    assert g.state.map_id == 'mansion_f2'
    walk(g, 'up', 2)             # -> (4,5)
    walk(g, 'left', 1)           # -> (3,5)
    press(g, LEFT)               # face the burglar at (2,5)
    press(g, A)
    assert drive(g), 'mansion burglar sequence'
    assert g.state.flags.get('mansion_burglar_done')
    walk(g, 'right', 3)          # -> (6,5)
    press(g, RIGHT)              # face the scientist at (7,5)
    press(g, A)
    assert drive(g), 'mansion scientist sequence'
    assert g.state.flags.get('mansion_scientist_done')
    walk(g, 'left', 2)           # -> (4,5)
    walk(g, 'up', 4)             # stairs -> mansion_f3 (4,7)
    assert g.state.map_id == 'mansion_f3'
    assert (g.state.x, g.state.y) == (4, 7)
    g.state.heal_party()        # fresh for the top floor
    # a bulky lead so the MASTER BALL resolves before anything can faint us
    from battle.pokemon import Pokemon as _P
    g.state.party.insert(0, _P(9, 100, ot='TESTER', rng=random.Random(11)))
    g.state.heal_party()
    # force the MEWTWO encounter on the burnt floor and catch it with the MASTER BALL
    ow.encounters.on_step = lambda zone: {'species': 150, 'level': 70, 'weight': 100}
    walk(g, 'up', 1)             # -> (4,6) burnt floor -> wild MEWTWO battle
    assert isinstance(g.scenes.top(), BattleScene) and not g.scenes.top().is_trainer
    n = 0
    while isinstance(g.scenes.top(), BattleScene) and n < 3000:
        bs = g.scenes.top()
        if bs.phase == 'menu':
            press(g, DOWN)       # BAG
            press(g, A)
        elif bs.phase == 'bag':
            if 'master_ball' not in bs.bag_items:
                press(g, B)      # ball already spent; fall back to fighting
                continue
            idx = bs.bag_items.index('master_ball')
            while bs.bag_idx != idx:
                press(g, DOWN)
            press(g, A)          # throw the MASTER BALL (never fails)
        elif bs.phase == 'pokemon':
            mons = bs.player_side.mons
            target = next((i for i, m in enumerate(mons) if not m.fainted and i != bs.player_side.active), None)
            if target is None:
                press(g, B)
            else:
                while bs.party_idx != target:
                    press(g, DOWN)
                press(g, A)
        elif bs.phase == 'msg':
            press(g, A)
        else:
            g.tick()
        n += 1
    assert not isinstance(g.scenes.top(), BattleScene)
    assert 150 in g.state.pokedex_caught, 'MEWTWO caught with the MASTER BALL'
    ow.encounters.on_step = lambda zone: None
    walk(g, 'right', 4)          # (4,6) -> (8,6)
    walk(g, 'up', 3)             # -> (8,3)
    press(g, UP)                 # face scientist3 at (8,2)
    press(g, A)
    assert drive(g), 'mansion scientist b sequence'
    assert g.state.flags.get('mansion_scientist_b_done')
    walk(g, 'left', 4)           # -> (4,3)
    walk(g, 'down', 5)           # -> (4,8) -> mansion_f2 (4,2)
    assert g.state.map_id == 'mansion_f2'
    walk(g, 'down', 6)           # -> cinnabar_mansion (4,2)
    assert g.state.map_id == 'cinnabar_mansion'
    walk(g, 'down', 6)           # exit -> cinnabar_island (18,17)
    assert g.state.map_id == 'cinnabar_island'
    assert (g.state.x, g.state.y) == (18, 17)

    # Viridian Gym: city door gate opens with 7 badges (volcano), lobby north
    # door leads to the gym; Giovanni -> Earth Badge + TM26
    set_level(g.state.party[0], 75)
    g.state.heal_party()
    g.start_overworld('viridian_city', 11, 8, 'S')
    walk(g, 'up', 1)             # door (11,7) -> gate event -> viridian_gym_lobby (5,7)
    assert g.state.map_id == 'viridian_gym_lobby', g.state.map_id
    assert (g.state.x, g.state.y) == (5, 7), (g.state.x, g.state.y)
    walk(g, 'up', 7)             # -> (5,0) north door warp -> viridian_gym (6,8)
    assert g.state.map_id == 'viridian_gym', g.state.map_id
    assert (g.state.x, g.state.y) == (6, 8), (g.state.x, g.state.y)
    walk(g, 'up', 6)             # -> (6,2)
    press(g, UP)                 # face giovanni at (6,1)
    press(g, A)
    assert drive(g), 'giovanni sequence completed'
    assert 'earth' in g.state.badges, g.state.badges
    assert g.state.flags.get('giovanni_defeated')
    assert g.state.has_item('tm26')
    walk(g, 'down', 7)           # exit warp (6,9) -> viridian_gym_lobby (5,7)
    assert g.state.map_id == 'viridian_gym_lobby', g.state.map_id
    walk(g, 'down', 1)           # -> (5,8) warp -> viridian_city (11,8)
    assert g.state.map_id == 'viridian_city', g.state.map_id

    # Route 22 gate (needs earth_badge) -> Indigo Plateau -> Elite Four hall
    set_level(g.state.party[0], 80)
    g.state.heal_party()
    walk(g, 'down', 1)           # (11,8) -> (11,9)
    walk(g, 'right', 12)         # -> (23,9)
    walk(g, 'right', 1)          # east seam -> route22 (0,9)
    assert g.state.map_id == 'route22', g.state.map_id
    assert (g.state.x, g.state.y) == (0, 9), (g.state.x, g.state.y)
    walk(g, 'right', 1)          # -> (1,9), in front of the gate guard at (2,9)
    press(g, RIGHT)
    press(g, A)
    assert drive(g), 'route22 gate opened'
    assert g.state.flags.get('r22_gate_open'), 'earth badge opened the gate'
    walk(g, 'right', 10)         # -> (11,9)
    walk(g, 'right', 1)          # east seam -> indigo_plateau (0,9)
    assert g.state.map_id == 'indigo_plateau', g.state.map_id
    assert (g.state.x, g.state.y) == (0, 9), (g.state.x, g.state.y)
    walk(g, 'right', 11)         # -> (11,9)
    walk(g, 'up', 2)             # hall door (11,7) -> elite_four_hall (6,12)
    assert g.state.map_id == 'elite_four_hall', g.state.map_id
    assert (g.state.x, g.state.y) == (6, 12), (g.state.x, g.state.y)

    # Elite Four gauntlet + Champion (each steps aside after losing).
    # A scripted L100 lead keeps the scripted run deterministic vs elite parties.
    from battle.pokemon import Pokemon as _P
    g.state.party.insert(0, _P(150, 100, ot='TESTER', rng=random.Random(7)))
    for steps, flag in [(1, 'lorelei_defeated'), (2, 'bruno_defeated'), (3, 'agatha_defeated'),
                        (3, 'lance_defeated'), (2, 'champion_defeated')]:
        walk(g, 'up', steps)     # stops when the next elite blocks the carpet
        g.state.heal_party()     # keep the scripted run deterministic vs elite damage
        press(g, UP)
        press(g, A)
        assert drive(g), '%s sequence completed' % flag
        assert g.state.flags.get(flag), flag
    walk(g, 'down', 11)          # (6,2) -> exit warp (6,13) -> indigo_plateau (11,8)
    assert g.state.map_id == 'indigo_plateau', g.state.map_id

    print('PLAYTHROUGH OK: starter=%s badges=%s caught=%d flags=%d' % (
        starter.name, g.state.badges, len(g.state.pokedex_caught), len(g.state.flags)))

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
