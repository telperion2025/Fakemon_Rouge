"""Regression test for Gen-1 turn priority: ball/switch actions (pri 6) must
resolve BEFORE the enemy's move in the same turn. Previously acts sorted
ascending by priority (moves first), so an enemy OHKO fainted the thrower and
the queued ball action was skipped - after the ball item had already been
consumed from the bag (a thrown MASTER BALL could simply vanish)."""
import random
from conftest import press, A, B, DOWN
from battle.engine import BattleScene
from battle.pokemon import Pokemon


def test_ball_resolves_before_enemy_move(game):
    g = game
    # slow, nearly-dead lead; a MASTER BALL in the bag
    lead = Pokemon(10, 5, ot='TESTER', rng=random.Random(1))
    lead.hp = 1
    g.state.party.append(lead)
    g.state.add_item('master_ball', 1)
    # fast, strong wild mon that would OHKO the lead if its move resolved first;
    # pin its moveset to one damaging move so the AI choice is deterministic
    wild = Pokemon(150, 70, ot='WILD', rng=random.Random(2))
    wild.moves = [{'name': 'Psychic', 'pp': 5, 'max_pp': 5}]
    g.start_battle(wild=wild, on_end=lambda won: None)
    assert isinstance(g.scenes.top(), BattleScene) and not g.scenes.top().is_trainer
    n = 0
    while isinstance(g.scenes.top(), BattleScene) and n < 2000:
        bs = g.scenes.top()
        if bs.phase == 'menu':
            press(g, DOWN)       # BAG
            press(g, A)
        elif bs.phase == 'bag':
            assert 'master_ball' in bs.bag_items, 'master ball must still be in the bag'
            idx = bs.bag_items.index('master_ball')
            while bs.bag_idx != idx:
                press(g, DOWN)
            press(g, A)          # throw it
        elif bs.phase == 'msg':
            press(g, A)
        else:
            g.tick()
        n += 1
    assert not isinstance(g.scenes.top(), BattleScene), 'battle ended after the catch'
    assert 150 in g.state.pokedex_caught, \
        'ball resolved before the enemy move (no faint-skipped throw)'
    assert g.state.count_item('master_ball') == 0
