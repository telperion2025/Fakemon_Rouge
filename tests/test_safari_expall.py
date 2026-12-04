"""Safari Zone + EXP. All: gate entry (fee/steps/balls), step countdown with
game-over warp, safari battle restrictions (balls only, no running), bait/rock
catch modifiers, and EXP. ALL sharing EXP with benched party members."""
import random
from conftest import press, walk, A, UP
from battle.engine import BattleScene
from battle.pokemon import Pokemon
from battle.capture import CaptureLogic
from overworld.scene import OverworldScene


def drive(g, max_ticks=3000):
    """Advance dialogue/menu scenes (and battles) until idle overworld."""
    from ui.dialogue import DialogueScene
    from ui.menu import MenuScene
    n = 0
    while n < max_ticks:
        top = g.scenes.top()
        if isinstance(top, OverworldScene):
            return True
        if isinstance(top, (DialogueScene, MenuScene)) or (isinstance(top, BattleScene) and top.phase in ('msg', 'menu', 'fight')):
            press(g, A)
        else:
            g.tick()
        n += 1
    return False


def test_gate_entry_grants_steps_balls_and_fee(game):
    g = game
    g.state.money = 1000
    g.start_overworld('fuchsia_safari', 4, 7, 'S')
    ow = g.scenes.top()
    assert isinstance(ow, OverworldScene)
    warden = ow.npcs['warden']
    ow.run_script(list(warden.script))
    assert drive(g), 'warden script completed'
    assert g.state.flags.get('safari_active'), 'safari_active flag set'
    assert g.state.vars.get('safari_steps') == 500
    assert g.state.count_item('safari_ball') == 30
    assert g.state.money == 500, 'fee taken'


def test_gate_refuses_without_money(game):
    g = game
    g.state.money = 100
    g.start_overworld('fuchsia_safari', 4, 7, 'S')
    ow = g.scenes.top()
    ow.run_script(list(ow.npcs['warden'].script))
    assert drive(g)
    assert not g.state.flags.get('safari_active')
    assert g.state.count_item('safari_ball') == 0
    assert g.state.money == 100


def test_gate_warp_event_blocks_unpaid(game):
    g = game
    g.start_overworld('fuchsia_safari', 5, 1, 'N')
    walk(g, 'up', 1)              # (5,0) gate warp -> event script
    assert drive(g)
    assert g.state.map_id == 'fuchsia_safari', 'still in the lobby without paying'
    assert not g.state.flags.get('safari_active')


def test_safari_steps_countdown_and_game_over(game):
    g = game
    g.state.flags['safari_active'] = True
    g.state.vars['safari_steps'] = 2
    g.state.add_item('safari_ball', 30)
    g.start_overworld('safari_zone', 11, 16, 'N')
    assert g.state.map_id == 'safari_zone'
    walk(g, 'up', 1)              # path tile, step 1
    walk(g, 'down', 1)            # step 2 -> out of steps -> game-over script
    assert drive(g), 'game-over sequence completed'
    assert g.state.map_id == 'fuchsia_safari', g.state.map_id
    assert not g.state.flags.get('safari_active')
    assert g.state.count_item('safari_ball') == 0, 'balls confiscated at game over'


def test_safari_battle_restrictions(game):
    g = game
    g.state.flags['safari_active'] = True
    g.state.vars['safari_steps'] = 500
    g.start_overworld('safari_zone', 11, 16, 'N')
    mon = Pokemon(6, 30, ot='TESTER', rng=random.Random(1))
    mon.moves[0] = {'name': 'Tackle', 'pp': 35, 'max_pp': 35}
    g.state.party.append(mon)
    g.state.add_item('poke_ball', 5)
    g.state.add_item('safari_ball', 3)
    g.state.add_item('potion', 2)
    g.start_battle(wild=Pokemon(29, 24, ot='WILD', rng=random.Random(2)))
    bs = g.scenes.top()
    assert isinstance(bs, BattleScene) and bs.in_safari
    bs._build_bag()
    assert bs.bag_items == ['safari_ball'], 'only safari balls in the zone bag'
    bs._use_bag_item('poke_ball')
    assert any("Can't use that" in t for t, _ in bs.msg), bs.msg
    bs._try_run()
    assert any('no running' in t.lower() for t, _ in bs.msg), bs.msg


def test_exp_all_shares_with_benched_mons(game):
    g = game
    m0 = Pokemon(6, 30, ot='TESTER', rng=random.Random(1))
    m0.moves[0] = {'name': 'Tackle', 'pp': 35, 'max_pp': 35}
    m1 = Pokemon(1, 30, ot='TESTER', rng=random.Random(3))
    g.state.party += [m0, m1]
    g.state.add_item('exp_all', 1)
    g.start_battle(wild=Pokemon(16, 5, ot='WILD', rng=random.Random(2)))
    bs = g.scenes.top()
    assert not bs.in_safari
    e1_before = m1.exp
    bs.enemy_side.current.hp = 1
    bs._do_move(bs.player_side, bs.enemy_side, 0)     # m0 fights, m1 benched
    assert m1.exp > e1_before, 'EXP. ALL gave the benched mon a share'


def test_exp_all_off_by_default(game):
    g = game
    m0 = Pokemon(6, 30, ot='TESTER', rng=random.Random(1))
    m0.moves[0] = {'name': 'Tackle', 'pp': 35, 'max_pp': 35}
    m1 = Pokemon(1, 30, ot='TESTER', rng=random.Random(3))
    g.state.party += [m0, m1]
    g.start_battle(wild=Pokemon(16, 5, ot='WILD', rng=random.Random(2)))
    bs = g.scenes.top()
    e1_before = m1.exp
    bs.enemy_side.current.hp = 1
    bs._do_move(bs.player_side, bs.enemy_side, 0)
    assert m1.exp == e1_before, 'no EXP. ALL -> benched mon gets nothing'


def test_bait_raises_catch_rate_rock_lowers_it():
    cl = CaptureLogic(nostalgia=False)

    def caught_count(baited, rocked):
        n = 0
        for i in range(300):
            m = Pokemon(129, 30, ot='W', rng=random.Random(1))   # catch_rate 255 species
            if baited:
                m._baited = True
            if rocked:
                m._rocked = True
            c, _w, _msg = cl.attempt(m, 'safari_ball', random.Random(100 + i))
            n += bool(c)
        return n

    plain = caught_count(False, False)
    bait = caught_count(True, False)
    rock = caught_count(False, True)
    assert bait > plain > rock, (bait, plain, rock)
