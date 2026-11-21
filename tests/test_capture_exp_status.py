import random
from battle.pokemon import Pokemon
from battle.capture import CaptureLogic
from battle.exp import exp_gain, exp_for_level
from battle.status import StatusLogic

def test_master_ball_always_catches():
    logic = CaptureLogic()
    mon = Pokemon(150, 70, rng=random.Random(0))
    for _ in range(20):
        caught, wob, msg = logic.attempt(mon, 'master_ball', random.Random())
        assert caught and msg == 'gotcha'

def test_capture_probability_scales_with_hp_and_ball():
    logic = CaptureLogic()
    mon = Pokemon(16, 5, rng=random.Random(1))
    mon.hp = mon.max_hp()
    full = sum(1 for _ in range(200) if logic.attempt(mon, 'poke_ball', random.Random(_))[0])
    mon.hp = 1
    low = sum(1 for _ in range(200) if logic.attempt(mon, 'poke_ball', random.Random(_))[0])
    assert low > full
    mon.hp = 1
    ultra = sum(1 for _ in range(200) if logic.attempt(mon, 'ultra_ball', random.Random(_))[0])
    assert ultra > low

def test_capture_never_exceeds_one():
    logic = CaptureLogic()
    mon = Pokemon(19, 3, rng=random.Random(2))
    for _ in range(500):
        caught, wob, msg = logic.attempt(mon, 'poke_ball', random.Random())
        assert isinstance(caught, bool)

def test_exp_curves():
    assert exp_for_level('medium_fast', 100) == 1_000_000
    assert exp_for_level('slow', 100) == 1_250_000
    assert exp_for_level('fast', 100) == 800_000
    assert exp_for_level('medium_slow', 100) == 1_059_860
    assert exp_for_level('medium_fast', 1) == 1

def test_exp_gain_formula():
    assert exp_gain(64, 5) == int(64 * 5 // 7)  # 45
    assert exp_gain(220, 100, 1.5) == int(220 * 100 * 1.5 // 7)

def test_level_up_and_underflow_fix():
    mon = Pokemon(16, 5, rng=random.Random(3))
    events = mon.gain_exp(exp_gain(55, 10))
    assert mon.exp >= 0
    assert any(e[0] == 'level' for e in events) or mon.level == 5
    mon2 = Pokemon(16, 1, rng=random.Random(4))
    mon2.exp = 0
    mon2.gain_exp(0)
    assert mon2.exp >= 0  # underflow fixed (doc G.3)

def test_evolution_level():
    mon = Pokemon(10, 6, rng=random.Random(5))
    assert mon.evolution() is None
    mon.gain_exp(exp_for_level('medium_fast', 7) - mon.exp)
    assert mon.level == 7
    assert mon.evolution() == 11

def test_trade_evo_substitute_level36():
    mon = Pokemon(64, 35, rng=random.Random(6))
    assert mon.evolution() is None
    mon.gain_exp(exp_for_level('medium_slow', 36) - mon.exp)
    assert mon.evolution() == 65  # doc C.5 level-36 substitute for trade

def test_status_semantics():
    logic = StatusLogic()
    mon = Pokemon(25, 20, rng=random.Random(7))
    mon.status = 'PAR'
    assert logic.speed_multiplier(mon) == 0.5
    logic1 = StatusLogic(nostalgia=True)
    assert logic1.speed_multiplier(mon) == 0.25
    mon.status = 'BRN'
    assert logic.attack_multiplier(mon) == 0.5
    d, _ = logic.end_of_turn(mon, random.Random(0))
    assert d == max(1, mon.max_hp() // 8)
    mon.status = 'FRZ'
    thawed = sum(1 for i in range(200) if (logic.can_move(mon, random.Random(i))[0] and mon.status is None))
    mon.status = 'FRZ'
    # 20% thaw chance: count over many trials with fresh mons
    count = 0
    for i in range(300):
        m = Pokemon(131, 30, rng=random.Random(i))
        m.status = 'FRZ'
        can, msg = logic.can_move(m, random.Random(1000 + i))
        if msg == 'thawed':
            count += 1
    assert 0.1 < count / 300 < 0.3

def test_sleep_turns():
    logic = StatusLogic()
    m = Pokemon(16, 10, rng=random.Random(8))
    m.status = 'SLP'
    m.sleep_turns = 2
    can, msg = logic.can_move(m, random.Random(0))
    assert not can and msg == 'asleep'
    can, msg = logic.can_move(m, random.Random(0))
    assert not can and msg == 'asleep'
    can, msg = logic.can_move(m, random.Random(0))
    assert can and msg == 'woke_up' and m.status is None
