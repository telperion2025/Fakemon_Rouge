"""Maps part F: the Celadon City leg of the walkthrough (GameFAQs 64175 order:
Rock Tunnel -> Route 9 -> Cerulean -> back through the tunnel -> Lavender ->
Route 8 -> Celadon City -> Celadon Gym, Rainbow Badge).

Connections for this leg are owned by maps_b.py (it writes
data/map_connections.json): route8.W<->lavender_town.E (offset 0),
route8.E<->celadon_city.W (offset 0).
Run order: maps_a.py, maps_b.py, maps_c.py, maps_d.py, maps_e.py, maps_f.py.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maps_common import M, write, legend, OW, TOWN, INT
from maps_a import G, border, house
from maps_b import simple_interior

def build():
    # ---------------- ROUTE 8 12x12 (west: Lavender Town, east: Celadon City) ----------------
    g = G(12, 12)
    border(g, 't')
    g.vline(0, 9, 10, 'p')     # west -> Lavender Town
    g.vline(11, 9, 10, 'p')    # east -> Celadon City
    g.hline(0, 11, 9, 'p'); g.hline(0, 11, 10, 'p')
    for (x, y) in [(1,2),(3,3),(8,2),(10,4),(2,5),(9,6),(1,7),(10,7),(5,1),(6,3),(4,7),(7,8)]:
        g.set(x, y, 'G')
    for (x, y) in [(5,5),(8,4)]:
        g.set(x, y, 'f')
    g.set(2, 8, 'n'); g.set(9, 8, 'n')
    write(M('route8', 'ROUTE 8', 'overworld', legend(OW), g.rows(),
        warps=[],
        npcs=[
            {'id': 'r8a', 'sprite': 'lass', 'x': 3, 'y': 4, 'dir': 'S', 'type': 'sight', 'sight': 2, 'battle': 'route8_lass', 'flag': 'r8a_done', 'dialog': 'route8_lass'},
            {'id': 'r8b', 'sprite': 'youngster', 'x': 8, 'y': 5, 'dir': 'N', 'type': 'sight', 'sight': 2, 'battle': 'route8_youngster', 'flag': 'r8b_done', 'dialog': 'route8_youngster'},
        ],
        encounters={'grass': {'rate': 25, 'slots': [
            {'species': 43, 'level': 29, 'weight': 20}, {'species': 102, 'level': 29, 'weight': 20},
            {'species': 16, 'level': 29, 'weight': 10}, {'species': 21, 'level': 29, 'weight': 10},
            {'species': 114, 'level': 30, 'weight': 10}, {'species': 43, 'level': 30, 'weight': 10},
            {'species': 102, 'level': 30, 'weight': 5}, {'species': 16, 'level': 30, 'weight': 5},
            {'species': 114, 'level': 31, 'weight': 5}, {'species': 21, 'level': 31, 'weight': 5}]}},
        items=[],
        hidden=[{'x': 10, 'y': 1, 'item': 'ether', 'count': 1, 'flag': 'r8_h_ether'}],
        events=[
            {'id': 'sign_west', 'x': 2, 'y': 8, 'trigger': 'interact', 'script': [['text', 'ROUTE 8 - LAVENDER TOWN west']]} ,
            {'id': 'sign_east', 'x': 9, 'y': 8, 'trigger': 'interact', 'script': [['text', 'ROUTE 8 - CELADON CITY east!']]} ,
        ]))

    # ---------------- CELADON CITY 24x20 (west: Route 8) ----------------
    g = G(24, 20)
    border(g, 't')
    g.vline(0, 9, 10, 'p')     # west -> Route 8
    g.vline(23, 9, 10, 'p')    # east -> Route 7
    g.hline(11, 12, 19, 'p')   # south -> Route 16
    g.vline(11, 0, 19, 'p'); g.vline(12, 0, 19, 'p')
    g.hline(3, 20, 8, 'p'); g.hline(3, 20, 16, 'p')
    for (x, y) in [(1,2),(5,2),(18,2),(22,3),(2,12),(6,13),(17,12),(21,13),(2,18),(8,18),(15,18),(22,18)]:
        g.set(x, y, 'f')
    house(g, 3, 4); g.set(5, 4, 'M')    # mart
    house(g, 16, 4); g.set(18, 4, 'C')  # center
    g.rect(9, 3, 6, 1, 'D'); g.rect(9, 4, 6, 2, 'R'); g.rect(9, 6, 6, 1, 'H')
    g.set(10, 6, 'O'); g.set(13, 6, 'O'); g.rect(9, 7, 6, 1, 'H'); g.set(11, 7, 'd'); g.set(12, 7, 'd')
    g.set(9, 2, 'Y')                    # gym
    house(g, 3, 12); house(g, 16, 12)   # houses
    g.set(10, 10, 'n'); g.set(13, 17, 'n'); g.set(14, 10, 'n'); g.set(22, 8, 'n'); g.set(14, 18, 'n')
    write(M('celadon_city', 'CELADON CITY', 'overworld', legend(OW, TOWN), g.rows(),
        warps=[
            {'x': 5, 'y': 8, 'to': 'celadon_mart', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 18, 'y': 8, 'to': 'celadon_center', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 11, 'y': 7, 'to': 'celadon_gym', 'x2': 6, 'y2': 8, 'dir': 'S'},
            {'x': 12, 'y': 7, 'to': 'celadon_gym', 'x2': 7, 'y2': 8, 'dir': 'S'},
            {'x': 5, 'y': 16, 'to': 'celadon_house', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 18, 'y': 16, 'to': 'celadon_house2', 'x2': 4, 'y2': 7, 'dir': 'S'},
        ],
        npcs=[
            {'id': 'girl', 'sprite': 'girl_twin', 'x': 7, 'y': 12, 'dir': 'E', 'type': 'wander'},
            {'id': 'gentleman', 'sprite': 'gentleman', 'x': 15, 'y': 10, 'dir': 'W', 'type': 'look',
             'script': [["text", "GENTLEMAN: The GAME CORNER is fun... if you have COINS!"]]} ,
            {'id': 'youngster', 'sprite': 'youngster', 'x': 20, 'y': 18, 'dir': 'W', 'type': 'look',
             'script': [["text", "CELADON has the biggest department store in KANTO!"]]} ,
        ],
        encounters={'grass': {'rate': 0, 'slots': []}},
        items=[],
        hidden=[{'x': 1, 'y': 18, 'item': 'pp_up', 'count': 1, 'flag': 'cel_h_ppup'}],
        events=[
            {'id': 'sign_city', 'x': 10, 'y': 10, 'trigger': 'interact', 'script': [['text', 'CELADON CITY - City of Rainbow Dreams!']]} ,
            {'id': 'sign_west', 'x': 13, 'y': 17, 'trigger': 'interact', 'script': [['text', 'ROUTE 8 west - LAVENDER TOWN!']]} ,
            {'id': 'sign_gym', 'x': 14, 'y': 10, 'trigger': 'interact', 'script': [['text', 'CELADON GYM (north) - ERIKA trains grass types!']]} ,
            {'id': 'sign_east', 'x': 22, 'y': 8, 'trigger': 'interact', 'script': [['text', 'ROUTE 7 east - SAFFRON CITY!']]} ,
            {'id': 'sign_south', 'x': 14, 'y': 18, 'trigger': 'interact', 'script': [['text', 'ROUTE 16 south - CYCLING ROAD (ROUTE 17) to FUCHSIA CITY!']]} ,
        ]))

    simple_interior('celadon_center', 'FAKEMON CENTER', 'celadon_city', 5, 9, [
        {'id': 'nurse', 'sprite': 'nurse', 'x': 4, 'y': 1, 'dir': 'S', 'type': 'static',
         'script': [['text', '{center:greeting}'], ['heal'], ['sound', 'heal'], ['text', '{center:healed}']]} ,
        {'id': 'pc_user', 'sprite': 'gentleman', 'x': 1, 'y': 2, 'dir': 'E', 'type': 'static',
         'script': [["text", "It's the FAKEMON STORAGE SYSTEM!"], ['pc']]}], floor=',')
    simple_interior('celadon_mart', 'CELADON DEPARTMENT STORE', 'celadon_city', 18, 9, [
        {'id': 'clerk', 'sprite': 'mart_clerk', 'x': 4, 'y': 1, 'dir': 'S', 'type': 'static',
         'script': [['text', '{mart:greeting}'], ['mart', ['potion', 'super_potion', 'hyper_potion', 'full_restore', 'poke_ball', 'great_ball', 'ultra_ball', 'antidote', 'parlyz_heal', 'burn_heal', 'ice_heal', 'awakening', 'full_heal', 'repel', 'super_repel', 'max_repel', 'escape_rope', 'revive', 'max_revive', 'x_attack', 'x_defend', 'x_speed', 'x_special', 'x_accuracy', 'guard_spec', 'dire_hit', 'poke_doll', 'exp_all']]]}],
        extra=lambda g: (g.set(1, 1, 'S'), g.set(8, 1, 'S'), g.set(1, 4, 'S'), g.set(8, 4, 'S')))
    simple_interior('celadon_house', 'CELADON HOUSE', 'celadon_city', 5, 17, [
        {'id': 'woman', 'sprite': 'lass', 'x': 6, 'y': 3, 'dir': 'W', 'type': 'static',
         'script': [["text", "WOMAN: My EEVEE... sorry, my FAKEMON loves the big city!"]]},
        {'id': 'trader', 'sprite': 'gentleman', 'x': 2, 'y': 3, 'dir': 'E', 'type': 'static',
         'script': [['text', 'GAMBLER: My JYNX for your POLIWHIRL - a fair trade, no? Yes?'],
                    ['trade', 'trade_poliwhirl_jynx'],
                    ['text', 'GAMBLER: Pleasure doing business!']]}],
        extra=lambda g: (g.rect(1, 1, 3, 2, 'E'), g.set(7, 1, 'V'), g.rect(2, 4, 6, 2, 'T')))
    simple_interior('celadon_house2', 'CELADON GAME CORNER', 'celadon_city', 18, 17, [
        {'id': 'clerk2', 'sprite': 'mart_clerk', 'x': 6, 'y': 3, 'dir': 'W', 'type': 'static',
         'script': [["text", "GAME CORNER: Exchange COINS for prizes... prizes need a COIN CASE! Someday!"]]}],
        extra=lambda g: (g.rect(1, 1, 3, 2, 'E'), g.set(7, 1, 'V'), g.rect(2, 4, 6, 2, 'T')))

    # ---------------- CELADON GYM 14x10 ----------------
    g = G(14, 10, ',')
    border(g, 'W', 'NESW')
    g.rect(6, 9, 2, 1, 'c')
    g.vline(6, 2, 9, 'c'); g.vline(7, 2, 9, 'c')
    g.hline(2, 11, 2, 'c')
    g.set(1, 1, 'L'); g.set(12, 1, 'L')   # planters
    g.set(1, 8, 'k')                      # TM19 after win
    write(M('celadon_gym', 'CELADON GYM', 'interior', legend(INT, {'k': 'overworld:pokeball'}), g.rows(),
        warps=[{'x': 6, 'y': 9, 'to': 'celadon_city', 'x2': 11, 'y2': 8, 'dir': 'N'},
               {'x': 7, 'y': 9, 'to': 'celadon_city', 'x2': 12, 'y2': 8, 'dir': 'N'}],
        npcs=[
            {'id': 'cgym_a', 'sprite': 'lass', 'x': 2, 'y': 5, 'dir': 'E', 'type': 'sight', 'sight': 3, 'battle': 'celadon_gym_trainer_a', 'flag': 'cgym_a_done', 'dialog': 'celadon_gym_trainer_a'},
            {'id': 'cgym_b', 'sprite': 'girl_twin', 'x': 11, 'y': 5, 'dir': 'W', 'type': 'sight', 'sight': 3, 'battle': 'celadon_gym_trainer_b', 'flag': 'cgym_b_done', 'dialog': 'celadon_gym_trainer_b'},
            {'id': 'erika', 'sprite': 'gym_leader_erika', 'x': 6, 'y': 1, 'dir': 'S', 'type': 'static', 'battle': 'erika', 'flag': 'erika_done',
             'script': [['text', 'ERIKA: Welcome to CELADON GYM! Grass-type FAKEMON bloom under my care!'],
                        ['battle', 'erika', 'erika_defeated'],
                        ['give_badge', 'rainbow'], ['sound', 'badge'], ['give_item', 'tm19', 1],
                        ['set_flag', 'erika_defeated'],
                        ['text', 'ERIKA: Take TM19! You earned the RAINBOW BADGE!']]} ,
            {'id': 'guide', 'sprite': 'gym_guide', 'x': 10, 'y': 8, 'dir': 'W', 'type': 'static',
             'script': [["text", "GYM GUIDE: Grass is weak to FIRE, ICE, and POISON! WATER resists it!"]]} ,
        ],
        items=[{'x': 1, 'y': 8, 'item': 'tm19', 'count': 1, 'flag': 'gym_tm19', 'cond_flag': 'erika_defeated'}],
        events=[]))

if __name__ == '__main__':
    build()
    print('maps F written')
