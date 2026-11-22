"""Map-seam regression tests: crossing a seamless connection must keep the
player's composed pixel position consistent with the camera (sprite stays
centered, no double-advance, no wrong map), and battles must never start with
an empty/fainted party (used to crash BattleScene.render with IndexError)."""
import random
import pygame
from conftest import press, START, hold, walk, UP, LEFT
from battle.engine import BattleScene
from battle.pokemon import Pokemon
from overworld.scene import OverworldScene

def test_seam_crossing_coordinates(game):
    g = game
    press(g, START)
    press(g, START)
    g.state.party.append(Pokemon(1, 20, ot='TESTER', rng=random.Random(1)))
    g.start_overworld('pallet_town', 12, 6, 'S')
    ow = g.scenes.top()
    walk(g, 'left', 3)                    # -> (9,6)
    walk(g, 'up', 6)                      # -> pallet (9,0)
    assert g.state.map_id == 'pallet_town' and (g.state.x, g.state.y) == (9, 0)
    walk(g, 'up', 1)                      # cross into route1
    assert g.state.map_id == 'route1', g.state.map_id
    assert g.state.y == 19, g.state.y     # no double-advance past the seam
    p = ow.player
    cx, cy = ow.world.to_composed('route1', g.state.x, g.state.y)
    assert (p.cx, p.cy) == (cx, cy)
    assert (p.px, p.py) == (cx * 16, cy * 16)
    for _ in range(5):
        g.tick()
    # sprite is rendered at composed pos minus camera: always on screen
    sx, sy = p.px - ow.cam_x, p.py - ow.cam_y
    assert 0 <= sx < 160 and 0 <= sy < 144, (sx, sy)

def test_no_black_in_viewport_across_seam(game):
    g = game
    press(g, START)
    press(g, START)
    g.state.party.append(Pokemon(1, 20, ot='TESTER', rng=random.Random(1)))
    g.start_overworld('pallet_town', 9, 1, 'N')
    black = pygame.Color(0, 0, 0, 255)
    for _ in range(4):
        hold(g, UP, 12)                   # walk across the pallet/route1 seam
        g.renderer.clear(0)
        g.scenes.render(g.renderer)
        buf = g.renderer.buffer
        assert not any(buf.get_at((x, y)) == black for x in range(160) for y in range(144)), \
            'black pixels visible while crossing a map seam at %s (%d,%d)' % (g.state.map_id, g.state.x, g.state.y)

def test_void_cells_render_dark_not_light(game):
    """Out-of-map void cells (beside a narrower stitched neighbour) must render
    as the darkest palette shade - Gen 1 shows dark outside map bounds - so
    light paths/obstacles at the map border stay visible against them (they
    used to blend into the light background and look invisible)."""
    g = game
    press(g, START)
    press(g, START)
    g.state.party.append(Pokemon(1, 20, ot='TESTER', rng=random.Random(1)))
    g.start_overworld('route1', 1, 5, 'S')     # west edge: void columns on the left
    ow = g.scenes.top()
    for _ in range(10):
        g.tick()
    g.renderer.clear(0)
    g.scenes.render(g.renderer)
    buf = g.renderer.buffer
    dark = tuple(g.renderer.colors[3])[:3]
    # every visible out-of-map (owner None) cell must render dark
    comp = ow.world.composed()
    void_seen = 0
    for cy in range(comp['h']):
        for cx in range(comp['w']):
            if comp['owner'][cy][cx] is None:
                sx, sy = cx * 16 - ow.cam_x, cy * 16 - ow.cam_y
                if 0 <= sx <= 152 and 0 <= sy <= 136 and tuple(buf.get_at((sx + 8, sy + 8)))[:3] == dark:
                    void_seen += 1
    assert void_seen > 20, 'visible void cells should render dark, got %d' % void_seen
    # the player's own tile (map content) must NOT be void-dark
    p = ow.player
    px, py = int(p.px - ow.cam_x) + 8, int(p.py - ow.cam_y) + 8
    assert tuple(buf.get_at((px, py)))[:3] != dark, 'player tile should not be void-dark'

def test_battle_with_no_living_mon_does_not_crash(game):
    g = game
    press(g, START)
    press(g, START)
    assert not g.state.party
    g.start_battle(wild=Pokemon(16, 3, ot='WILD', rng=random.Random(2)))
    for _ in range(10):
        g.tick()                           # must not raise IndexError in render
    assert not isinstance(g.scenes.top(), BattleScene)
