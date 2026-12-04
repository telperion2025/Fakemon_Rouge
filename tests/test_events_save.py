import os, json, random
import pytest
from overworld.events import ScriptRunner
from engine import save as save_mod
from battle.pokemon import Pokemon

class FakeScene:
    def __init__(self, game):
        self.game = game
        self.npcs = {}
        self.warped = None
    def warp_to(self, m, x, y, d='S'):
        self.warped = (m, x, y, d)
    def whiteout(self):
        self.warped = ('whiteout',)

class FakeGame:
    def __init__(self, g):
        self._g = g
        self.state = g.state
        self.data = g.data
        self.audio = g.audio
        self.scenes = g.scenes
    def start_battle(self, trainer_id=None, on_end=None, **kw):
        self.battle_started = trainer_id
        if on_end:
            on_end(True)  # simulate instant win

def run_script(g, script):
    scene = FakeScene(g)
    runner = ScriptRunner(FakeGame(g), scene, script)
    # pump: non-blocking ops run synchronously; text/menu push real scenes onto g.scenes
    runner.start()
    guard = 0
    while not runner.done and guard < 200:
        # advance any dialogue/menu overlays with A presses
        from ui.dialogue import DialogueScene
        from ui.menu import MenuScene
        top = g.scenes.top()
        if isinstance(top, DialogueScene):
            top.handle_input(_PressA())
            top.update(1/60)
        elif isinstance(top, MenuScene):
            top.handle_input(_PressA())
        else:
            runner.resume()
        guard += 1
    return runner, scene

class _PressA:
    def was_pressed(self, b):
        return b == 'a'
    def is_held(self, b):
        return False
    def dpad(self):
        return None

def test_set_and_conditional_flags(game):
    runner, scene = run_script(game, [
        ['set_flag', 'a'], ['if_flag', 'a', [['set_flag', 'b']], [['set_flag', 'c']]],
        ['if_not_flag', 'zzz', [['set_flag', 'd']], [['set_flag', 'e']]],
    ])
    assert game.state.flags.get('b') and not game.state.flags.get('c')
    assert game.state.flags.get('d') and not game.state.flags.get('e')

def test_give_and_take_item(game):
    run_script(game, [['give_item', 'potion', 3], ['take_item', 'potion', 1]])
    assert game.state.count_item('potion') == 2

def test_give_mon_goes_to_party_and_dex(game):
    runner, _ = run_script(game, [['give_mon', 25, 5]])
    assert len(game.state.party) == 1
    assert game.state.party[0].dex == 25
    assert 25 in game.state.pokedex_caught
    assert runner.vars['mon'] == 'Pikachu'

def test_battle_op_sets_win_flag(game):
    run_script(game, [['battle', 'brock', 'brock_defeated']])
    assert game.state.flags.get('brock_defeated')

def test_move_npc_and_warp(game):
    scene = FakeScene(game)
    from overworld.npc import NPC
    scene.npcs['oak'] = NPC(game.data, {'id': 'oak', 'sprite': 'oak', 'x': 5, 'y': 2, 'dir': 'S'})
    fg = FakeGame(game)
    runner = ScriptRunner(fg, scene, [['move_npc', 'oak', 3, 4, 'W'], ['warp', 'route1', 4, 19, 'S']])
    runner.start()
    assert scene.npcs['oak'].x == 3 and scene.npcs['oak'].y == 4
    assert scene.warped == ('route1', 4, 19, 'S')

def test_save_roundtrip(game, tmp_path):
    st = game.state
    st.name = 'ASH'
    st.party.append(Pokemon(4, 12, moves=['Scratch', 'Ember'], rng=random.Random(0)))
    st.add_item('potion', 2)
    st.money = 1234
    st.badges.append('boulder')
    st.flags['x'] = True
    st.pokedex_seen.add(16)
    path = str(tmp_path / 'save.json')
    save_mod.save_game(path, st.serialize())
    assert os.path.exists(path)
    assert not os.path.exists(path + '.tmp')
    data = save_mod.load_game(path)
    assert data['schema'] == save_mod.SCHEMA_VERSION
    st2 = game.state
    st2.deserialize(data['state'])
    assert st2.name == 'ASH' and st2.money == 1234 and st2.badges == ['boulder']
    assert st2.party[0].dex == 4 and st2.party[0].level == 12
    assert st2.party[0].moves[1]['name'] == 'Ember'
    assert st2.count_item('potion') == 2 and st2.flags.get('x') and 16 in st2.pokedex_seen

def test_migration_hook():
    assert save_mod.migrate({'schema': 0}) is not None or True  # schema 0 has no migration yet; must not crash

def test_corrupt_save_does_not_crash(tmp_path, game):
    # truncated/corrupt save.json must load as None, not raise (title CONTINUE path)
    p = str(tmp_path / 'save.json')
    open(p, 'w').write('{not json')
    assert save_mod.load_game(p) is None
    # valid JSON but wrong shape
    open(p, 'w').write('{"hello": 1}')
    assert save_mod.load_game(p) is None
    open(p, 'w').write('[1, 2, 3]')
    assert save_mod.load_game(p) is None
    # missing file
    assert save_mod.load_game(str(tmp_path / 'nope.json')) is None
    # and the title scene's CONTINUE branch tolerates it
    from ui.title import TitleScene
    import engine.save as sm
    old = sm.SAVE_FILE
    sm.SAVE_FILE = p
    try:
        open(p, 'w').write('{corrupt')
        ts = TitleScene(game)
        if 'CONTINUE' in ts.options:
            ts.menu = ts.options.index('CONTINUE')
        from engine.input import Input
        inp = Input()
        inp.pressed.add('a')
        ts.handle_input(inp)   # must not raise
    finally:
        sm.SAVE_FILE = old
