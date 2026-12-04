"""Silph Co. tower + Pokemon Mansion interiors: multi-floor stair warps, the
CARD KEY-gated top floor (event-gated stairs), the GIOVANNI boss + PRESIDENT's
MASTER BALL reward, and the mansion's burnt-floor wild-encounter zone with a
catchable MEWTWO slot on the top floor (interior:mansion_floor tile)."""
import random
from conftest import press, walk, A, B, UP, DOWN, LEFT, RIGHT
from battle.engine import BattleScene
from overworld.scene import OverworldScene
from ui.dialogue import DialogueScene
from ui.menu import MenuScene
from ui.shop import ShopScene
from ui.pc import PCScene


def set_level(mon, level):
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
                mon = top.player_side.current
                best = max(range(len(mon.moves)),
                           key=lambda i: g.data.move(mon.moves[i]['name'])['power'] if mon.moves[i]['pp'] > 0 else -1)
                top.move_idx = best
                press(g, A)
            elif top.phase == 'pokemon':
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


def test_silph_tower(game):
    g = game
    from battle.pokemon import Pokemon
    g.state.party.append(Pokemon(9, 20, ot='TESTER', rng=random.Random(1)))   # water type: beats Ground
    set_level(g.state.party[0], 80)
    g.state.heal_party()
    g.start_overworld('saffron_silph', 4, 7, 'S')
    # 1F grunt
    walk(g, 'up', 2)             # -> (4,5)
    walk(g, 'right', 2)          # -> (6,5)
    press(g, RIGHT)              # face grunt1 at (7,5)
    press(g, A)
    assert drive(g), 'silph grunt 1 sequence'
    assert g.state.flags.get('silph_r1_done')
    # stairs up -> 2F
    walk(g, 'left', 2)           # -> (4,5)
    walk(g, 'up', 4)             # -> (4,1) stairs -> silph_f2 (4,7)
    assert g.state.map_id == 'silph_f2'
    assert (g.state.x, g.state.y) == (4, 7)
    # 2F grunt
    walk(g, 'up', 2)             # -> (4,5)
    walk(g, 'left', 1)           # -> (3,5)
    press(g, LEFT)               # face grunt2 at (2,5)
    press(g, A)
    assert drive(g), 'silph grunt 2 sequence'
    assert g.state.flags.get('silph_r2_done')
    # LIFT KEY ball at (8,7)
    walk(g, 'right', 5)          # -> (8,5)
    walk(g, 'down', 1)           # -> (8,6)
    press(g, DOWN)               # face the ball at (8,7)
    press(g, A)
    assert drive(g)
    assert g.state.has_item('lift_key')
    # stairs up -> 3F
    walk(g, 'left', 4)           # -> (4,6)
    walk(g, 'up', 5)             # -> (4,1) -> silph_f3 (4,7)
    assert g.state.map_id == 'silph_f3'
    assert (g.state.x, g.state.y) == (4, 7)
    # the way up is locked without the CARD KEY
    walk(g, 'up', 6)             # -> (4,1) card_gate event (no warp)
    assert drive(g)
    assert g.state.map_id == 'silph_f3', 'gate must stay locked without the CARD KEY'
    assert not g.state.flags.get('got_card_key')
    walk(g, 'down', 6)           # -> (4,7)
    # the lab scientist hands over the CARD KEY
    walk(g, 'up', 3)             # -> (4,4)
    walk(g, 'right', 3)          # -> (7,4)
    press(g, UP)                 # face scientist at (7,3)
    press(g, A)
    assert drive(g), 'scientist card key sequence'
    assert g.state.flags.get('got_card_key') and g.state.has_item('card_key')
    # 3F grunt
    walk(g, 'left', 3)           # -> (4,4)
    walk(g, 'down', 1)           # -> (4,5)
    walk(g, 'left', 1)           # -> (3,5)
    press(g, LEFT)               # face grunt3 at (2,5)
    press(g, A)
    assert drive(g), 'silph grunt 3 sequence'
    assert g.state.flags.get('silph_r3_done')
    # ULTRA BALL x3 at (8,7)
    walk(g, 'right', 5)          # -> (8,5)
    walk(g, 'down', 1)           # -> (8,6)
    press(g, DOWN)
    press(g, A)
    assert drive(g)
    assert g.state.count_item('ultra_ball') >= 3
    # gate opens now -> top floor
    walk(g, 'left', 4)           # -> (4,6)
    walk(g, 'up', 5)             # -> (4,1) card_gate -> warp silph_top (4,7)
    assert drive(g)
    assert g.state.map_id == 'silph_top', g.state.map_id
    assert (g.state.x, g.state.y) == (4, 7)
    # GIOVANNI boss
    walk(g, 'up', 5)             # -> (4,2)
    press(g, UP)                 # face giovanni at (4,1)
    press(g, A)
    assert drive(g), 'giovanni (silph) sequence'
    assert g.state.flags.get('giovanni_silph_defeated')
    assert g.state.flags.get('silph_cleared')
    # PRESIDENT's MASTER BALL reward
    walk(g, 'right', 3)          # -> (7,2)
    press(g, UP)                 # face president at (7,1)
    press(g, A)
    assert drive(g), 'president sequence'
    assert g.state.flags.get('got_master_ball')
    assert g.state.count_item('master_ball') == 1
    # TM36 ball at (1,7)
    walk(g, 'left', 3)           # -> (4,2)
    walk(g, 'down', 4)           # -> (4,6)
    walk(g, 'left', 3)           # -> (1,6)
    press(g, DOWN)               # face the ball at (1,7)
    press(g, A)
    assert drive(g)
    assert g.state.has_item('tm36')
    # ride the stairs all the way back down to Saffron City
    walk(g, 'right', 3)          # -> (4,6)
    walk(g, 'down', 2)           # -> (4,8) -> silph_f3 (4,2)
    assert g.state.map_id == 'silph_f3'
    walk(g, 'down', 6)           # -> (4,8) -> silph_f2 (4,2)
    assert g.state.map_id == 'silph_f2'
    walk(g, 'down', 6)           # -> (4,8) -> saffron_silph (4,2)
    assert g.state.map_id == 'saffron_silph'
    walk(g, 'down', 6)           # -> (4,8) exit -> saffron_city (18,17)
    assert g.state.map_id == 'saffron_city'
    assert (g.state.x, g.state.y) == (18, 17)


def test_pokemon_mansion(game):
    g = game
    from battle.pokemon import Pokemon
    g.state.party.append(Pokemon(9, 20, ot='TESTER', rng=random.Random(1)))
    set_level(g.state.party[0], 75)
    g.state.heal_party()
    g.state.add_item('master_ball', 1)
    g.start_overworld('cinnabar_mansion', 4, 7, 'S')
    ow = g.scenes.top()
    ow.encounters.on_step = lambda zone: None   # scripted route: no random battles
    m = ow.world.get_map('cinnabar_mansion')
    assert m.encounter_zone(1, 3) is not None    # burnt patch carries the mansion zone
    assert m.encounter_zone(1, 3)['rate'] == 25
    assert m.encounter_zone(4, 7) is None        # plain floor: no encounters
    # stairs up -> 2F
    walk(g, 'up', 6)             # -> (4,1) -> mansion_f2 (4,7)
    assert g.state.map_id == 'mansion_f2'
    assert (g.state.x, g.state.y) == (4, 7)
    # burglar
    walk(g, 'up', 2)             # -> (4,5)
    walk(g, 'left', 1)           # -> (3,5)
    press(g, LEFT)               # face burglar at (2,5)
    press(g, A)
    assert drive(g), 'mansion burglar sequence'
    assert g.state.flags.get('mansion_burglar_done')
    # scientist
    walk(g, 'right', 3)          # -> (6,5)
    press(g, RIGHT)              # face scientist at (7,5)
    press(g, A)
    assert drive(g), 'mansion scientist sequence'
    assert g.state.flags.get('mansion_scientist_done')
    # TM29 ball at (1,7) (detour around the burglar's tile at (2,5))
    walk(g, 'left', 2)           # -> (4,5)
    walk(g, 'down', 1)           # -> (4,6)
    walk(g, 'left', 3)           # -> (1,6)
    press(g, DOWN)               # face the ball at (1,7)
    press(g, A)
    assert drive(g)
    assert g.state.has_item('tm29')
    # stairs up -> top floor
    walk(g, 'right', 3)          # -> (4,6)
    walk(g, 'up', 5)             # -> (4,1) -> mansion_f3 (4,7)
    assert g.state.map_id == 'mansion_f3'
    assert (g.state.x, g.state.y) == (4, 7)
    # force the MEWTWO encounter on the burnt floor and catch it with the MASTER BALL
    ow.encounters.on_step = lambda zone: {'species': 150, 'level': 70, 'weight': 100}
    walk(g, 'up', 1)             # -> (4,6) burnt floor -> wild battle
    assert isinstance(g.scenes.top(), BattleScene), 'wild battle on the burnt floor'
    bs = g.scenes.top()
    assert not bs.is_trainer and bs.wild.dex == 150 and bs.wild.level == 70
    n = 0
    while isinstance(g.scenes.top(), BattleScene) and n < 3000:
        bs = g.scenes.top()
        if bs.phase == 'menu':
            press(g, DOWN)       # BAG
            press(g, A)
        elif bs.phase == 'bag':
            idx = bs.bag_items.index('master_ball')
            while bs.bag_idx != idx:
                press(g, DOWN)
            press(g, A)          # throw the MASTER BALL
        elif bs.phase == 'msg':
            press(g, A)
        else:
            g.tick()
        n += 1
    assert not isinstance(g.scenes.top(), BattleScene)
    assert 150 in g.state.pokedex_caught, 'MEWTWO caught with the MASTER BALL'
    assert g.state.count_item('master_ball') == 0
    ow.encounters.on_step = lambda zone: None
    # top-floor scientist
    walk(g, 'right', 4)          # (4,6) -> (8,6)
    walk(g, 'up', 3)             # -> (8,3)
    press(g, UP)                 # face scientist3 at (8,2)
    press(g, A)
    assert drive(g), 'mansion scientist b sequence'
    assert g.state.flags.get('mansion_scientist_b_done')
    # back down to Cinnabar Island
    walk(g, 'left', 4)           # -> (4,3)
    walk(g, 'down', 5)           # -> (4,8) -> mansion_f2 (4,2)
    assert g.state.map_id == 'mansion_f2'
    walk(g, 'down', 6)           # -> (4,8) -> cinnabar_mansion (4,2)
    assert g.state.map_id == 'cinnabar_mansion'
    walk(g, 'down', 6)           # -> (4,8) exit -> cinnabar_island (18,17)
    assert g.state.map_id == 'cinnabar_island'
    assert (g.state.x, g.state.y) == (18, 17)
