"""HM field use: Cut (trees -> stumps), Strength (boulders), Flash (cave light),
Fly (visited-town warp), Surf gating already covered. Badge + knowing the move
are required (badges.json 'hm' links). Field tile changes persist via flags."""
import random
from conftest import press, walk, A, UP
from battle.pokemon import Pokemon
from overworld.scene import OverworldScene
from ui.dialogue import DialogueScene
from ui.menu import MenuScene


def drive(g, max_ticks=2000):
    from battle.engine import BattleScene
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


def give_hm_party(g, move):
    mon = Pokemon(6, 40, ot='TESTER', rng=random.Random(1))
    mon.moves[0] = {'name': move, 'pp': 30, 'max_pp': 30}
    g.state.party.append(mon)
    return mon


def find_tile(g, map_id, tile_name, walkable_neighbor=True):
    """Find (x, y, dir) of a tile with the given name that has a walkable neighbour."""
    if not isinstance(g.scenes.top(), OverworldScene):
        g.start_overworld(map_id, 5, 5, 'S')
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
                            props = m.props_at(nx, ny)
                            if not props.get('solid') and not props.get('water') and not m.warp_at(nx, ny):
                                return nx, ny, {'N': 'S', 'S': 'N', 'W': 'E', 'E': 'W'}[d]  # stand at neighbour, face tile
    return None


def test_cut_tree(game):
    g = game
    g.state.add_item('hm01', 1)
    g.state.badges.append('cascade')
    give_hm_party(g, 'Cut')
    spot = find_tile(g, 'route1', 'tree')
    assert spot, 'route1 has a cuttable tree with a walkable neighbour'
    x, y, face = spot
    g.start_overworld('route1', x, y, face)
    ow = g.scenes.top()
    assert ow.hm_field_possible('hm01')
    # the faced tile is a tree
    mid, fx, fy = ow._faced_cell()
    assert any((t := ow.world.get_map(mid).tile_at(ln, fx, fy)) and t[1] == 'tree' for ln in ow.world.get_map(mid).layers)
    ow.use_hm('hm01')
    assert drive(g)
    assert any(f.startswith('cut|route1|') for f in g.state.flags), 'cut flag persisted'
    m = ow.world.get_map('route1')
    assert any((t := m.tile_at(ln, fx, fy)) and t[1] == 'stump' for ln in m.layers), 'tree became a stump'
    # and the tile is now walkable
    assert not m.props_at(fx, fy).get('solid')


def test_cut_requires_badge(game):
    g = game
    g.state.add_item('hm01', 1)
    give_hm_party(g, 'Cut')
    spot = find_tile(g, 'route1', 'tree')
    x, y, face = spot
    g.start_overworld('route1', x, y, face)
    ow = g.scenes.top()
    assert not ow.hm_field_possible('hm01'), 'no cascade badge -> not field-usable'
    ow.use_hm('hm01')
    assert drive(g)
    assert not any(f.startswith('cut|') for f in g.state.flags)


def test_strength_boulder(game):
    g = game
    g.state.add_item('hm04', 1)
    g.state.badges.append('rainbow')
    give_hm_party(g, 'Strength')
    g.start_overworld('mt_moon', 20, 4, 'N')   # boulder at (20,3)
    ow = g.scenes.top()
    assert ow.hm_field_possible('hm04')
    m = ow.world.get_map('mt_moon')
    assert any((t := m.tile_at(ln, 20, 3)) and t[1] == 'boulder' for ln in m.layers)
    ow.use_hm('hm04')
    assert drive(g)
    assert 'str|mt_moon|20|3' in g.state.flags
    assert not any((t := m.tile_at(ln, 20, 3)) and t[1] == 'boulder' for ln in m.layers), 'boulder moved aside'
    assert not m.props_at(20, 3).get('solid'), 'tile walkable now'


def test_flash_lights_cave(game):
    g = game
    g.state.add_item('hm05', 1)
    g.state.badges.append('boulder')
    give_hm_party(g, 'Flash')
    g.start_overworld('rock_tunnel', 10, 5, 'S')
    ow = g.scenes.top()
    m = ow.world.get_map('rock_tunnel')
    assert m.mdef['tileset'] == 'cave'
    g.renderer.clear(0)
    g.scenes.render(g.renderer)
    dark = g.renderer.buffer.get_at((159, 10))   # far corner from the player
    assert dark == __import__('pygame').Color(6, 6, 26, 255), 'cave is dark without Flash'
    ow.use_hm('hm05')
    assert drive(g)
    assert g.state.flags.get('flashed|rock_tunnel')
    g.renderer.clear(0)
    g.scenes.render(g.renderer)
    dark2 = g.renderer.buffer.get_at((159, 10))
    assert dark2 != __import__('pygame').Color(6, 6, 26, 255), 'Flash lit the whole cave'


def test_flash_refused_outdoors(game):
    g = game
    g.state.add_item('hm05', 1)
    g.state.badges.append('boulder')
    give_hm_party(g, 'Flash')
    g.start_overworld('route1', 5, 5, 'S')
    ow = g.scenes.top()
    ow.use_hm('hm05')
    assert drive(g)
    assert not any(f.startswith('flashed|') for f in g.state.flags)


def test_fly_to_visited_town(game):
    g = game
    g.state.add_item('hm02', 1)
    g.state.badges.append('thunder')
    give_hm_party(g, 'Fly')
    g.start_overworld('pewter_city', 11, 8, 'S')
    ow = g.scenes.top()
    ow.on_arrive()                      # records pewter_city as visited
    assert 'pewter_city' in g.state.vars.get('fly_towns', [])
    assert ow.hm_field_possible('hm02')
    ow.use_hm('hm02')
    top = g.scenes.top()
    assert isinstance(top, MenuScene), 'fly menu opened'
    assert any('Pewter' in o for o in top.options)
    press(g, A)                         # fly to the first listed town
    for _ in range(10):
        g.tick()
    assert g.state.map_id == 'pewter_city', g.state.map_id
    assert not isinstance(g.scenes.top(), MenuScene)


def test_surf_gate_still_works(game):
    g = game
    give_hm_party(g, 'Surf')
    g.start_overworld('cerulean_city', 10, 14, 'S')
    ow = g.scenes.top()
    m = ow.world.get_map('cerulean_city')
    # find a water tile
    spot = None
    for y in range(m.mdef['height']):
        for x in range(m.mdef['width']):
            if m.props_at(x, y).get('water'):
                spot = (x, y)
    assert spot, 'cerulean has water'
    # without hm03 + soul badge, water blocks
    assert not (g.state.has_item('hm03') and 'soul' in g.state.badges and ow._knows_surf())
    wx, wy = spot
    g.start_overworld('cerulean_city', wx - 1, wy, 'E')
    ow = g.scenes.top()
    assert not ow.try_step(1, 0), 'water blocks without Surf'
    g.state.add_item('hm03', 1)
    g.state.badges.append('soul')
    assert ow.try_step(1, 0), 'Surf lets you cross water'
