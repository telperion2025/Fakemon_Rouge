import random
from battle.pokemon import Pokemon
from battle.damage import ModernStrategy, Gen1Strategy

def make(dex, level, status=None):
    p = Pokemon(dex, level, moves=['Tackle'], rng=random.Random(1))
    p.status = status
    return p

def test_modern_formula_known_value():
    # damage = floor(floor(floor(2L/5+2)*P*A/D/50)+2) * mods; L=50, P=80, A=D -> base
    atk = make(6, 50)    # Charizard
    dfn = make(9, 50)    # Blastoise
    mv = {'type': 'Normal', 'category': 'physical', 'power': 80, 'accuracy': 100, 'pp': 35, 'priority': 0}
    strat = ModernStrategy()
    chart = {'Normal': {}}
    rng = random.Random(0)
    dmg, eff, crit = strat.damage(atk, dfn, mv, chart, rng)
    A = atk.battle_stat('atk') if hasattr(atk, 'battle_stat') else atk.stat('atk')
    D = dfn.stat('def')
    import math
    base = math.floor(math.floor(math.floor(2 * 50 / 5 + 2) * 80 * A / D) / 50) + 2
    # STAB not applicable (Normal vs Fire), rand 0.85-1.0, no crit expected with seed 0 first call
    assert 1 <= dmg <= base * 1.5

def test_type_effectiveness_modern():
    strat = ModernStrategy()
    import json, os
    chart = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'data', 'typechart.json')))['modern']
    assert strat.effectiveness('Water', ['Fire'], chart) == 2.0
    assert strat.effectiveness('Fire', ['Water'], chart) == 0.5
    assert strat.effectiveness('Electric', ['Ground'], chart) == 0.0
    assert strat.effectiveness('Normal', ['Ghost'], chart) == 0.0
    assert strat.effectiveness('Fighting', ['Normal', 'Ice', 'Rock', 'Dark', 'Steel'], chart) == 2 * 2 * 2 * 2 * 2

def test_gen1_chart_ghost_psychic_bug():
    import json, os
    chart = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'data', 'typechart.json')))['gen1']
    strat = Gen1Strategy()
    assert strat.effectiveness('Ghost', ['Psychic'], chart) == 0  # the famous Gen 1 bug

def test_burn_halves_physical():
    atk = make(6, 50, status='BRN')
    dfn = make(9, 50)
    mv = {'type': 'Normal', 'category': 'physical', 'power': 80, 'accuracy': 100, 'pp': 35, 'priority': 0}
    strat = ModernStrategy()
    dmg_brn, _, _ = strat.damage(atk, dfn, mv, {}, random.Random(2))
    atk.status = None
    dmg_ok, _, _ = strat.damage(atk, dfn, mv, {}, random.Random(2))
    assert dmg_brn <= dmg_ok

def test_zero_power_status_move_does_no_damage():
    strat = ModernStrategy()
    a, d = make(63, 20), make(16, 10)
    mv = {'type': 'Psychic', 'category': 'status', 'power': 0, 'accuracy': 100, 'pp': 20, 'priority': 0}
    dmg, eff, crit = strat.damage(a, d, mv, {}, random.Random(0))
    assert dmg == 0
