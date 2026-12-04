"""Maps part D: the Lavender Town leg of the walkthrough (GameFAQs 64175 order:
Vermilion -> Route 11 -> Route 12 -> Lavender Town -> Pokemon Tower).

Connections for this leg are owned by maps_b.py (it writes
data/map_connections.json): route11.E<->route12.W (offset 0),
route12.S<->lavender_town.N (offset 6).
Run order: maps_a.py, maps_b.py, maps_c.py, maps_d.py.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maps_common import M, write, legend, OW, TOWN, INT
from maps_a import G, border, house
from maps_b import simple_interior

def build():
    # ---------------- ROUTE 12 12x20 (west: Route 11, south: Lavender Town) ----------------
    g = G(12, 20)
    border(g, 't')
    g.vline(0, 9, 10, 'p')     # west -> Route 11
    g.hline(0, 11, 9, 'p'); g.hline(0, 11, 10, 'p')
    g.vline(5, 0, 19, 'p'); g.vline(6, 0, 19, 'p')
    g.hline(5, 6, 19, 'p')     # south -> Lavender Town
    for (x, y) in [(1,2),(3,3),(8,2),(10,4),(2,6),(9,7),(1,11),(10,12),(3,14),(8,16),(1,17),(10,18),(2,18),(9,4)]:
        g.set(x, y, 'G')
    for (x, y) in [(4,2),(7,8),(2,12),(9,14)]:
        g.set(x, y, 'f')
    g.set(8, 1, 'n'); g.set(2, 8, 'n')
    write(M('route12', 'ROUTE 12', 'overworld', legend(OW), g.rows(),
        warps=[],
        npcs=[
            {'id': 'r12a', 'sprite': 'youngster', 'x': 9, 'y': 5, 'dir': 'W', 'type': 'sight', 'sight': 2, 'battle': 'route12_youngster', 'flag': 'r12a_done', 'dialog': 'route12_youngster'},
            {'id': 'r12b', 'sprite': 'fisher', 'x': 2, 'y': 15, 'dir': 'E', 'type': 'sight', 'sight': 2, 'battle': 'route12_fisher', 'flag': 'r12b_done', 'dialog': 'route12_fisher'},
            {'id': 'lass', 'sprite': 'lass', 'x': 7, 'y': 12, 'dir': 'N', 'type': 'look'},
        ],
        encounters={'grass': {'rate': 25, 'slots': [
            {'species': 16, 'level': 28, 'weight': 20}, {'species': 43, 'level': 28, 'weight': 20},
            {'species': 48, 'level': 28, 'weight': 10}, {'species': 69, 'level': 29, 'weight': 10},
            {'species': 17, 'level': 30, 'weight': 10}, {'species': 44, 'level': 30, 'weight': 5},
            {'species': 70, 'level': 30, 'weight': 5}, {'species': 16, 'level': 31, 'weight': 5},
            {'species': 48, 'level': 31, 'weight': 5}, {'species': 43, 'level': 30, 'weight': 10}]}},
        items=[],
        hidden=[{'x': 10, 'y': 17, 'item': 'super_potion', 'count': 1, 'flag': 'r12_h_superpotion'}],
        events=[
            {'id': 'sign_west', 'x': 2, 'y': 8, 'trigger': 'interact', 'script': [['text', 'ROUTE 11 west - VERMILION CITY!']]} ,
            {'id': 'sign_south', 'x': 8, 'y': 1, 'trigger': 'interact', 'script': [['text', 'ROUTE 12 - LAVENDER TOWN south, past the POKEMON TOWER gate!']]} ,
        ]))

    # ---------------- LAVENDER TOWN 24x20 (north: Route 12) ----------------
    g = G(24, 20)
    border(g, 't')
    g.hline(11, 12, 0, 'p')    # north -> Route 12
    g.hline(11, 12, 19, 'p')   # south -> Route 10
    g.vline(23, 9, 10, 'p')    # east -> Route 8
    g.vline(11, 0, 19, 'p'); g.vline(12, 0, 19, 'p')
    g.hline(3, 20, 8, 'p'); g.hline(3, 20, 16, 'p')
    for (x, y) in [(1,2),(5,2),(18,2),(22,3),(2,12),(6,13),(17,12),(21,13),(2,18),(8,18),(15,18),(22,18)]:
        g.set(x, y, 'f')
    house(g, 3, 4); g.set(5, 4, 'M')    # mart
    house(g, 16, 4); g.set(18, 4, 'C')  # center
    g.rect(9, 3, 6, 1, 'D'); g.rect(9, 4, 6, 2, 'R'); g.rect(9, 6, 6, 1, 'H')
    g.set(10, 6, 'O'); g.set(13, 6, 'O'); g.rect(9, 7, 6, 1, 'H'); g.set(11, 7, 'd'); g.set(12, 7, 'd')
    house(g, 3, 12); house(g, 16, 12)    # houses
    g.set(10, 10, 'n'); g.set(13, 17, 'n'); g.set(14, 10, 'n'); g.set(14, 18, 'n'); g.set(22, 8, 'n')   # city / north / tower / south / east signs
    write(M('lavender_town', 'LAVENDER TOWN', 'overworld', legend(OW, TOWN), g.rows(),
        warps=[
            {'x': 5, 'y': 8, 'to': 'lavender_mart', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 18, 'y': 8, 'to': 'lavender_center', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 11, 'y': 7, 'to': 'pokemon_tower', 'x2': 4, 'y2': 16, 'dir': 'S'},
            {'x': 12, 'y': 7, 'to': 'pokemon_tower', 'x2': 5, 'y2': 16, 'dir': 'S'},
            {'x': 5, 'y': 16, 'to': 'lavender_house', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 18, 'y': 16, 'to': 'lavender_house2', 'x2': 4, 'y2': 7, 'dir': 'S'},
        ],
        npcs=[
            {'id': 'oldman', 'sprite': 'fisher', 'x': 7, 'y': 12, 'dir': 'E', 'type': 'static',
             'script': [['text', 'OLD MAN: The POKEMON TOWER is north. Restless spirits... bring a SILPH SCOPE someday!']]} ,
            {'id': 'girl', 'sprite': 'girl_twin', 'x': 15, 'y': 10, 'dir': 'S', 'type': 'wander'},
            {'id': 'youngster', 'sprite': 'youngster', 'x': 20, 'y': 18, 'dir': 'W', 'type': 'look',
             'script': [['text', 'LAVENDER is quiet... too quiet!']]} ,
        ],
        encounters={'grass': {'rate': 0, 'slots': []}},
        items=[],
        hidden=[{'x': 22, 'y': 18, 'item': 'hyper_potion', 'count': 1, 'flag': 'lav_h_hyperpotion'}],
        events=[
            {'id': 'sign_city', 'x': 10, 'y': 10, 'trigger': 'interact', 'script': [['text', 'LAVENDER TOWN - A Noble Town Mourning the Departed!']]} ,
            {'id': 'sign_north', 'x': 13, 'y': 17, 'trigger': 'interact', 'script': [['text', 'ROUTE 12 north']]} ,
            {'id': 'sign_tower', 'x': 14, 'y': 10, 'trigger': 'interact', 'script': [['text', 'POKEMON TOWER (north) - A memorial to fallen FAKEMON. Do not disturb the spirits!']]} ,
            {'id': 'sign_south', 'x': 14, 'y': 18, 'trigger': 'interact', 'script': [['text', 'ROUTE 10 south - through ROCK TUNNEL to ROUTE 9 and CERULEAN CITY!']]} ,
            {'id': 'sign_east', 'x': 22, 'y': 8, 'trigger': 'interact', 'script': [['text', 'ROUTE 8 east - CELADON CITY!']]} ,
        ]))

    simple_interior('lavender_center', 'FAKEMON CENTER', 'lavender_town', 5, 9, [
        {'id': 'nurse', 'sprite': 'nurse', 'x': 4, 'y': 1, 'dir': 'S', 'type': 'static',
         'script': [['text', '{center:greeting}'], ['heal'], ['sound', 'heal'], ['text', '{center:healed}']]} ,
        {'id': 'pc_user', 'sprite': 'girl_twin', 'x': 1, 'y': 2, 'dir': 'E', 'type': 'static',
         'script': [["text", "It's the FAKEMON STORAGE SYSTEM!"], ['pc']]}], floor=',')
    simple_interior('lavender_mart', 'FAKEMON MART', 'lavender_town', 18, 9, [
        {'id': 'clerk', 'sprite': 'mart_clerk', 'x': 4, 'y': 1, 'dir': 'S', 'type': 'static',
         'script': [['text', '{mart:greeting}'], ['mart', ['potion', 'super_potion', 'poke_ball', 'great_ball', 'antidote', 'parlyz_heal', 'burn_heal', 'awakening', 'escape_rope', 'repel', 'super_repel']]]}],
        extra=lambda g: (g.set(1, 1, 'S'), g.set(8, 1, 'S'), g.set(1, 4, 'S'), g.set(8, 4, 'S')))
    simple_interior('lavender_house', 'LAVENDER HOUSE', 'lavender_town', 5, 17, [
        {'id': 'woman', 'sprite': 'lass', 'x': 6, 'y': 3, 'dir': 'W', 'type': 'static',
         'script': [["text", "WOMAN: My husband prays at the POKEMON TOWER every day..."]]}],
        extra=lambda g: (g.rect(1, 1, 3, 2, 'E'), g.set(7, 1, 'V'), g.rect(2, 4, 6, 2, 'T')))
    simple_interior('lavender_house2', "MR. FUJI'S HOUSE", 'lavender_town', 18, 17, [
        {'id': 'fuji', 'sprite': 'oak', 'x': 6, 'y': 3, 'dir': 'W', 'type': 'static',
         'script': [["if_not_flag", "got_hm02",
                     [["text", "MR. FUJI: The tower holds the spirits of fallen FAKEMON..."],
                      ["give_item", "hm02", 1], ["set_flag", "got_hm02"],
                      ["text", "MR. FUJI: Take HM02 FLY - it whisks you back to any town you've visited!"]],
                     [["text", "MR. FUJI: The tower holds the spirits of fallen FAKEMON. One day, the SILPH SCOPE will let us see them..."]]]]}],
        extra=lambda g: (g.rect(1, 1, 3, 2, 'E'), g.set(7, 1, 'V'), g.rect(2, 4, 6, 2, 'T')))

    # ---------------- POKEMON TOWER 10x18 (entered from Lavender Town) ----------------
    g = G(10, 18, ',')
    border(g, 'W', 'NESW')
    g.rect(4, 17, 2, 1, 'm')           # exit mat (walkable warp tiles)
    for (x, y) in [(2,4),(7,4),(2,9),(7,9),(2,13),(7,13)]:
        g.set(x, y, 'B')                # pillars
    g.set(8, 2, 'k')                    # elixer ball
    g.set(1, 8, 'k')                    # rare candy ball
    write(M('pokemon_tower', 'POKEMON TOWER', 'interior', legend(INT, {'k': 'overworld:pokeball'}), g.rows(),
        warps=[{'x': 4, 'y': 17, 'to': 'lavender_town', 'x2': 11, 'y2': 8, 'dir': 'N'},
               {'x': 5, 'y': 17, 'to': 'lavender_town', 'x2': 12, 'y2': 8, 'dir': 'N'}],
        npcs=[
            {'id': 'tca', 'sprite': 'psychic', 'x': 2, 'y': 6, 'dir': 'E', 'type': 'sight', 'sight': 1, 'battle': 'tower_channeler_a', 'flag': 'tca_done', 'dialog': 'tower_channeler_a'},
            {'id': 'tcb', 'sprite': 'psychic', 'x': 7, 'y': 10, 'dir': 'W', 'type': 'sight', 'sight': 1, 'battle': 'tower_channeler_b', 'flag': 'tcb_done', 'dialog': 'tower_channeler_b'},
            {'id': 'tcc', 'sprite': 'psychic', 'x': 2, 'y': 15, 'dir': 'E', 'type': 'sight', 'sight': 1, 'battle': 'tower_channeler_c', 'flag': 'tcc_done', 'dialog': 'tower_channeler_c'},
            {'id': 'rival4', 'sprite': 'rival', 'x': 4, 'y': 1, 'dir': 'S', 'type': 'static', 'battle': 'rival4', 'flag': 'rival4_done',
             'script': [['text', 'RIVAL: {player}! You made it to the top! Too bad - I win this one!'],
                        ['battle', 'rival4', 'rival4_done'],
                        ['text', 'RIVAL: Hmph! The TOWER is next. See you at the top someday!']]} ,
        ],
        encounters={'grass': {'rate': 0, 'slots': []}},
        items=[{'x': 8, 'y': 2, 'item': 'elixer', 'count': 1, 'flag': 'tower_elixer'},
               {'x': 1, 'y': 8, 'item': 'rare_candy', 'count': 1, 'flag': 'tower_candy'}],
        events=[
            {'id': 'marowak', 'x': 5, 'y': 1, 'trigger': 'interact',
             'script': [['text', 'The spirit of a mother MAROWAK stirs... It cannot be calmed without the SILPH SCOPE!']]} ,
        ]))

if __name__ == '__main__':
    build()
    print('maps D written')
