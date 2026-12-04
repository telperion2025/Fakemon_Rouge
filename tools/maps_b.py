"""Maps part B: Pewter City + gym, Route 3, Mt. Moon, Route 4, Cerulean City + gym,
Route 24, interiors, and data/map_connections.json."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maps_common import M, write, write_connections, legend, OW, TOWN, INT, CAVE
from maps_a import G, border, house

def simple_interior(mid, name, warp_to, tx, ty, npcs, extra=None, floor='.'):
    g = G(10, 9, floor)
    border(g, 'W', 'NESW')
    g.set(4, 8, 'm'); g.set(5, 8, 'm')
    g.rect(2, 2, 6, 1, 'K')
    if extra: extra(g)
    write(M(mid, name, 'interior', legend(INT), g.rows(),
            warps=[{'x': 4, 'y': 8, 'to': warp_to, 'x2': tx, 'y2': ty, 'dir': 'N'},
                   {'x': 5, 'y': 8, 'to': warp_to, 'x2': tx, 'y2': ty, 'dir': 'N'}],
            npcs=npcs, events=[]))

NERD_SCRIPT = [
    ['if_flag', 'chose_fossil',
     [['text', 'NERD: One fossil per customer! Choose wisely!']],
     [['text', 'NERD: I found two fossils in the rubble! Examine them - you can have ONE!']]],
]

def build():
    # ---------------- PEWTER CITY 24x20 ----------------
    g = G(24, 20)
    border(g, 't')
    g.hline(11, 11, 19, 'p')    # south -> Route 2
    g.vline(23, 9, 10, 'p')     # east -> Route 3
    g.vline(11, 0, 19, 'p'); g.vline(12, 0, 19, 'p')
    g.hline(3, 20, 8, 'p'); g.hline(3, 20, 16, 'p')
    for (x, y) in [(1,2),(5,2),(18,2),(22,3),(2,12),(6,13),(17,12),(21,13),(2,18),(8,18),(15,18),(22,18),(9,18),(14,2)]:
        g.set(x, y, 'f')
    house(g, 3, 4); g.set(5, 4, 'C')    # center
    house(g, 16, 4); g.set(18, 4, 'M')  # mart
    g.rect(9, 4, 5, 1, 'D'); g.rect(9, 5, 5, 2, 'R'); g.rect(9, 7, 5, 1, 'H')
    g.set(10, 7, 'O'); g.set(12, 7, 'O'); g.rect(9, 8, 5, 1, 'H'); g.set(11, 8, 'd')
    g.set(9, 3, 'n')                    # museum sign
    g.rect(9, 11, 6, 1, 'D'); g.rect(9, 12, 6, 2, 'R'); g.rect(9, 14, 6, 1, 'H')
    g.set(10, 14, 'O'); g.set(13, 14, 'O'); g.rect(9, 15, 6, 1, 'H'); g.set(11, 15, 'd'); g.set(12, 15, 'd')
    g.set(9, 10, 'Y')                   # gym sign
    house(g, 3, 12); house(g, 16, 12)
    g.set(10, 10, 'n'); g.set(13, 17, 'n')
    write(M('pewter_city', 'PEWTER CITY', 'overworld', legend(OW, TOWN),
        g.rows(),
        warps=[
            {'x': 5, 'y': 8, 'to': 'pewter_center', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 18, 'y': 8, 'to': 'pewter_mart', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 11, 'y': 8, 'to': 'pewter_museum', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 11, 'y': 15, 'to': 'pewter_gym', 'x2': 6, 'y2': 8, 'dir': 'S'},
            {'x': 12, 'y': 15, 'to': 'pewter_gym', 'x2': 7, 'y2': 8, 'dir': 'S'},
            {'x': 5, 'y': 16, 'to': 'pewter_house', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 18, 'y': 16, 'to': 'pewter_house2', 'x2': 4, 'y2': 7, 'dir': 'S'},
        ],
        npcs=[
            {'id': 'hiker', 'sprite': 'hiker', 'x': 8, 'y': 12, 'dir': 'E', 'type': 'wander'},
            {'id': 'lass', 'sprite': 'lass', 'x': 15, 'y': 10, 'dir': 'N', 'type': 'look'},
            {'id': 'youngster', 'sprite': 'youngster', 'x': 20, 'y': 18, 'dir': 'W', 'type': 'look',
             'script': [['text', 'MT. MOON is east! Watch out for ROCKETS!']]} ,
        ],
        encounters={'grass': {'rate': 0, 'slots': []}},
        items=[],
        events=[
            {'id': 'sign_city', 'x': 10, 'y': 10, 'trigger': 'interact', 'script': [['text', 'PEWTER CITY - Gray as stone!']]} ,
            {'id': 'sign_museum', 'x': 9, 'y': 3, 'trigger': 'interact', 'script': [['text', 'PEWTER MUSEUM OF SCIENCE - 50¥ admission']]} ,
        ]))

    simple_interior('pewter_center', 'FAKEMON CENTER', 'pewter_city', 5, 9, [
        {'id': 'nurse', 'sprite': 'nurse', 'x': 4, 'y': 1, 'dir': 'S', 'type': 'static',
         'script': [['text', '{center:greeting}'], ['heal'], ['sound', 'heal'], ['text', '{center:healed}']]} ,
        {'id': 'pc_user', 'sprite': 'girl_twin', 'x': 1, 'y': 2, 'dir': 'E', 'type': 'static',
         'script': [['text', 'It\'s BILL\'S FAKEMON STORAGE SYSTEM!'], ['pc']]}],
        floor=',')
    g_extra = None
    simple_interior('pewter_mart', 'FAKEMON MART', 'pewter_city', 18, 9, [
        {'id': 'clerk', 'sprite': 'mart_clerk', 'x': 4, 'y': 1, 'dir': 'S', 'type': 'static',
         'script': [['text', '{mart:greeting}'], ['mart', ['potion', 'super_potion', 'poke_ball', 'great_ball', 'antidote', 'parlyz_heal', 'burn_heal', 'awakening', 'escape_rope']]]}],
        extra=lambda g: (g.set(1, 1, 'S'), g.set(8, 1, 'S'), g.set(1, 4, 'S'), g.set(8, 4, 'S')))
    simple_interior('pewter_house', 'PEWTER HOUSE', 'pewter_city', 5, 17, [
        {'id': 'nerd', 'sprite': 'psychic', 'x': 6, 'y': 3, 'dir': 'W', 'type': 'static',
         'script': [['text', 'NERD: My FAKEMON evolved when I traded it! ...Oh wait, that needs a link cable.']]}],
        extra=lambda g: (g.rect(1, 1, 3, 2, 'E'), g.set(7, 1, 'V'), g.rect(2, 4, 6, 2, 'T')))
    simple_interior('pewter_house2', 'PEWTER HOUSE', 'pewter_city', 18, 17, [
        {'id': 'gym_guide2', 'sprite': 'gym_guide', 'x': 6, 'y': 3, 'dir': 'W', 'type': 'static',
         'script': [['text', 'The GYM LEADER here uses ROCK types! WATER and GRASS moves are super effective!']]}],
        extra=lambda g: (g.rect(1, 1, 3, 2, 'E'), g.set(7, 1, 'V'), g.rect(2, 4, 6, 2, 'T')))
    # museum
    g = G(10, 9, '.')
    border(g, 'W', 'NESW')
    g.set(4, 8, 'm')
    g.rect(1, 1, 8, 1, 'B'); g.rect(2, 4, 6, 2, 'T')
    write(M('pewter_museum', 'MUSEUM OF SCIENCE', 'interior', legend(INT), g.rows(),
        warps=[{'x': 4, 'y': 8, 'to': 'pewter_city', 'x2': 11, 'y2': 9, 'dir': 'N'}],
        npcs=[{'id': 'scientist', 'sprite': 'oak', 'x': 4, 'y': 2, 'dir': 'S', 'type': 'static',
               'script': [['if_flag', 'got_amber', [['text', 'The OLD AMBER contains ancient DNA!']],
                 [['text', 'SCIENTIST: Take this OLD AMBER! Revive it at the LAB on CINNABAR!'], ['give_item', 'old_amber', 1], ['set_flag', 'got_amber']]]]}],
        events=[]))

    # ---------------- PEWTER GYM 14x10 ----------------
    g = G(14, 10, ',')
    border(g, 'W', 'NESW')
    g.rect(6, 9, 2, 1, 'c')
    g.vline(6, 2, 9, 'c'); g.vline(7, 2, 9, 'c')
    g.hline(2, 11, 2, 'c')
    g.rect(1, 1, 3, 1, 'T'); g.rect(10, 1, 3, 1, 'T')
    g.set(1, 8, 'k')  # TM34 after win
    write(M('pewter_gym', 'PEWTER GYM', 'interior', legend(INT, {'k': 'overworld:pokeball'}), g.rows(),
        warps=[{'x': 6, 'y': 9, 'to': 'pewter_city', 'x2': 11, 'y2': 16, 'dir': 'N'},
               {'x': 7, 'y': 9, 'to': 'pewter_city', 'x2': 12, 'y2': 16, 'dir': 'N'}],
        npcs=[
            {'id': 'jr_a', 'sprite': 'youngster', 'x': 2, 'y': 5, 'dir': 'E', 'type': 'sight', 'sight': 3, 'battle': 'jr_trainer_a', 'flag': 'jr_a_done', 'dialog': 'jr_trainer_a'},
            {'id': 'brock', 'sprite': 'gym_leader_brock', 'x': 6, 'y': 1, 'dir': 'S', 'type': 'static', 'battle': 'brock', 'flag': 'brock_done',
             'script': [['text', '{intro:brock_pre}'], ['battle', 'brock', 'brock_defeated'],
                        ['give_badge', 'boulder'], ['sound', 'badge'], ['give_item', 'tm34', 1],
                        ['set_flag', 'brock_defeated'],
                        ['text', 'BROCK: Take TM34! It\'s BIDE! You earned the BOULDER BADGE!']]},
            {'id': 'guide', 'sprite': 'gym_guide', 'x': 10, 'y': 8, 'dir': 'W', 'type': 'static',
             'script': [['text', 'GYM GUIDE: Rock types are weak to WATER and GRASS!']]} ,
        ],
        items=[{'x': 1, 'y': 8, 'item': 'tm34', 'count': 1, 'flag': 'gym_tm34', 'cond_flag': 'brock_defeated'}],
        events=[]))

    # ---------------- ROUTE 3 30x10 ----------------
    g = G(30, 10)
    border(g, 't')
    g.vline(0, 4, 5, 'p')    # west -> Pewter
    g.vline(29, 4, 5, 'p')   # east -> Mt. Moon (warp)
    g.hline(0, 29, 4, 'p'); g.hline(0, 29, 5, 'p')
    for (x, y) in [(2,1),(5,2),(8,1),(12,2),(16,1),(20,2),(24,1),(27,2),(3,7),(7,8),(11,7),(15,8),(19,7),(23,8),(26,7),(1,8),(28,8)]:
        g.set(x, y, 'G')
    for (x, y) in [(4,1),(14,8),(25,1)]:
        g.set(x, y, 'f')
    g.set(28, 3, 'n')
    write(M('route3', 'ROUTE 3', 'overworld', legend(OW), g.rows(),
        warps=[{'x': 29, 'y': 4, 'to': 'mt_moon', 'x2': 2, 'y2': 11, 'dir': 'E'},
               {'x': 29, 'y': 5, 'to': 'mt_moon', 'x2': 2, 'y2': 12, 'dir': 'E'}],
        encounters={'grass': {'rate': 25, 'slots': [
            {'species': 16, 'level': 6, 'weight': 20}, {'species': 27, 'level': 6, 'weight': 20},
            {'species': 39, 'level': 7, 'weight': 10}, {'species': 21, 'level': 7, 'weight': 10},
            {'species': 16, 'level': 8, 'weight': 10}, {'species': 27, 'level': 8, 'weight': 10},
            {'species': 39, 'level': 8, 'weight': 5}, {'species': 21, 'level': 9, 'weight': 5},
            {'species': 16, 'level': 9, 'weight': 5}, {'species': 27, 'level': 9, 'weight': 5}]}},
        npcs=[
            {'id': 'r3a', 'sprite': 'bug_catcher', 'x': 8, 'y': 6, 'dir': 'N', 'type': 'sight', 'sight': 3, 'battle': 'route3_bugcatcher', 'flag': 'r3a_done', 'dialog': 'route3_bugcatcher'},
            {'id': 'r3b', 'sprite': 'youngster', 'x': 18, 'y': 3, 'dir': 'S', 'type': 'sight', 'sight': 3, 'battle': 'route3_youngster', 'flag': 'r3b_done', 'dialog': 'route3_youngster'},
            {'id': 'r3c', 'sprite': 'lass', 'x': 24, 'y': 6, 'dir': 'N', 'type': 'sight', 'sight': 2, 'battle': 'route3_lass', 'flag': 'r3c_done', 'dialog': 'route3_lass'},
        ],
        events=[{'id': 'sign', 'x': 28, 'y': 3, 'trigger': 'interact', 'script': [['text', 'MT. MOON ahead!']]} ]))

    # ---------------- MT. MOON 24x24 (cave) ----------------
    g = G(24, 24, '.')
    border(g, '#', 'NESW')
    # west entrance (from route 3)
    g.set(0, 11, 'c'); g.set(0, 12, 'c')
    # east exit (to route 4)
    g.set(23, 8, 'c'); g.set(23, 9, 'c')
    # tunnels
    g.hline(1, 22, 11, '.'); g.hline(1, 22, 12, '.')
    g.vline(1, 6, 12, '.'); g.vline(22, 6, 12, '.')
    g.hline(1, 10, 6, '.'); g.vline(10, 2, 6, '.')
    g.hline(13, 22, 6, '.'); g.vline(13, 6, 16, '.')
    g.hline(13, 20, 16, '.'); g.vline(20, 16, 20, '.')
    g.hline(4, 12, 20, '.'); g.vline(4, 16, 20, '.')
    g.hline(2, 6, 16, '.')
    g.vline(18, 8, 12, '.'); g.hline(18, 22, 8, '.')
    g.vline(8, 13, 20, '.')
    for (x, y) in [(3,3),(6,4),(15,3),(19,4),(5,9),(9,14),(16,10),(21,14),(7,18),(12,18),(17,20),(3,14),(20,18),(11,4),(14,20)]:
        g.set(x, y, 'o')
    g.set(2, 21, 'k'); g.set(21, 3, 'k'); g.set(11, 2, 'k'); g.set(19, 19, 'k')  # item balls: potion, TM12, TM01, moon stone
    g.set(20, 3, 'b')   # boulder guarding the TM12 ball at (21,3) - HM04 Strength
    g.set(11, 15, 'n'); g.set(12, 15, 'n')  # fossil guy area sign? use events
    write(M('mt_moon', 'MT. MOON', 'cave', legend(CAVE, {'k': 'overworld:pokeball', 'n': 'overworld:sign', 'c': 'overworld:cave_hole', 'b': 'overworld:boulder'}), g.rows(),
        # edge warps sit one tile in from the 'c' mouth visuals: cave_hole is
        # solid, so a warp ON it could never be stepped onto (latent bug)
        warps=[{'x': 1, 'y': 11, 'to': 'route3', 'x2': 28, 'y2': 4, 'dir': 'W'},
               {'x': 1, 'y': 12, 'to': 'route3', 'x2': 28, 'y2': 5, 'dir': 'W'},
               {'x': 22, 'y': 8, 'to': 'route4', 'x2': 5, 'y2': 1, 'dir': 'S'},
               {'x': 22, 'y': 9, 'to': 'route4', 'x2': 6, 'y2': 1, 'dir': 'S'}],
        encounters={'cave': {'rate': 30, 'slots': [
            {'species': 41, 'level': 8, 'weight': 20}, {'species': 74, 'level': 8, 'weight': 20},
            {'species': 46, 'level': 9, 'weight': 10}, {'species': 35, 'level': 9, 'weight': 10},
            {'species': 41, 'level': 10, 'weight': 10}, {'species': 74, 'level': 10, 'weight': 10},
            {'species': 35, 'level': 10, 'weight': 5}, {'species': 46, 'level': 11, 'weight': 5},
            {'species': 41, 'level': 11, 'weight': 5}, {'species': 66, 'level': 10, 'weight': 5}]}},
        items=[{'x': 2, 'y': 21, 'item': 'potion', 'count': 1, 'flag': 'mm_potion'},
               {'x': 21, 'y': 3, 'item': 'tm12', 'count': 1, 'flag': 'mm_tm12'},
               {'x': 11, 'y': 2, 'item': 'tm01', 'count': 1, 'flag': 'mm_tm01'},
               {'x': 19, 'y': 19, 'item': 'moon_stone', 'count': 1, 'flag': 'mm_moonstone'}],
        npcs=[
            {'id': 'rocket_j', 'sprite': 'rocker', 'x': 10, 'y': 9, 'dir': 'S', 'type': 'sight', 'sight': 3, 'battle': 'rocket_j', 'flag': 'rocket_j_done', 'dialog': 'rocket_j'},
            {'id': 'rocket_k', 'sprite': 'rocker', 'x': 16, 'y': 12, 'dir': 'W', 'type': 'sight', 'sight': 3, 'battle': 'rocket_k', 'flag': 'rocket_k_done', 'dialog': 'rocket_k'},
            {'id': 'nerd', 'sprite': 'psychic', 'x': 12, 'y': 15, 'dir': 'S', 'type': 'static',
             'script': NERD_SCRIPT},
        ],
        events=[
            {'id': 'fossil_dome', 'x': 11, 'y': 15, 'trigger': 'interact', 'flag': 'chose_fossil',
             'script': [['text', 'NERD: You took the DOME FOSSIL!'], ['give_item', 'dome_fossil', 1], ['set_flag', 'chose_fossil'], ['set_flag', 'fossil_dome']]},
            {'id': 'fossil_helix', 'x': 12, 'y': 15, 'trigger': 'interact', 'flag': 'chose_fossil',
             'script': [['text', 'NERD: You took the HELIX FOSSIL!'], ['give_item', 'helix_fossil', 1], ['set_flag', 'chose_fossil'], ['set_flag', 'fossil_helix']]},
        ]))

    # ---------------- ROUTE 4 12x18 ----------------
    g = G(12, 18)
    border(g, 't')
    g.hline(5, 6, 0, 'p')     # north -> Mt. Moon (warp)
    g.vline(11, 8, 9, 'p')    # east -> Cerulean
    g.vline(5, 0, 17, 'p'); g.vline(6, 0, 17, 'p')
    g.hline(0, 11, 8, 'p'); g.hline(0, 11, 9, 'p')
    for (x, y) in [(1,3),(2,4),(8,3),(9,5),(1,7),(3,10),(8,11),(9,13),(2,14),(7,16),(1,16),(10,15)]:
        g.set(x, y, 'G')
    for (x, y) in [(4,2),(7,7),(3,13)]:
        g.set(x, y, 'f')
    g.set(2, 12, 'k')  # great ball
    write(M('route4', 'ROUTE 4', 'overworld', legend(OW), g.rows(),
        warps=[{'x': 5, 'y': 0, 'to': 'mt_moon', 'x2': 21, 'y2': 8, 'dir': 'E'},
               {'x': 6, 'y': 0, 'to': 'mt_moon', 'x2': 21, 'y2': 9, 'dir': 'E'}],
        encounters={'grass': {'rate': 25, 'slots': [
            {'species': 23, 'level': 8, 'weight': 20}, {'species': 27, 'level': 8, 'weight': 20},
            {'species': 16, 'level': 10, 'weight': 10}, {'species': 21, 'level': 10, 'weight': 10},
            {'species': 23, 'level': 10, 'weight': 10}, {'species': 27, 'level': 11, 'weight': 10},
            {'species': 19, 'level': 10, 'weight': 5}, {'species': 16, 'level': 11, 'weight': 5},
            {'species': 23, 'level': 11, 'weight': 5}, {'species': 21, 'level': 11, 'weight': 5}]}},
        items=[{'x': 2, 'y': 12, 'item': 'great_ball', 'count': 1, 'flag': 'route4_greatball'}],
        npcs=[{'id': 'r4a', 'sprite': 'lass', 'x': 8, 'y': 6, 'dir': 'W', 'type': 'sight', 'sight': 3, 'battle': 'route4_lass', 'flag': 'r4a_done', 'dialog': 'route4_lass'}]))

    # ---------------- CERULEAN CITY 24x20 ----------------
    g = G(24, 20)
    border(g, 't')
    g.vline(0, 9, 10, 'p')    # west -> Route 4
    g.vline(23, 9, 10, 'p')   # east -> Route 9
    g.hline(11, 12, 0, 'p')   # north -> Route 24
    g.hline(11, 12, 19, 'p')  # south -> Route 5
    g.vline(11, 0, 19, 'p'); g.vline(12, 0, 19, 'p')
    g.hline(3, 20, 8, 'p'); g.hline(3, 20, 16, 'p')
    # pond
    g.rect(14, 11, 5, 4, 'w')
    for (x, y) in [(1,2),(5,2),(18,2),(22,3),(2,12),(6,13),(2,18),(8,18),(22,18),(20,18)]:
        g.set(x, y, 'f')
    house(g, 3, 4); g.set(5, 4, 'C')
    house(g, 16, 4); g.set(18, 4, 'M')
    g.rect(9, 3, 6, 1, 'D'); g.rect(9, 4, 6, 2, 'R'); g.rect(9, 6, 6, 1, 'H')
    g.set(10, 6, 'O'); g.set(13, 6, 'O'); g.rect(9, 7, 6, 1, 'H'); g.set(11, 7, 'd'); g.set(12, 7, 'd')
    g.set(9, 2, 'Y')
    house(g, 3, 12); house(g, 16, 12)
    g.set(10, 10, 'n'); g.set(13, 17, 'n'); g.set(22, 12, 'n'); g.set(22, 9, 'n')
    write(M('cerulean_city', 'CERULEAN CITY', 'overworld', legend(OW, TOWN),
        g.rows(),
        warps=[
            {'x': 5, 'y': 8, 'to': 'cerulean_center', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 18, 'y': 8, 'to': 'cerulean_mart', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 11, 'y': 7, 'to': 'cerulean_gym', 'x2': 6, 'y2': 8, 'dir': 'S'},
            {'x': 12, 'y': 7, 'to': 'cerulean_gym', 'x2': 7, 'y2': 8, 'dir': 'S'},
            {'x': 5, 'y': 16, 'to': 'cerulean_house', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 18, 'y': 16, 'to': 'cerulean_house2', 'x2': 4, 'y2': 7, 'dir': 'S'},
        ],
        npcs=[
            {'id': 'rival_wait', 'sprite': 'rival', 'x': 11, 'y': 2, 'dir': 'S', 'type': 'static', 'cond_flag': 'rival3_gone',
             'script': [['text', 'RIVAL: Not so fast, {player}!']]} ,
            {'id': 'officer', 'sprite': 'officer', 'x': 14, 'y': 13, 'dir': 'W', 'type': 'look',
             'script': [['text', 'The POWER PLANT is east, past ROUTE 9 and ROCK TUNNEL!']]} ,
            {'id': 'lass', 'sprite': 'lass', 'x': 7, 'y': 12, 'dir': 'E', 'type': 'wander'},
        ],
        encounters={'grass': {'rate': 0, 'slots': []}},
        items=[],
        hidden=[{'x': 22, 'y': 18, 'item': 'tm28', 'count': 1, 'flag': 'cerulean_h_tm28'},
                {'x': 1, 'y': 9, 'item': 'rare_candy', 'count': 1, 'flag': 'cerulean_h_candy'}],
        events=[
            {'id': 'sign_city', 'x': 10, 'y': 10, 'trigger': 'interact', 'script': [['text', 'CERULEAN CITY - A Mysterious, Floral Aqua Charm!']]} ,
            {'id': 'sign_north', 'x': 13, 'y': 17, 'trigger': 'interact', 'script': [['text', 'ROUTE 24 - CERULEAN CAPE beyond (north)']]} ,
            {'id': 'sign_pond', 'x': 22, 'y': 12, 'trigger': 'interact', 'script': [['text', 'CERULEAN POND - A quiet place. You need SURF to cross!']]} ,
            {'id': 'sign_south', 'x': 13, 'y': 18, 'trigger': 'interact', 'script': [['text', 'ROUTE 5 south - via the UNDERGROUND PATH to VERMILION CITY!']]} ,
            {'id': 'sign_east', 'x': 22, 'y': 9, 'trigger': 'interact', 'script': [['text', 'ROUTE 9 east - through ROCK TUNNEL to ROUTE 10 and LAVENDER TOWN!']]} ,
        ]))

    simple_interior('cerulean_center', 'FAKEMON CENTER', 'cerulean_city', 5, 9, [
        {'id': 'nurse', 'sprite': 'nurse', 'x': 4, 'y': 1, 'dir': 'S', 'type': 'static',
         'script': [['text', '{center:greeting}'], ['heal'], ['sound', 'heal'], ['text', '{center:healed}']]} ,
        {'id': 'pc_user', 'sprite': 'gentleman', 'x': 1, 'y': 2, 'dir': 'E', 'type': 'static',
         'script': [['text', 'It\'s the FAKEMON STORAGE SYSTEM!'], ['pc']]}], floor=',')
    simple_interior('cerulean_mart', 'FAKEMON MART', 'cerulean_city', 18, 9, [
        {'id': 'clerk', 'sprite': 'mart_clerk', 'x': 4, 'y': 1, 'dir': 'S', 'type': 'static',
         'script': [['text', '{mart:greeting}'], ['mart', ['potion', 'super_potion', 'poke_ball', 'great_ball', 'antidote', 'parlyz_heal', 'burn_heal', 'ice_heal', 'awakening', 'repel', 'escape_rope']]]}],
        extra=lambda g: (g.set(1, 1, 'S'), g.set(8, 1, 'S'), g.set(1, 4, 'S'), g.set(8, 4, 'S')))
    simple_interior('cerulean_house', 'CERULEAN HOUSE', 'cerulean_city', 5, 17, [
        {'id': 'man', 'sprite': 'fisher', 'x': 6, 'y': 3, 'dir': 'W', 'type': 'static',
         'script': [['text', 'I traded my MACHOP... it evolved! ...in my dreams.']]},
        {'id': 'trader', 'sprite': 'gentleman', 'x': 2, 'y': 3, 'dir': 'E', 'type': 'static',
         'script': [['text', 'TRADER: I always wanted an ABRA! Trade you my ABRA for your MACHOP!'],
                    ['trade', 'trade_machop_abra'],
                    ['text', 'TRADER: Come back anytime!']]}],
        extra=lambda g: (g.rect(1, 1, 3, 2, 'E'), g.set(7, 1, 'V'), g.rect(2, 4, 6, 2, 'T')))
    simple_interior('cerulean_house2', 'CERULEAN HOUSE', 'cerulean_city', 18, 17, [
        {'id': 'rocket_guy', 'sprite': 'rocker', 'x': 6, 'y': 3, 'dir': 'W', 'type': 'static',
         'script': [['text', 'Psst! I\'m not supposed to be here! Take this TM28 - DIG!']]} ,
        {'id': 'lass2', 'sprite': 'lass', 'x': 2, 'y': 5, 'dir': 'E', 'type': 'static',
         'script': [['text', 'My boyfriend gave me a BICYCLE... he says CERULEAN has a bike shop!']]}],
        extra=lambda g: (g.rect(1, 1, 3, 2, 'E'), g.set(7, 1, 'V'), g.rect(2, 4, 6, 2, 'T')))

    # ---------------- CERULEAN GYM 14x10 ----------------
    g = G(14, 10, ',')
    border(g, 'W', 'NESW')
    g.rect(6, 9, 2, 1, 'c')
    g.vline(6, 2, 9, 'c'); g.vline(7, 2, 9, 'c')
    g.rect(2, 2, 3, 1, '~'); g.rect(9, 2, 3, 1, '~')   # water decor (interior uses cave water? use 'w' via overworld)
    g.set(1, 8, 'k')
    write(M('cerulean_gym', 'CERULEAN GYM', 'interior', legend(INT, {'~': 'overworld:water1', 'k': 'overworld:pokeball'}), g.rows(),
        warps=[{'x': 6, 'y': 9, 'to': 'cerulean_city', 'x2': 11, 'y2': 8, 'dir': 'N'},
               {'x': 7, 'y': 9, 'to': 'cerulean_city', 'x2': 12, 'y2': 8, 'dir': 'N'}],
        npcs=[
            {'id': 'misty', 'sprite': 'gym_leader_misty', 'x': 6, 'y': 1, 'dir': 'S', 'type': 'static', 'battle': 'misty', 'flag': 'misty_done',
             'script': [['battle', 'misty', 'misty_defeated'],
                        ['give_badge', 'cascade'], ['sound', 'badge'], ['give_item', 'tm11', 1],
                        ['set_flag', 'misty_defeated'],
                        ['text', 'MISTY: You earned the CASCADE BADGE! Take TM11 - BUBBLEBEAM!']]},
            {'id': 'guide', 'sprite': 'gym_guide', 'x': 11, 'y': 8, 'dir': 'W', 'type': 'static',
             'script': [['text', 'GYM GUIDE: WATER beats FIRE and ROCK! Watch out for my friend\'s STARMIE!']]} ,
        ],
        items=[{'x': 1, 'y': 8, 'item': 'tm11', 'count': 1, 'flag': 'gym_tm11', 'cond_flag': 'misty_defeated'}],
        events=[]))

    # ---------------- ROUTE 24 12x8 ----------------
    g = G(12, 8)
    border(g, 't')
    g.hline(5, 6, 7, 'p')     # south -> Cerulean
    g.vline(5, 0, 7, 'p'); g.vline(6, 0, 7, 'p')
    g.hline(0, 11, 0, 'w')    # north: sea
    for (x, y) in [(1,2),(3,3),(8,2),(10,4),(2,5),(9,6),(1,6),(10,2)]:
        g.set(x, y, 'G')
    g.set(10, 1, 'k')         # nugget
    g.set(1, 1, 'n')
    write(M('route24', 'ROUTE 24', 'overworld', legend(OW), g.rows(),
        encounters={'grass': {'rate': 20, 'slots': [
            {'species': 16, 'level': 8, 'weight': 20}, {'species': 43, 'level': 8, 'weight': 20},
            {'species': 19, 'level': 9, 'weight': 10}, {'species': 21, 'level': 9, 'weight': 10},
            {'species': 16, 'level': 10, 'weight': 10}, {'species': 43, 'level': 10, 'weight': 10},
            {'species': 63, 'level': 8, 'weight': 5}, {'species': 19, 'level': 10, 'weight': 5},
            {'species': 21, 'level': 10, 'weight': 5}, {'species': 43, 'level': 11, 'weight': 5}]}},
        items=[{'x': 10, 'y': 1, 'item': 'nugget', 'count': 1, 'flag': 'r24_nugget'}],
        npcs=[{'id': 'rival3', 'sprite': 'rival', 'x': 6, 'y': 2, 'dir': 'S', 'type': 'sight', 'sight': 4, 'battle': 'rival3', 'flag': 'rival3_done', 'dialog': 'rival3'}],
        events=[{'id': 'sign', 'x': 1, 'y': 1, 'trigger': 'interact', 'script': [['text', 'ROUTE 24 - CERULEAN CAPE north, over the sea!']]} ]))

    # ---------------- connections ----------------
    write_connections([
        {'a': 'route1', 'edge_a': 'S', 'b': 'pallet_town', 'edge_b': 'N', 'offset': 5},
        {'a': 'route1', 'edge_a': 'N', 'b': 'viridian_city', 'edge_b': 'S', 'offset': 7},
        {'a': 'route2', 'edge_a': 'S', 'b': 'viridian_city', 'edge_b': 'N', 'offset': 6},
        {'a': 'route2', 'edge_a': 'N', 'b': 'pewter_city', 'edge_b': 'S', 'offset': 6},
        {'a': 'route3', 'edge_a': 'W', 'b': 'pewter_city', 'edge_b': 'E', 'offset': 5},
        {'a': 'route4', 'edge_a': 'E', 'b': 'cerulean_city', 'edge_b': 'W', 'offset': 1},
        {'a': 'route24', 'edge_a': 'S', 'b': 'cerulean_city', 'edge_b': 'N', 'offset': 6},
        {'a': 'route5', 'edge_a': 'N', 'b': 'cerulean_city', 'edge_b': 'S', 'offset': 6},
        {'a': 'route6', 'edge_a': 'S', 'b': 'vermilion_city', 'edge_b': 'N', 'offset': 6},
        {'a': 'vermilion_city', 'edge_a': 'E', 'b': 'route11', 'edge_b': 'W', 'offset': 0},
        {'a': 'route11', 'edge_a': 'E', 'b': 'route12', 'edge_b': 'W', 'offset': 0},
        {'a': 'route12', 'edge_a': 'S', 'b': 'lavender_town', 'edge_b': 'N', 'offset': 6},
        {'a': 'route10', 'edge_a': 'N', 'b': 'lavender_town', 'edge_b': 'S', 'offset': 6},
        {'a': 'route9', 'edge_a': 'W', 'b': 'cerulean_city', 'edge_b': 'E', 'offset': 5},
        {'a': 'route8', 'edge_a': 'W', 'b': 'lavender_town', 'edge_b': 'E', 'offset': 0},
        {'a': 'route8', 'edge_a': 'E', 'b': 'celadon_city', 'edge_b': 'W', 'offset': 0},
        {'a': 'route7', 'edge_a': 'W', 'b': 'celadon_city', 'edge_b': 'E', 'offset': 0},
        {'a': 'route7', 'edge_a': 'E', 'b': 'saffron_city', 'edge_b': 'W', 'offset': 0},
        {'a': 'route16', 'edge_a': 'N', 'b': 'celadon_city', 'edge_b': 'S', 'offset': 6},
        {'a': 'route16', 'edge_a': 'S', 'b': 'route17', 'edge_b': 'N', 'offset': 0},
        {'a': 'route17', 'edge_a': 'S', 'b': 'fuchsia_city', 'edge_b': 'N', 'offset': 6},
        {'a': 'route18', 'edge_a': 'W', 'b': 'fuchsia_city', 'edge_b': 'E', 'offset': 0},
        {'a': 'route18', 'edge_a': 'E', 'b': 'cinnabar_island', 'edge_b': 'W', 'offset': 0},
        {'a': 'route22', 'edge_a': 'W', 'b': 'viridian_city', 'edge_b': 'E', 'offset': 0},
        {'a': 'route22', 'edge_a': 'E', 'b': 'indigo_plateau', 'edge_b': 'W', 'offset': 0},
    ])

if __name__ == '__main__':
    build()
    print('maps B written')
