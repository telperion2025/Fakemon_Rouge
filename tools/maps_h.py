"""Maps part H: the Fuchsia City leg of the walkthrough (GameFAQs 64175 order:
Celadon -> Route 16 -> Route 17 (Cycling Road) -> Fuchsia City -> Fuchsia Gym,
Soul Badge; Safari Zone lobby included, zone itself is a later leg).

Connections for this leg are owned by maps_b.py (it writes
data/map_connections.json): route16.N<->celadon_city.S (offset 6),
route16.S<->route17.N (offset 0), route17.S<->fuchsia_city.N (offset 6).
Run order: maps_a.py ... maps_g.py, maps_h.py.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maps_common import M, write, legend, OW, TOWN, INT
from maps_a import G, border, house
from maps_b import simple_interior

def build():
    # ---------------- ROUTE 16 12x20 (north: Celadon City, south: Route 17) ----------------
    g = G(12, 20)
    border(g, 't')
    g.hline(5, 6, 0, 'p')      # north -> Celadon City
    g.hline(5, 6, 19, 'p')     # south -> Route 17 (Cycling Road)
    g.vline(5, 0, 19, 'p'); g.vline(6, 0, 19, 'p')
    for (x, y) in [(1,3),(3,4),(8,3),(10,5),(2,7),(9,8),(1,10),(10,11),(3,13),(8,15),(1,16),(10,16),(2,18)]:
        g.set(x, y, 'G')
    for (x, y) in [(4,2),(7,6),(2,12),(9,14)]:
        g.set(x, y, 'f')
    g.set(2, 1, 'n'); g.set(8, 18, 'n')
    write(M('route16', 'ROUTE 16', 'overworld', legend(OW), g.rows(),
        warps=[],
        npcs=[
            {'id': 'r16a', 'sprite': 'youngster', 'x': 2, 'y': 8, 'dir': 'E', 'type': 'sight', 'sight': 2, 'battle': 'route16_youngster', 'flag': 'r16a_done', 'dialog': 'route16_youngster'},
            {'id': 'r16b', 'sprite': 'lass', 'x': 9, 'y': 12, 'dir': 'W', 'type': 'sight', 'sight': 2, 'battle': 'route16_lass', 'flag': 'r16b_done', 'dialog': 'route16_lass'},
        ],
        encounters={'grass': {'rate': 25, 'slots': [
            {'species': 16, 'level': 30, 'weight': 20}, {'species': 21, 'level': 30, 'weight': 20},
            {'species': 96, 'level': 31, 'weight': 10}, {'species': 43, 'level': 31, 'weight': 10},
            {'species': 16, 'level': 31, 'weight': 10}, {'species': 21, 'level': 31, 'weight': 10},
            {'species': 96, 'level': 32, 'weight': 5}, {'species': 43, 'level': 32, 'weight': 5},
            {'species': 114, 'level': 32, 'weight': 5}, {'species': 102, 'level': 32, 'weight': 5}]}},
        items=[],
        hidden=[{'x': 10, 'y': 18, 'item': 'great_ball', 'count': 1, 'flag': 'r16_h_greatball'}],
        events=[
            {'id': 'sign_north', 'x': 2, 'y': 1, 'trigger': 'interact', 'script': [['text', 'ROUTE 16 - CELADON CITY north']]} ,
            {'id': 'sign_south', 'x': 8, 'y': 18, 'trigger': 'interact', 'script': [['text', 'ROUTE 17 south - CYCLING ROAD to FUCHSIA CITY!']]} ,
        ]))

    # ---------------- ROUTE 17 12x20 (Cycling Road; north: Route 16, south: Fuchsia City) ----------------
    g = G(12, 20)
    border(g, 't')
    g.hline(5, 6, 0, 'p')      # north -> Route 16
    g.hline(5, 6, 19, 'p')     # south -> Fuchsia City
    g.vline(5, 0, 19, 'p'); g.vline(6, 0, 19, 'p')
    for (x, y) in [(1,3),(3,5),(8,2),(10,4),(2,8),(9,9),(1,11),(10,13),(3,15),(8,16),(1,17),(10,18)]:
        g.set(x, y, 'G')
    for (x, y) in [(4,8),(7,12),(2,14)]:
        g.set(x, y, 'f')
    g.set(2, 1, 'n'); g.set(9, 18, 'n')
    write(M('route17', 'ROUTE 17 CYCLING ROAD', 'overworld', legend(OW), g.rows(),
        warps=[],
        npcs=[
            {'id': 'r17a', 'sprite': 'rocker', 'x': 2, 'y': 6, 'dir': 'E', 'type': 'sight', 'sight': 2, 'battle': 'route17_biker_a', 'flag': 'r17a_done', 'dialog': 'route17_biker_a'},
            {'id': 'r17b', 'sprite': 'rocker', 'x': 8, 'y': 14, 'dir': 'W', 'type': 'sight', 'sight': 2, 'battle': 'route17_biker_b', 'flag': 'r17b_done', 'dialog': 'route17_biker_b'},
        ],
        encounters={'grass': {'rate': 20, 'slots': [
            {'species': 16, 'level': 29, 'weight': 20}, {'species': 19, 'level': 29, 'weight': 20},
            {'species': 20, 'level': 30, 'weight': 10}, {'species': 21, 'level': 30, 'weight': 10},
            {'species': 16, 'level': 30, 'weight': 10}, {'species': 19, 'level': 30, 'weight': 10},
            {'species': 20, 'level': 31, 'weight': 5}, {'species': 21, 'level': 31, 'weight': 5},
            {'species': 96, 'level': 31, 'weight': 5}, {'species': 43, 'level': 31, 'weight': 5}]}},
        items=[],
        hidden=[{'x': 10, 'y': 2, 'item': 'max_ether', 'count': 1, 'flag': 'r17_h_maxether'}],
        events=[
            {'id': 'sign_north', 'x': 2, 'y': 1, 'trigger': 'interact', 'script': [['text', 'ROUTE 17 CYCLING ROAD - ROUTE 16 north']]} ,
            {'id': 'sign_south', 'x': 9, 'y': 18, 'trigger': 'interact', 'script': [['text', 'ROUTE 17 - FUCHSIA CITY south! (Cycling Road slopes down!)']]} ,
        ]))

    # ---------------- FUCHSIA CITY 24x20 (north: Route 17) ----------------
    g = G(24, 20)
    border(g, 't')
    g.hline(11, 12, 0, 'p')    # north -> Route 17
    g.vline(23, 9, 10, 'p')    # east -> Route 18 (sea route to Cinnabar)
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
    # SAFARI ZONE building x15-22 y12-16, doors (18,16),(19,16)
    g.rect(15, 12, 8, 1, 'D'); g.rect(15, 13, 8, 2, 'R'); g.rect(15, 15, 8, 1, 'H')
    g.set(16, 15, 'O'); g.set(21, 15, 'O'); g.rect(15, 16, 8, 1, 'H'); g.set(18, 16, 'd'); g.set(19, 16, 'd')
    g.set(10, 10, 'n'); g.set(13, 17, 'n'); g.set(14, 10, 'n'); g.set(20, 11, 'n'); g.set(22, 8, 'n')
    write(M('fuchsia_city', 'FUCHSIA CITY', 'overworld', legend(OW, TOWN), g.rows(),
        warps=[
            {'x': 5, 'y': 8, 'to': 'fuchsia_mart', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 18, 'y': 8, 'to': 'fuchsia_center', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 11, 'y': 7, 'to': 'fuchsia_gym', 'x2': 6, 'y2': 8, 'dir': 'S'},
            {'x': 12, 'y': 7, 'to': 'fuchsia_gym', 'x2': 7, 'y2': 8, 'dir': 'S'},
            {'x': 5, 'y': 16, 'to': 'fuchsia_house', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 18, 'y': 16, 'to': 'fuchsia_safari', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 19, 'y': 16, 'to': 'fuchsia_safari', 'x2': 5, 'y2': 7, 'dir': 'S'},
        ],
        npcs=[
            {'id': 'girl', 'sprite': 'girl_twin', 'x': 9, 'y': 12, 'dir': 'E', 'type': 'wander'},
            {'id': 'lass', 'sprite': 'lass', 'x': 8, 'y': 13, 'dir': 'N', 'type': 'look',
             'script': [["text", "LASS: The SAFARI ZONE has the rarest FAKEMON in KANTO!"]]} ,
            {'id': 'youngster', 'sprite': 'youngster', 'x': 20, 'y': 18, 'dir': 'W', 'type': 'look',
             'script': [["text", "FUCHSIA GYM is north - KOGA and his poison types!"]]} ,
        ],
        encounters={'grass': {'rate': 0, 'slots': []}},
        items=[],
        hidden=[{'x': 1, 'y': 18, 'item': 'safari_ball', 'count': 5, 'flag': 'fuc_h_safariball'}],
        events=[
            {'id': 'sign_city', 'x': 10, 'y': 10, 'trigger': 'interact', 'script': [["text", "FUCHSIA CITY - Behold! It's Passion Pink!"]]} ,
            {'id': 'sign_north', 'x': 13, 'y': 17, 'trigger': 'interact', 'script': [['text', 'ROUTE 17 north - CYCLING ROAD to CELADON CITY!']]} ,
            {'id': 'sign_gym', 'x': 14, 'y': 10, 'trigger': 'interact', 'script': [["text", "FUCHSIA GYM (north) - KOGA's poison types!"]]} ,
            {'id': 'sign_safari', 'x': 20, 'y': 11, 'trigger': 'interact', 'script': [['text', 'SAFARI ZONE - Catch rare FAKEMON in the wild!']]} ,
            {'id': 'sign_east', 'x': 22, 'y': 8, 'trigger': 'interact', 'script': [['text', 'ROUTE 18 east - sea route to CINNABAR ISLAND!']]} ,
        ]))

    simple_interior('fuchsia_center', 'FAKEMON CENTER', 'fuchsia_city', 18, 9, [
        {'id': 'nurse', 'sprite': 'nurse', 'x': 4, 'y': 1, 'dir': 'S', 'type': 'static',
         'script': [['text', '{center:greeting}'], ['heal'], ['sound', 'heal'], ['text', '{center:healed}']]} ,
        {'id': 'pc_user', 'sprite': 'girl_twin', 'x': 1, 'y': 2, 'dir': 'E', 'type': 'static',
         'script': [["text", "It's the FAKEMON STORAGE SYSTEM!"], ['pc']]}], floor=',')
    simple_interior('fuchsia_mart', 'FAKEMON MART', 'fuchsia_city', 5, 9, [
        {'id': 'clerk', 'sprite': 'mart_clerk', 'x': 4, 'y': 1, 'dir': 'S', 'type': 'static',
         'script': [['text', '{mart:greeting}'], ['mart', ['potion', 'super_potion', 'hyper_potion', 'full_restore', 'poke_ball', 'great_ball', 'ultra_ball', 'antidote', 'parlyz_heal', 'burn_heal', 'awakening', 'full_heal', 'repel', 'super_repel', 'escape_rope', 'revive', 'safari_ball']]]}],
        extra=lambda g: (g.set(1, 1, 'S'), g.set(8, 1, 'S'), g.set(1, 4, 'S'), g.set(8, 4, 'S')))
    simple_interior('fuchsia_house', 'FUCHSIA HOUSE', 'fuchsia_city', 5, 17, [
        {'id': 'man', 'sprite': 'fisher', 'x': 6, 'y': 3, 'dir': 'W', 'type': 'static',
         'script': [["text", "MAN: KOGA used to be a ninja! Now he runs the FUCHSIA GYM!"]]}],
        extra=lambda g: (g.rect(1, 1, 3, 2, 'E'), g.set(7, 1, 'V'), g.rect(2, 4, 6, 2, 'T')))
    # SAFARI ZONE lobby (the zone itself is a later leg)
    simple_interior('fuchsia_safari', 'SAFARI ZONE', 'fuchsia_city', 18, 17, [
        {'id': 'warden', 'sprite': 'fisher', 'x': 4, 'y': 1, 'dir': 'S', 'type': 'static',
         'script': [["text", "WARDEN: Welcome to the SAFARI ZONE! ...The zone itself opens someday! Come back later!"]]}],
        extra=lambda g: (g.set(1, 1, 'S'), g.set(8, 4, 'L')))

    # ---------------- FUCHSIA GYM 14x10 ----------------
    g = G(14, 10, ',')
    border(g, 'W', 'NESW')
    g.rect(6, 9, 2, 1, 'c')
    g.vline(6, 2, 9, 'c'); g.vline(7, 2, 9, 'c')
    g.hline(2, 11, 2, 'c')
    g.set(1, 1, 'L'); g.set(12, 1, 'L')   # planters
    g.set(1, 8, 'k')                      # TM06 after win
    write(M('fuchsia_gym', 'FUCHSIA GYM', 'interior', legend(INT, {'k': 'overworld:pokeball'}), g.rows(),
        warps=[{'x': 6, 'y': 9, 'to': 'fuchsia_city', 'x2': 11, 'y2': 8, 'dir': 'N'},
               {'x': 7, 'y': 9, 'to': 'fuchsia_city', 'x2': 12, 'y2': 8, 'dir': 'N'}],
        npcs=[
            {'id': 'fgym_a', 'sprite': 'rocker', 'x': 2, 'y': 5, 'dir': 'E', 'type': 'sight', 'sight': 3, 'battle': 'fuchsia_gym_trainer_a', 'flag': 'fgym_a_done', 'dialog': 'fuchsia_gym_trainer_a'},
            {'id': 'fgym_b', 'sprite': 'rocker', 'x': 11, 'y': 5, 'dir': 'W', 'type': 'sight', 'sight': 3, 'battle': 'fuchsia_gym_trainer_b', 'flag': 'fgym_b_done', 'dialog': 'fuchsia_gym_trainer_b'},
            {'id': 'koga', 'sprite': 'gym_leader_koga', 'x': 6, 'y': 1, 'dir': 'S', 'type': 'static', 'battle': 'koga', 'flag': 'koga_done',
             'script': [['text', 'KOGA: Fwahaha! Poison-type FAKEMON are the deadliest!'],
                        ['battle', 'koga', 'koga_defeated'],
                        ['give_badge', 'soul'], ['sound', 'badge'], ['give_item', 'tm06', 1],
                        ['set_flag', 'koga_defeated'],
                        ['text', 'KOGA: Take TM06! You earned the SOUL BADGE!']]} ,
            {'id': 'guide', 'sprite': 'gym_guide', 'x': 10, 'y': 8, 'dir': 'W', 'type': 'static',
             'script': [["text", "GYM GUIDE: Poison is weak to GROUND and PSYCHIC! Watch for toxic damage!"]]} ,
        ],
        items=[{'x': 1, 'y': 8, 'item': 'tm06', 'count': 1, 'flag': 'gym_tm06', 'cond_flag': 'koga_defeated'}],
        events=[]))

if __name__ == '__main__':
    build()
    print('maps H written')
