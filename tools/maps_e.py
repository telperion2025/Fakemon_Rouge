"""Maps part E: the Rock Tunnel leg of the walkthrough (GameFAQs 64175 order:
Lavender Town -> Route 10 -> Rock Tunnel -> Route 9 -> Cerulean City).

Connections for this leg are owned by maps_b.py (it writes
data/map_connections.json): route10.N<->lavender_town.S (offset 6),
route9.W<->cerulean_city.E (offset 5).
Run order: maps_a.py, maps_b.py, maps_c.py, maps_d.py, maps_e.py.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maps_common import M, write, legend, OW, TOWN, INT, CAVE
from maps_a import G, border, house

def build():
    # ---------------- ROUTE 10 12x20 (north: Lavender Town, south: Rock Tunnel) ----------------
    g = G(12, 20)
    border(g, 't')
    g.hline(5, 6, 0, 'p')      # north -> Lavender Town
    g.vline(5, 0, 17, 'p'); g.vline(6, 0, 17, 'p')
    g.hline(5, 6, 17, 'p')     # warp row in front of the cave mouth
    g.set(5, 18, 'c'); g.set(6, 18, 'c')   # Rock Tunnel mouth
    for (x, y) in [(1,2),(3,3),(8,2),(10,4),(2,6),(9,7),(1,9),(10,9),(3,12),(8,14),(1,15),(10,17),(2,18)]:
        g.set(x, y, 'G')
    for (x, y) in [(4,2),(7,5),(2,13),(9,11)]:
        g.set(x, y, 'f')
    g.set(2, 1, 'n'); g.set(7, 18, 'n')
    write(M('route10', 'ROUTE 10', 'overworld', legend(OW), g.rows(),
        warps=[
            {'x': 5, 'y': 17, 'to': 'rock_tunnel', 'x2': 2, 'y2': 5, 'dir': 'W'},
            {'x': 6, 'y': 17, 'to': 'rock_tunnel', 'x2': 3, 'y2': 5, 'dir': 'W'},
        ],
        npcs=[
            {'id': 'r10a', 'sprite': 'hiker', 'x': 2, 'y': 8, 'dir': 'E', 'type': 'sight', 'sight': 2, 'battle': 'route10_hiker', 'flag': 'r10a_done', 'dialog': 'route10_hiker'},
            {'id': 'r10b', 'sprite': 'youngster', 'x': 9, 'y': 12, 'dir': 'W', 'type': 'sight', 'sight': 2, 'battle': 'route10_youngster', 'flag': 'r10b_done', 'dialog': 'route10_youngster'},
            {'id': 'lass', 'sprite': 'lass', 'x': 8, 'y': 3, 'dir': 'N', 'type': 'wander'},
        ],
        encounters={'grass': {'rate': 25, 'slots': [
            {'species': 100, 'level': 29, 'weight': 20}, {'species': 81, 'level': 29, 'weight': 20},
            {'species': 25, 'level': 30, 'weight': 10}, {'species': 16, 'level': 29, 'weight': 10},
            {'species': 100, 'level': 30, 'weight': 10}, {'species': 81, 'level': 30, 'weight': 10},
            {'species': 25, 'level': 31, 'weight': 5}, {'species': 16, 'level': 30, 'weight': 5},
            {'species': 100, 'level': 31, 'weight': 5}, {'species': 81, 'level': 31, 'weight': 5}]}},
        items=[],
        hidden=[{'x': 10, 'y': 18, 'item': 'great_ball', 'count': 1, 'flag': 'r10_h_greatball'}],
        events=[
            {'id': 'sign_north', 'x': 2, 'y': 1, 'trigger': 'interact', 'script': [['text', 'ROUTE 10 - LAVENDER TOWN north']]} ,
            {'id': 'sign_cave', 'x': 7, 'y': 18, 'trigger': 'interact', 'script': [['text', 'ROCK TUNNEL south - it is dark inside! FLASH lights the way!']]} ,
        ]))

    # ---------------- ROCK TUNNEL 20x12 (cave; west -> Route 10, east -> Route 9) ----------------
    g = G(20, 12, '.')
    border(g, '#')
    g.set(0, 5, 'c'); g.set(0, 6, 'c')     # west mouth -> Route 10
    g.set(19, 5, 'c'); g.set(19, 6, 'c')   # east mouth -> Route 9
    g.hline(1, 18, 5, '.'); g.hline(1, 18, 6, '.')   # main corridor
    g.hline(4, 12, 2, '.'); g.vline(4, 2, 5, '.'); g.vline(12, 2, 5, '.')   # north branch
    g.hline(6, 10, 9, '.'); g.vline(6, 6, 9, '.'); g.vline(10, 6, 9, '.')   # south alcoves
    for (x, y) in [(2,2),(7,3),(11,3),(15,2),(13,4),(17,8),(5,9),(9,10),(15,9),(3,10)]:
        g.set(x, y, 'o')
    g.set(8, 2, 'k'); g.set(13, 9, 'k')    # item balls
    g.set(10, 1, 'n')
    write(M('rock_tunnel', 'ROCK TUNNEL', 'cave',
            legend(CAVE, {'k': 'overworld:pokeball', 'n': 'overworld:sign', 'c': 'overworld:cave_hole'}), g.rows(),
        warps=[
            {'x': 1, 'y': 5, 'to': 'route10', 'x2': 5, 'y2': 16, 'dir': 'S'},
            {'x': 1, 'y': 6, 'to': 'route10', 'x2': 6, 'y2': 16, 'dir': 'S'},
            {'x': 18, 'y': 5, 'to': 'route9', 'x2': 17, 'y2': 4, 'dir': 'E'},
            {'x': 18, 'y': 6, 'to': 'route9', 'x2': 17, 'y2': 5, 'dir': 'E'},
        ],
        npcs=[
            {'id': 'rta', 'sprite': 'hiker', 'x': 8, 'y': 3, 'dir': 'S', 'type': 'sight', 'sight': 2, 'battle': 'rt_hiker_a', 'flag': 'rta_done', 'dialog': 'rt_hiker_a'},
            {'id': 'rtb', 'sprite': 'lass', 'x': 12, 'y': 9, 'dir': 'N', 'type': 'sight', 'sight': 2, 'battle': 'rt_lass', 'flag': 'rtb_done', 'dialog': 'rt_lass'},
            {'id': 'rtc', 'sprite': 'hiker', 'x': 4, 'y': 4, 'dir': 'E', 'type': 'sight', 'sight': 1, 'battle': 'rt_hiker_b', 'flag': 'rtc_done', 'dialog': 'rt_hiker_b'},
            {'id': 'rtd', 'sprite': 'youngster', 'x': 16, 'y': 2, 'dir': 'W', 'type': 'sight', 'sight': 2, 'battle': 'rt_youngster', 'flag': 'rtd_done', 'dialog': 'rt_youngster'},
        ],
        encounters={'cave': {'rate': 30, 'slots': [
            {'species': 74, 'level': 28, 'weight': 20}, {'species': 41, 'level': 28, 'weight': 20},
            {'species': 66, 'level': 29, 'weight': 10}, {'species': 74, 'level': 29, 'weight': 10},
            {'species': 41, 'level': 29, 'weight': 10}, {'species': 95, 'level': 30, 'weight': 5},
            {'species': 66, 'level': 30, 'weight': 5}, {'species': 74, 'level': 30, 'weight': 5},
            {'species': 41, 'level': 31, 'weight': 5}, {'species': 66, 'level': 31, 'weight': 10}]}},
        items=[{'x': 8, 'y': 2, 'item': 'full_restore', 'count': 1, 'flag': 'rt_fullrestore'},
               {'x': 13, 'y': 9, 'item': 'great_ball', 'count': 1, 'flag': 'rt_greatball'}],
        hidden=[{'x': 16, 'y': 10, 'item': 'ether', 'count': 1, 'flag': 'rt_h_ether'},
                {'x': 2, 'y': 10, 'item': 'super_potion', 'count': 1, 'flag': 'rt_h_superpotion'}],
        events=[{'id': 'sign', 'x': 10, 'y': 1, 'trigger': 'interact', 'script': [['text', 'ROCK TUNNEL - ROUTE 10 west, ROUTE 9 east']]} ]))

    # ---------------- ROUTE 9 20x10 (west: Cerulean City, east: Rock Tunnel) ----------------
    g = G(20, 10)
    border(g, 't')
    g.vline(0, 4, 5, 'p')      # west -> Cerulean City
    g.hline(0, 19, 4, 'p'); g.hline(0, 19, 5, 'p')
    g.set(19, 4, 'c'); g.set(19, 5, 'c')   # Rock Tunnel mouth
    for (x, y) in [(2,1),(5,2),(9,1),(13,2),(17,1),(3,7),(7,8),(11,7),(15,8),(6,2),(12,8),(18,7),(1,8),(18,2)]:
        g.set(x, y, 'G')
    for (x, y) in [(4,8),(10,2),(16,8)]:
        g.set(x, y, 'f')
    g.set(2, 6, 'n'); g.set(16, 2, 'n')
    write(M('route9', 'ROUTE 9', 'overworld', legend(OW), g.rows(),
        warps=[
            {'x': 18, 'y': 4, 'to': 'rock_tunnel', 'x2': 17, 'y2': 5, 'dir': 'E'},
            {'x': 18, 'y': 5, 'to': 'rock_tunnel', 'x2': 17, 'y2': 6, 'dir': 'E'},
        ],
        npcs=[
            {'id': 'r9a', 'sprite': 'bug_catcher', 'x': 8, 'y': 7, 'dir': 'N', 'type': 'sight', 'sight': 3, 'battle': 'route9_bugcatcher', 'flag': 'r9a_done', 'dialog': 'route9_bugcatcher'},
            {'id': 'r9b', 'sprite': 'youngster', 'x': 14, 'y': 8, 'dir': 'N', 'type': 'sight', 'sight': 2, 'battle': 'route9_youngster', 'flag': 'r9b_done', 'dialog': 'route9_youngster'},
        ],
        encounters={'grass': {'rate': 25, 'slots': [
            {'species': 16, 'level': 29, 'weight': 20}, {'species': 56, 'level': 29, 'weight': 20},
            {'species': 23, 'level': 29, 'weight': 10}, {'species': 21, 'level': 29, 'weight': 10},
            {'species': 16, 'level': 30, 'weight': 10}, {'species': 56, 'level': 30, 'weight': 10},
            {'species': 23, 'level': 30, 'weight': 5}, {'species': 21, 'level': 30, 'weight': 5},
            {'species': 16, 'level': 31, 'weight': 5}, {'species': 56, 'level': 31, 'weight': 5}]}},
        items=[],
        events=[
            {'id': 'sign_west', 'x': 2, 'y': 6, 'trigger': 'interact', 'script': [['text', 'ROUTE 9 - CERULEAN CITY west']]} ,
            {'id': 'sign_east', 'x': 16, 'y': 2, 'trigger': 'interact', 'script': [['text', 'ROCK TUNNEL east - dark inside! ROUTE 10 beyond!']]} ,
        ]))

if __name__ == '__main__':
    build()
    print('maps E written')
