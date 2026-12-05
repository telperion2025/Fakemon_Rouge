"""Maps part C: the post-Cerulean leg of the walkthrough (GameFAQs 64175 order:
Cerulean -> Route 5 -> Underground Path -> Route 6 -> Vermilion City ->
S.S. Anne -> Route 11 -> Vermilion Gym).

Seamless connections for this leg are owned by maps_b.py (it writes
data/map_connections.json): cerulean_city.S<->route5.N (offset 6),
route6.S<->vermilion_city.N (offset 6), vermilion_city.E<->route11.W (offset 0).
Run order: maps_a.py, maps_b.py, maps_c.py.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maps_common import M, write, legend, OW, TOWN, INT, CAVE
from maps_a import G, border, house
from maps_b import simple_interior

def build():
    # ---------------- ROUTE 5 12x20 (north: Cerulean, south: Underground Path house) ----------------
    g = G(12, 20)
    border(g, 't')
    g.hline(5, 6, 0, 'p')      # north -> Cerulean City
    g.vline(5, 0, 18, 'p'); g.vline(6, 0, 18, 'p')
    g.hline(0, 11, 18, 'p')     # south street in front of the entrance house
    for (x, y) in [(1,2),(3,3),(8,2),(10,3),(2,6),(9,7),(1,9),(10,9),(3,12),(1,15),(2,17)]:
        g.set(x, y, 'G')
    for (x, y) in [(4,2),(7,5),(2,13),(9,11)]:
        g.set(x, y, 'f')
    house(g, 7, 13)            # Underground Path north entrance, door (9,17)
    g.set(3, 18, 'n'); g.set(8, 1, 'n')
    write(M('route5', 'ROUTE 5', 'overworld', legend(OW, TOWN), g.rows(),
        warps=[{'x': 9, 'y': 17, 'to': 'underground_path', 'x2': 2, 'y2': 3, 'dir': 'W'}],
        npcs=[
            {'id': 'r5a', 'sprite': 'lass', 'x': 8, 'y': 4, 'dir': 'S', 'type': 'sight', 'sight': 3, 'battle': 'route5_lass', 'flag': 'r5a_done', 'dialog': 'route5_lass'},
            {'id': 'hiker', 'sprite': 'hiker', 'x': 2, 'y': 10, 'dir': 'E', 'type': 'wander'},
        ],
        encounters={'grass': {'rate': 25, 'slots': [
            {'species': 16, 'level': 13, 'weight': 20}, {'species': 43, 'level': 13, 'weight': 20},
            {'species': 69, 'level': 13, 'weight': 10}, {'species': 52, 'level': 14, 'weight': 10},
            {'species': 56, 'level': 14, 'weight': 10}, {'species': 63, 'level': 14, 'weight': 5},
            {'species': 16, 'level': 15, 'weight': 5}, {'species': 17, 'level': 16, 'weight': 5},
            {'species': 43, 'level': 16, 'weight': 5}, {'species': 52, 'level': 15, 'weight': 10}]}},
        items=[],
        hidden=[{'x': 1, 'y': 17, 'item': 'ether', 'count': 1, 'flag': 'r5_h_ether'}],
        events=[
            {'id': 'sign_route', 'x': 8, 'y': 1, 'trigger': 'interact', 'script': [['text', 'ROUTE 5 - CERULEAN CITY north']]} ,
            {'id': 'sign_ug', 'x': 3, 'y': 18, 'trigger': 'interact', 'script': [['text', 'UNDERGROUND PATH entrance - through to ROUTE 6 and VERMILION CITY!']]} ,
        ]))

    # ---------------- UNDERGROUND PATH 16x8 (cave; west -> Route 5, east -> Route 6) ----------------
    g = G(16, 8, '.')
    border(g, '#')
    for (x, y) in [(3,1),(12,1),(6,6),(10,6),(2,6),(13,2)]:
        g.set(x, y, 'o')
    g.set(0, 3, 'c'); g.set(0, 4, 'c')     # west holes -> Route 5
    g.set(15, 3, 'c'); g.set(15, 4, 'c')   # east holes -> Route 6
    g.set(8, 1, 'n')
    g.set(7, 4, 'k')                        # ether ball
    write(M('underground_path', 'UNDERGROUND PATH', 'cave',
            legend(CAVE, {'k': 'overworld:pokeball', 'n': 'overworld:sign', 'c': 'overworld:cave_hole'}), g.rows(),
        warps=[
            {'x': 1, 'y': 3, 'to': 'route5', 'x2': 9, 'y2': 18, 'dir': 'S'},
            {'x': 1, 'y': 4, 'to': 'route5', 'x2': 9, 'y2': 18, 'dir': 'S'},
            {'x': 14, 'y': 3, 'to': 'route6', 'x2': 6, 'y2': 6, 'dir': 'N'},
            {'x': 14, 'y': 4, 'to': 'route6', 'x2': 6, 'y2': 6, 'dir': 'N'},
        ],
        npcs=[
            {'id': 'girl', 'sprite': 'girl_twin', 'x': 5, 'y': 2, 'dir': 'S', 'type': 'static',
             'script': [["text", "It's dark in here! But I know the way to VERMILION!"]]} ,
            {'id': 'gentleman', 'sprite': 'gentleman', 'x': 10, 'y': 5, 'dir': 'N', 'type': 'look',
             'script': [['text', 'The UNDERGROUND PATH connects ROUTE 5 and ROUTE 6!']]} ,
        ],
        encounters={'cave': {'rate': 0, 'slots': []}},
        items=[{'x': 7, 'y': 4, 'item': 'ether', 'count': 1, 'flag': 'ug_ether'}],
        hidden=[{'x': 12, 'y': 2, 'item': 'full_restore', 'count': 1, 'flag': 'ug_fullrestore'}],
        events=[{'id': 'sign', 'x': 8, 'y': 1, 'trigger': 'interact', 'script': [['text', 'UNDERGROUND PATH - ROUTE 5 west, ROUTE 6 east']]} ]))

    # ---------------- ROUTE 6 12x20 (north: Underground Path house, south: Vermilion) ----------------
    g = G(12, 20)
    border(g, 't')
    g.vline(5, 0, 19, 'p'); g.vline(6, 0, 19, 'p')
    g.hline(5, 6, 19, 'p')     # south -> Vermilion City
    for (x, y) in [(1,3),(3,4),(8,3),(10,5),(2,7),(9,9),(1,11),(10,12),(3,14),(8,15),(1,17),(10,17),(2,18)]:
        g.set(x, y, 'G')
    for (x, y) in [(4,7),(7,10),(2,12)]:
        g.set(x, y, 'f')
    house(g, 4, 1)             # Underground Path south entrance, door (6,5)
    g.set(8, 1, 'n')
    write(M('route6', 'ROUTE 6', 'overworld', legend(OW, TOWN), g.rows(),
        warps=[{'x': 6, 'y': 5, 'to': 'underground_path', 'x2': 13, 'y2': 3, 'dir': 'E'}],
        npcs=[
            {'id': 'r6a', 'sprite': 'youngster', 'x': 2, 'y': 8, 'dir': 'E', 'type': 'sight', 'sight': 2, 'battle': 'route6_youngster', 'flag': 'r6a_done', 'dialog': 'route6_youngster'},
            {'id': 'r6b', 'sprite': 'lass', 'x': 9, 'y': 12, 'dir': 'W', 'type': 'sight', 'sight': 2, 'battle': 'route6_lass', 'flag': 'r6b_done', 'dialog': 'route6_lass'},
        ],
        encounters={'grass': {'rate': 20, 'slots': [
            {'species': 16, 'level': 13, 'weight': 20}, {'species': 43, 'level': 13, 'weight': 20},
            {'species': 52, 'level': 14, 'weight': 10}, {'species': 56, 'level': 14, 'weight': 10},
            {'species': 54, 'level': 15, 'weight': 10}, {'species': 63, 'level': 15, 'weight': 5},
            {'species': 16, 'level': 16, 'weight': 5}, {'species': 19, 'level': 16, 'weight': 5},
            {'species': 52, 'level': 17, 'weight': 5}, {'species': 27, 'level': 15, 'weight': 10}]}},
        items=[],
        hidden=[{'x': 1, 'y': 3, 'item': 'antidote', 'count': 1, 'flag': 'r6_h_antidote'}],
        events=[{'id': 'sign', 'x': 8, 'y': 1, 'trigger': 'interact', 'script': [['text', 'ROUTE 6 - VERMILION CITY south']]} ]))

    # ---------------- VERMILION CITY 24x20 ----------------
    g = G(24, 20)
    border(g, 't')
    g.hline(11, 12, 0, 'p')    # north -> Route 6
    g.vline(11, 0, 19, 'p'); g.vline(12, 0, 19, 'p')
    g.hline(3, 20, 8, 'p'); g.hline(3, 20, 16, 'p')
    g.vline(23, 9, 10, 'p')    # east -> Route 11
    g.rect(18, 1, 5, 4, 'w')   # harbor
    g.rect(21, 4, 2, 2, 's')   # pier (board the S.S. Anne at (22,4))
    for (x, y) in [(1,2),(5,2),(2,12),(6,13),(2,18),(8,18),(15,18),(22,18),(20,12),(16,13)]:
        g.set(x, y, 'f')
    house(g, 3, 4); g.set(5, 4, 'M')    # mart
    house(g, 16, 4); g.set(18, 4, 'C')  # center
    g.rect(9, 3, 6, 1, 'D'); g.rect(9, 4, 6, 2, 'R'); g.rect(9, 6, 6, 1, 'H')
    g.set(10, 6, 'O'); g.set(13, 6, 'O'); g.rect(9, 7, 6, 1, 'H'); g.set(11, 7, 'd'); g.set(12, 7, 'd')
    g.set(9, 2, 'Y')                     # gym
    house(g, 3, 12); house(g, 16, 12)    # fan club + house
    g.set(10, 10, 'n'); g.set(13, 17, 'n'); g.set(20, 6, 'n'); g.set(22, 8, 'n')
    write(M('vermilion_city', 'VERMILION CITY', 'overworld', legend(OW, TOWN), g.rows(),
        warps=[
            {'x': 5, 'y': 8, 'to': 'vermilion_mart', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 18, 'y': 8, 'to': 'vermilion_center', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 11, 'y': 7, 'to': 'vermilion_gym', 'x2': 6, 'y2': 8, 'dir': 'S'},
            {'x': 12, 'y': 7, 'to': 'vermilion_gym', 'x2': 7, 'y2': 8, 'dir': 'S'},
            {'x': 5, 'y': 16, 'to': 'vermilion_fanclub', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 18, 'y': 16, 'to': 'vermilion_house', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 22, 'y': 4, 'to': 'ss_anne', 'x2': 6, 'y2': 8, 'dir': 'S'},
        ],
        npcs=[
            {'id': 'sailor', 'sprite': 'fisher', 'x': 19, 'y': 6, 'dir': 'S', 'type': 'look',
             'script': [['text', 'SAILOR: The S.S. ANNE is docked at the pier, north-east!']]} ,
            {'id': 'trader', 'sprite': 'gentleman', 'x': 15, 'y': 13, 'dir': 'W', 'type': 'static',
             'script': [["text", "I traded my SPEAROW for a FARFETCH'D! ...once trading exists, that is."]]} ,
            {'id': 'lass', 'sprite': 'lass', 'x': 7, 'y': 12, 'dir': 'E', 'type': 'wander'},
        ],
        encounters={'grass': {'rate': 0, 'slots': []}},
        items=[],
        hidden=[{'x': 1, 'y': 18, 'item': 'great_ball', 'count': 1, 'flag': 'verm_h_greatball'}],
        events=[
            {'id': 'sign_city', 'x': 10, 'y': 10, 'trigger': 'interact', 'script': [['text', 'VERMILION CITY - The Port of Exquisite Sunsets!']]} ,
            {'id': 'sign_south', 'x': 13, 'y': 17, 'trigger': 'interact', 'script': [['text', 'ROUTE 6 north - UNDERGROUND PATH to CERULEAN']]} ,
            {'id': 'sign_port', 'x': 20, 'y': 6, 'trigger': 'interact', 'script': [['text', 'VERMILION PORT - The S.S. ANNE is at the pier!']]} ,
            {'id': 'sign_east', 'x': 22, 'y': 8, 'trigger': 'interact', 'script': [['text', 'ROUTE 11 east - beyond: ROUTE 12, LAVENDER TOWN (someday)']]} ,
        ]))

    simple_interior('vermilion_center', 'FAKEMON CENTER', 'vermilion_city', 5, 9, [
        {'id': 'nurse', 'sprite': 'nurse', 'x': 4, 'y': 1, 'dir': 'S', 'type': 'static',
         'script': [['text', '{center:greeting}'], ['heal'], ['sound', 'heal'], ['text', '{center:healed}']]} ,
        {'id': 'pc_user', 'sprite': 'girl_twin', 'x': 1, 'y': 2, 'dir': 'E', 'type': 'static',
         'script': [["text", "It's the FAKEMON STORAGE SYSTEM!"], ['pc']]}], floor=',')
    simple_interior('vermilion_mart', 'FAKEMON MART', 'vermilion_city', 18, 9, [
        {'id': 'clerk', 'sprite': 'mart_clerk', 'x': 4, 'y': 1, 'dir': 'S', 'type': 'static',
         'script': [['text', '{mart:greeting}'], ['mart', ['potion', 'super_potion', 'poke_ball', 'great_ball', 'antidote', 'parlyz_heal', 'burn_heal', 'awakening', 'escape_rope', 'repel', 'super_repel']]]}],
        extra=lambda g: (g.set(1, 1, 'S'), g.set(8, 1, 'S'), g.set(1, 4, 'S'), g.set(8, 4, 'S')))
    simple_interior('vermilion_fanclub', 'FAKEMON FAN CLUB', 'vermilion_city', 5, 17, [
        {'id': 'chairman', 'sprite': 'gentleman', 'x': 6, 'y': 3, 'dir': 'W', 'type': 'static',
         'script': [['text', 'CHAIRMAN: My PIKACHU is the cutest in KANTO! ...I wish. Show me your FAKEDEX!']]} ,
        {'id': 'lady', 'sprite': 'girl_twin', 'x': 2, 'y': 5, 'dir': 'E', 'type': 'static',
         'script': [['text', 'I joined the FAN CLUB for the CLEFAIRY!']]}],
        extra=lambda g: (g.rect(1, 1, 3, 2, 'E'), g.set(7, 1, 'V'), g.rect(2, 4, 6, 2, 'T')))
    simple_interior('vermilion_house', 'VERMILION HOUSE', 'vermilion_city', 18, 17, [
        {'id': 'oldman', 'sprite': 'fisher', 'x': 6, 'y': 3, 'dir': 'W', 'type': 'static',
         'script': [['text', 'OLD MAN: VERMILION GYM is run by LT. SURGE! ELECTRIC types! Use WATER or GROUND moves!']]},
        {'id': 'trader', 'sprite': 'sailor' if False else 'fisher', 'x': 2, 'y': 3, 'dir': 'E', 'type': 'static',
         'script': [['text', "SAILOR: A bird for a bird! My FARFETCH'D for your SPEAROW!"],
                    ['trade', 'trade_spearow_farfetchd'],
                    ['text', 'SAILOR: Fair winds!']]}],
        extra=lambda g: (g.rect(1, 1, 3, 2, 'E'), g.set(7, 1, 'V'), g.rect(2, 4, 6, 2, 'T')))

    # ---------------- VERMILION GYM 14x10 ----------------
    g = G(14, 10, ',')
    border(g, 'W', 'NESW')
    g.rect(6, 9, 2, 1, 'c')
    g.vline(6, 2, 9, 'c'); g.vline(7, 2, 9, 'c')
    g.rect(1, 2, 2, 1, 'B'); g.rect(11, 2, 2, 1, 'B')   # trash cans (decor)
    write(M('vermilion_gym', 'VERMILION GYM', 'interior', legend(INT), g.rows(),
        warps=[{'x': 6, 'y': 9, 'to': 'vermilion_city', 'x2': 11, 'y2': 8, 'dir': 'N'},
               {'x': 7, 'y': 9, 'to': 'vermilion_city', 'x2': 12, 'y2': 8, 'dir': 'N'}],
        npcs=[
            {'id': 'vgym', 'sprite': 'youngster', 'x': 2, 'y': 5, 'dir': 'E', 'type': 'sight', 'sight': 3, 'battle': 'vermilion_gym_trainer', 'flag': 'vgym_done', 'dialog': 'vermilion_gym_trainer'},
            {'id': 'surge', 'sprite': 'gym_leader_surge', 'x': 6, 'y': 1, 'dir': 'S', 'type': 'static', 'battle': 'surge', 'flag': 'surge_done',
             'script': [['text', 'LT. SURGE: Welcome to VERMILION GYM! Want the THUNDER BADGE? Too bad!'],
                        ['battle', 'surge', 'surge_defeated'],
                        ['give_badge', 'thunder'], ['sound', 'badge'], ['give_item', 'tm24', 1],
                        ['set_flag', 'surge_defeated'],
                        ['text', 'LT. SURGE: You earned the THUNDER BADGE! Take TM24 - THUNDERBOLT!']]}, 
            {'id': 'guide', 'sprite': 'gym_guide', 'x': 11, 'y': 8, 'dir': 'W', 'type': 'static',
             'script': [['text', 'GYM GUIDE: ELECTRIC beats WATER and FLYING! GROUND moves have no effect!']]} ,
        ],
        items=[], events=[]))

    # ---------------- S.S. ANNE 14x10 (boarded from the Vermilion pier) ----------------
    g = G(14, 10, '.')
    border(g, 'W', 'NESW')
    g.set(5, 1, 'W'); g.set(7, 1, 'W')      # captain's cabin walls
    g.set(1, 1, 'B'); g.set(12, 1, 'B')     # luggage
    g.rect(6, 9, 2, 1, 'm')                 # gangway
    g.set(12, 8, 'k')                       # pp_up ball
    write(M('ss_anne', 'S.S. ANNE', 'interior', legend(INT, {'k': 'overworld:pokeball'}), g.rows(),
        warps=[{'x': 6, 'y': 9, 'to': 'vermilion_city', 'x2': 22, 'y2': 5, 'dir': 'N'},
               {'x': 7, 'y': 9, 'to': 'vermilion_city', 'x2': 22, 'y2': 5, 'dir': 'N'}],
        npcs=[
            {'id': 'captain', 'sprite': 'officer', 'x': 6, 'y': 1, 'dir': 'S', 'type': 'static',
             'script': [["text", "CAPTAIN: I'm seasick... but a deal's a deal! Take this!"],
                        ['give_item', 'hm01', 1], ['set_flag', 'got_cut'],
                        ['text', 'CAPTAIN: HM01 is CUT! A FAKEMON that knows it can cut down small trees! The ship departs soon!']]} ,
            {'id': 'sailor', 'sprite': 'fisher', 'x': 2, 'y': 5, 'dir': 'E', 'type': 'sight', 'sight': 2, 'battle': 'ss_anne_sailor', 'flag': 'ssa_sailor_done', 'dialog': 'ss_anne_sailor'},
            {'id': 'youngster', 'sprite': 'youngster', 'x': 11, 'y': 4, 'dir': 'W', 'type': 'sight', 'sight': 2, 'battle': 'ss_anne_youngster', 'flag': 'ssa_youngster_done', 'dialog': 'ss_anne_youngster'},
        ],
        encounters={'grass': {'rate': 0, 'slots': []}},
        items=[{'x': 12, 'y': 8, 'item': 'pp_up', 'count': 1, 'flag': 'ssa_pp_up'}],
        events=[]))

    # ---------------- ROUTE 11 12x12 (west: Vermilion City) ----------------
    g = G(12, 12)
    border(g, 't')
    g.vline(0, 9, 10, 'p')     # west -> Vermilion City
    g.hline(0, 11, 9, 'p'); g.hline(0, 11, 10, 'p')
    for (x, y) in [(2,2),(5,3),(8,2),(10,4),(3,6),(7,7),(1,7),(9,5),(4,8),(6,4),(2,4),(10,7)]:
        g.set(x, y, 'G')
    for (x, y) in [(5,1),(8,6)]:
        g.set(x, y, 'f')
    g.set(10, 8, 'n')
    write(M('route11', 'ROUTE 11', 'overworld', legend(OW), g.rows(),
        warps=[],
        npcs=[
            {'id': 'r11a', 'sprite': 'youngster', 'x': 3, 'y': 4, 'dir': 'S', 'type': 'sight', 'sight': 3, 'battle': 'route11_youngster_a', 'flag': 'r11a_done', 'dialog': 'route11_youngster_a'},
            {'id': 'r11b', 'sprite': 'youngster', 'x': 8, 'y': 7, 'dir': 'N', 'type': 'sight', 'sight': 2, 'battle': 'route11_youngster_b', 'flag': 'r11b_done', 'dialog': 'route11_youngster_b'},
            {'id': 'hiker', 'sprite': 'hiker', 'x': 6, 'y': 2, 'dir': 'S', 'type': 'wander'},
        ],
        encounters={'grass': {'rate': 25, 'slots': [
            {'species': 23, 'level': 14, 'weight': 20}, {'species': 27, 'level': 14, 'weight': 20},
            {'species': 16, 'level': 15, 'weight': 10}, {'species': 21, 'level': 15, 'weight': 10},
            {'species': 23, 'level': 16, 'weight': 10}, {'species': 27, 'level': 16, 'weight': 10},
            {'species': 21, 'level': 17, 'weight': 5}, {'species': 16, 'level': 17, 'weight': 5},
            {'species': 19, 'level': 15, 'weight': 5}, {'species': 52, 'level': 15, 'weight': 5}]}},
        items=[],
        hidden=[{'x': 2, 'y': 2, 'item': 'ether', 'count': 1, 'flag': 'r11_h_ether'}],
        events=[{'id': 'sign', 'x': 10, 'y': 8, 'trigger': 'interact', 'script': [['text', 'ROUTE 12 east - LAVENDER TOWN and the POKEMON TOWER!']]} ]))

if __name__ == '__main__':
    build()
    print('maps C written')
