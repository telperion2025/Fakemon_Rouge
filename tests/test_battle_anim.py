"""Battle animations (doc 7 BATTLE ANIM option): entry slide-in, attack lunge,
white hit-flash + shake, faint sink, pokeball throw/wobble, HP-bar tick-down.
Animations run concurrently with text (they never block message advance, so the
scripted playthrough tick budget is unchanged) and must respect battle_anim=OFF."""
import random
from battle.pokemon import Pokemon


def start_wild(game, anim=True, wild_hp=None):
    game.state.options['battle_anim'] = anim
    mon = Pokemon(6, 20, ot='TESTER', rng=random.Random(1))
    mon.moves[0] = {'name': 'Tackle', 'pp': 35, 'max_pp': 35}   # 100% acc, always hits
    game.state.party.append(mon)
    w = Pokemon(16, 5, ot='WILD', rng=random.Random(2))
    if wild_hp is not None:
        w.hp = wild_hp
    game.start_battle(wild=w)
    return game.scenes.top()


def test_slide_in_at_battle_start(game):
    bs = start_wild(game, anim=True)
    assert bs.anim_on and bs.slide > 0
    for _ in range(25):
        bs.update(1 / 60)
    assert bs.slide == 0


def test_anim_off_disables_everything(game):
    bs = start_wild(game, anim=False)
    assert not bs.anim_on and bs.slide == 0
    bs._do_move(bs.player_side, bs.enemy_side, 0)
    assert bs.lunge == 0 and bs.flash == 0 and bs.shake == 0
    assert bs.faint_anim is None


def test_move_triggers_lunge_flash_shake(game):
    bs = start_wild(game, anim=True)
    bs._do_move(bs.player_side, bs.enemy_side, 0)
    assert bs.lunge > 0
    assert bs.flash > 0 and bs._flash_target == 'enemy'
    assert bs.shake > 0 and bs._shake_target == 'enemy'
    for _ in range(30):
        bs.update(1 / 60)
    assert bs.lunge == 0 and bs.flash == 0 and bs.shake == 0
    # render while the flash is active (white-silhouette path) must not crash
    bs._do_move(bs.player_side, bs.enemy_side, 0)
    for _ in range(4):
        bs.update(1 / 60)
        bs.render(game.renderer)


def test_hp_bar_ticks_down_to_actual(game):
    bs = start_wild(game, anim=True)
    emon = bs.enemy_side.current
    bs._do_move(bs.player_side, bs.enemy_side, 0)
    actual = emon.hp / emon.max_hp()
    assert bs._hp_disp['enemy'] > actual          # bar still high right after the hit
    for _ in range(300):
        bs.update(1 / 60)
    assert abs(bs._hp_disp['enemy'] - actual) < 0.02   # converges to the real value


def test_faint_sink_animation(game):
    bs = start_wild(game, anim=True, wild_hp=1)
    bs._do_move(bs.player_side, bs.enemy_side, 0)
    assert bs.enemy_side.current.fainted
    assert bs.faint_anim is not None and bs.faint_anim['side'] == 'enemy'
    for _ in range(30):
        bs.update(1 / 60)
    assert bs.faint_anim is None
    bs.render(game.renderer)     # render after the sink anim cleared


def test_catch_animation_throw_and_wobble(game):
    game.state.options['battle_anim'] = True
    game.state.party.append(Pokemon(6, 20, ot='TESTER', rng=random.Random(1)))
    game.state.add_item('poke_ball', 3)
    game.start_battle(wild=Pokemon(16, 5, ot='WILD', rng=random.Random(2)))
    bs = game.scenes.top()
    bs._do_ball(bs.player_side, 'poke_ball')
    assert bs.catch_anim > 0
    for _ in range(3):           # ball mid-flight / wobbling: renders fine
        bs.update(1 / 60)
        bs.render(game.renderer)
    for _ in range(80):
        bs.update(1 / 60)
    assert bs.catch_anim == 0
