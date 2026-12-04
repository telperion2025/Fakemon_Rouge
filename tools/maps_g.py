"""Maps part G: the Saffron City leg of the walkthrough (GameFAQs 64175 order:
Celadon -> Route 7 -> Saffron City -> Silph Co. lobby; the Saffron Gym (Sabrina,
Marsh Badge) is also built here but stays a planned walkthrough area until Fuchsia
(Soul Badge) is implemented, per the badges_order invariant in test_walkthrough_data).

Connections for this leg are owned by maps_b.py (it writes
data/map_connections.json): route7.W<->celadon_city.E (offset 0),
route7.E<->saffron_city.W (offset 0).
Run order: maps_a.py ... maps_f.py, maps_g.py.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maps_common import M, write, legend, OW, TOWN, INT
from maps_a import G, border, house
from maps_b import simple_interior

def build():
    # ---------------- ROUTE 7 12x12 (west: Celadon City, east: Saffron City) ----------------
    g = G(12, 12)
    border(g, 't')
    g.vline(0, 9, 10, 'p')     # west -> Celadon City
    g.vline(11, 9, 10, 'p')    # east -> Saffron City
    g.hline(0, 11, 9, 'p'); g.hline(0, 11, 10, 'p')
    for (x, y) in [(1,2),(3,3),(8,2),(10,4),(2,5),(9,6),(1,7),(10,7),(5,1),(6,3),(4,7),(7,8)]:
        g.set(x, y, 'G')
    for (x, y) in [(5,5),(8,4)]:
        g.set(x, y, 'f')
    g.set(2, 8, 'n'); g.set(9, 8, 'n')
    write(M('route7', 'ROUTE 7', 'overworld', legend(OW), g.rows(),
        warps=[],
        npcs=[
            {'id': 'r7a', 'sprite': 'youngster', 'x': 3, 'y': 4, 'dir': 'S', 'type': 'sight', 'sight': 2, 'battle': 'route7_youngster', 'flag': 'r7a_done', 'dialog': 'route7_youngster'},
            {'id': 'r7b', 'sprite': 'lass', 'x': 8, 'y': 5, 'dir': 'N', 'type': 'sight', 'sight': 2, 'battle': 'route7_lass', 'flag': 'r7b_done', 'dialog': 'route7_lass'},
        ],
        encounters={'grass': {'rate': 25, 'slots': [
            {'species': 96, 'level': 30, 'weight': 20}, {'species': 16, 'level': 30, 'weight': 20},
            {'species': 21, 'level': 30, 'weight': 10}, {'species': 43, 'level': 31, 'weight': 10},
            {'species': 96, 'level': 31, 'weight': 10}, {'species': 16, 'level': 31, 'weight': 10},
            {'species': 21, 'level': 31, 'weight': 5}, {'species': 43, 'level': 32, 'weight': 5},
            {'species': 114, 'level': 32, 'weight': 5}, {'species': 102, 'level': 32, 'weight': 5}]}},
        items=[],
        hidden=[{'x': 10, 'y': 1, 'item': 'ultra_ball', 'count': 1, 'flag': 'r7_h_ultraball'}],
        events=[
            {'id': 'sign_west', 'x': 2, 'y': 8, 'trigger': 'interact', 'script': [['text', 'ROUTE 7 - CELADON CITY west']]} ,
            {'id': 'sign_east', 'x': 9, 'y': 8, 'trigger': 'interact', 'script': [['text', 'ROUTE 7 - SAFFRON CITY east!']]} ,
        ]))

    # ---------------- SAFFRON CITY 24x20 (west: Route 7) ----------------
    g = G(24, 20)
    border(g, 't')
    g.vline(0, 9, 10, 'p')     # west -> Route 7
    g.vline(11, 0, 19, 'p'); g.vline(12, 0, 19, 'p')
    g.hline(3, 20, 8, 'p'); g.hline(3, 20, 16, 'p')
    for (x, y) in [(1,2),(5,2),(18,2),(22,3),(2,12),(6,13),(2,18),(8,18),(22,18)]:
        g.set(x, y, 'f')
    house(g, 3, 4); g.set(5, 4, 'M')    # mart
    house(g, 16, 4); g.set(18, 4, 'C')  # center
    g.rect(9, 3, 6, 1, 'D'); g.rect(9, 4, 6, 2, 'R'); g.rect(9, 6, 6, 1, 'H')
    g.set(10, 6, 'O'); g.set(13, 6, 'O'); g.rect(9, 7, 6, 1, 'H'); g.set(11, 7, 'd'); g.set(12, 7, 'd')
    g.set(9, 2, 'Y')                    # gym
    house(g, 3, 12)                     # house, door (5,16)
    # SILPH CO. building x15-22 y12-16, doors (18,16),(19,16)
    g.rect(15, 12, 8, 1, 'D'); g.rect(15, 13, 8, 2, 'R'); g.rect(15, 15, 8, 1, 'H')
    g.set(16, 15, 'O'); g.set(21, 15, 'O'); g.rect(15, 16, 8, 1, 'H'); g.set(18, 16, 'd'); g.set(19, 16, 'd')
    g.set(10, 10, 'n'); g.set(13, 17, 'n'); g.set(14, 10, 'n'); g.set(20, 11, 'n')
    write(M('saffron_city', 'SAFFRON CITY', 'overworld', legend(OW, TOWN), g.rows(),
        warps=[
            {'x': 5, 'y': 8, 'to': 'saffron_mart', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 18, 'y': 8, 'to': 'saffron_center', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 11, 'y': 7, 'to': 'saffron_gym', 'x2': 6, 'y2': 8, 'dir': 'S'},
            {'x': 12, 'y': 7, 'to': 'saffron_gym', 'x2': 7, 'y2': 8, 'dir': 'S'},
            {'x': 5, 'y': 16, 'to': 'saffron_house', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 18, 'y': 16, 'to': 'saffron_silph', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 19, 'y': 16, 'to': 'saffron_silph', 'x2': 5, 'y2': 7, 'dir': 'S'},
        ],
        npcs=[
            {'id': 'girl', 'sprite': 'girl_twin', 'x': 9, 'y': 12, 'dir': 'E', 'type': 'wander'},
            {'id': 'officer', 'sprite': 'officer', 'x': 21, 'y': 9, 'dir': 'W', 'type': 'look',
             'script': [["text", "OFFICER: Something shady is going on at the SILPH CO. building!"]]} ,
            {'id': 'youngster', 'sprite': 'youngster', 'x': 20, 'y': 18, 'dir': 'W', 'type': 'look',
             'script': [["text", "SAFFRON GYM is north - SABRINA's psychic types are tough!"]]} ,
        ],
        encounters={'grass': {'rate': 0, 'slots': []}},
        items=[],
        hidden=[{'x': 1, 'y': 18, 'item': 'full_heal', 'count': 1, 'flag': 'saf_h_fullheal'}],
        events=[
            {'id': 'sign_city', 'x': 10, 'y': 10, 'trigger': 'interact', 'script': [['text', 'SAFFRON CITY - Shining, Golden Land of Commerce!']]} ,
            {'id': 'sign_west', 'x': 13, 'y': 17, 'trigger': 'interact', 'script': [['text', 'ROUTE 7 west - CELADON CITY!']]} ,
            {'id': 'sign_gym', 'x': 14, 'y': 10, 'trigger': 'interact', 'script': [['text', 'SAFFRON GYM (north) - SABRINA trains psychic types!']]} ,
            {'id': 'sign_silph', 'x': 20, 'y': 11, 'trigger': 'interact', 'script': [['text', 'SILPH CO. - The company that makes FAKE BALLS!']]} ,
        ]))

    simple_interior('saffron_center', 'FAKEMON CENTER', 'saffron_city', 18, 9, [
        {'id': 'nurse', 'sprite': 'nurse', 'x': 4, 'y': 1, 'dir': 'S', 'type': 'static',
         'script': [['text', '{center:greeting}'], ['heal'], ['sound', 'heal'], ['text', '{center:healed}']]} ,
        {'id': 'pc_user', 'sprite': 'gentleman', 'x': 1, 'y': 2, 'dir': 'E', 'type': 'static',
         'script': [["text", "It's the FAKEMON STORAGE SYSTEM!"], ['pc']]}], floor=',')
    simple_interior('saffron_mart', 'SILPH CO. MART', 'saffron_city', 5, 9, [
        {'id': 'clerk', 'sprite': 'mart_clerk', 'x': 4, 'y': 1, 'dir': 'S', 'type': 'static',
         'script': [['text', '{mart:greeting}'], ['mart', ['potion', 'super_potion', 'hyper_potion', 'full_restore', 'poke_ball', 'great_ball', 'ultra_ball', 'antidote', 'parlyz_heal', 'burn_heal', 'ice_heal', 'awakening', 'full_heal', 'repel', 'super_repel', 'max_repel', 'escape_rope', 'revive', 'max_revive', 'x_attack', 'x_defend', 'x_speed', 'x_special', 'x_accuracy', 'guard_spec', 'dire_hit', 'poke_doll', 'hp_up', 'protein', 'iron', 'carbos', 'calcium']]]}],
        extra=lambda g: (g.set(1, 1, 'S'), g.set(8, 1, 'S'), g.set(1, 4, 'S'), g.set(8, 4, 'S')))
    simple_interior('saffron_house', 'SAFFRON HOUSE', 'saffron_city', 5, 17, [
        {'id': 'woman', 'sprite': 'lass', 'x': 6, 'y': 3, 'dir': 'W', 'type': 'static',
         'script': [["text", "WOMAN: They say SILPH CO. invented the FAKE BALL storage system!"]]}],
        extra=lambda g: (g.rect(1, 1, 3, 2, 'E'), g.set(7, 1, 'V'), g.rect(2, 4, 6, 2, 'T')))
    # SILPH CO. lobby (tower above is a later leg)
    simple_interior('saffron_silph', 'SILPH CO.', 'saffron_city', 18, 17, [
        {'id': 'guard', 'sprite': 'guard', 'x': 4, 'y': 1, 'dir': 'S', 'type': 'static',
         'script': [["text", "RECEPTIONIST: Welcome to SILPH CO.! The tower above is restricted to staff... for now!"]]}],
        extra=lambda g: (g.set(1, 1, 'P'), g.set(8, 1, 'L')))

    # ---------------- SAFFRON GYM 14x10 ----------------
    g = G(14, 10, ',')
    border(g, 'W', 'NESW')
    g.rect(6, 9, 2, 1, 'c')
    g.vline(6, 2, 9, 'c'); g.vline(7, 2, 9, 'c')
    g.hline(2, 11, 2, 'c')
    g.rect(1, 1, 3, 1, 'B'); g.rect(10, 1, 3, 1, 'B')   # bookshelves
    g.set(1, 8, 'k')                                     # TM46 after win
    write(M('saffron_gym', 'SAFFRON GYM', 'interior', legend(INT, {'k': 'overworld:pokeball'}), g.rows(),
        warps=[{'x': 6, 'y': 9, 'to': 'saffron_city', 'x2': 11, 'y2': 8, 'dir': 'N'},
               {'x': 7, 'y': 9, 'to': 'saffron_city', 'x2': 12, 'y2': 8, 'dir': 'N'}],
        npcs=[
            {'id': 'sgym_a', 'sprite': 'psychic', 'x': 2, 'y': 5, 'dir': 'E', 'type': 'sight', 'sight': 3, 'battle': 'saffron_gym_trainer_a', 'flag': 'sgym_a_done', 'dialog': 'saffron_gym_trainer_a'},
            {'id': 'sgym_b', 'sprite': 'psychic', 'x': 11, 'y': 5, 'dir': 'W', 'type': 'sight', 'sight': 3, 'battle': 'saffron_gym_trainer_b', 'flag': 'sgym_b_done', 'dialog': 'saffron_gym_trainer_b'},
            {'id': 'sabrina', 'sprite': 'gym_leader_sabrina', 'x': 6, 'y': 1, 'dir': 'S', 'type': 'static', 'battle': 'sabrina', 'flag': 'sabrina_done',
             'script': [['text', 'SABRINA: I already know what you are going to do...'],
                        ['battle', 'sabrina', 'sabrina_defeated'],
                        ['give_badge', 'marsh'], ['sound', 'badge'], ['give_item', 'tm46', 1],
                        ['set_flag', 'sabrina_defeated'],
                        ['text', 'SABRINA: Take TM46! You earned the MARSH BADGE!']]} ,
            {'id': 'guide', 'sprite': 'gym_guide', 'x': 10, 'y': 8, 'dir': 'W', 'type': 'static',
             'script': [["text", "GYM GUIDE: Psychic types fear BUG and GHOST moves!"]]} ,
        ],
        items=[{'x': 1, 'y': 8, 'item': 'tm46', 'count': 1, 'flag': 'gym_tm46', 'cond_flag': 'sabrina_defeated'}],
        events=[]))

if __name__ == '__main__':
    build()
    print('maps G written')
