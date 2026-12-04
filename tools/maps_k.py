"""Maps part K: the endgame leg of the walkthrough (GameFAQs 64175 order:
Viridian -> Route 22 (gate needs the Earth Badge) -> Indigo Plateau ->
Elite Four hall (Lorelei, Bruno, Agatha, Lance) -> Champion battle).

Connections for this leg are owned by maps_b.py (it writes
data/map_connections.json): route22.W<->viridian_city.E (offset 0),
route22.E<->indigo_plateau.W (offset 0).
Run order: maps_a.py ... maps_j.py, maps_k.py.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maps_common import M, write, legend, OW, TOWN, INT
from maps_a import G, border, house
from maps_b import simple_interior

def build():
    # ---------------- ROUTE 22 12x12 (west: Viridian City, east: Indigo Plateau) ----------------
    # 1-wide corridor at the gate: guard NPC at (2,9) blocks it until earth_badge
    g = G(12, 12)
    border(g, 't')
    g.vline(0, 9, 10, 'p')     # west -> Viridian City
    g.vline(11, 9, 10, 'p')    # east -> Indigo Plateau
    g.hline(0, 11, 9, 'p')     # corridor (row 10 stays rough except the east edge)
    for (x, y) in [(1,2),(3,3),(8,2),(10,4),(2,5),(9,6),(1,7),(10,7),(5,1),(6,3),(4,7),(7,8),(2,11),(9,11)]:
        g.set(x, y, 'G')
    for (x, y) in [(5,5),(8,4)]:
        g.set(x, y, 'f')
    g.set(2, 8, 'n'); g.set(9, 8, 'n')
    write(M('route22', 'ROUTE 22', 'overworld', legend(OW), g.rows(),
        warps=[],
        npcs=[
            {'id': 'r22a', 'sprite': 'youngster', 'x': 8, 'y': 5, 'dir': 'N', 'type': 'sight', 'sight': 2, 'battle': 'route22_youngster', 'flag': 'r22a_done', 'dialog': 'route22_youngster'},
            {'id': 'gate_guard', 'sprite': 'guard', 'x': 2, 'y': 9, 'dir': 'W', 'type': 'static',
             'script': [['if_flag', 'earth_badge',
                         [['text', 'GUARD: The EARTH BADGE! You may pass to INDIGO PLATEAU!'], ['set_flag', 'r22_gate_open'], ['move_npc', 'gate_guard', 2, 7, 'N']],
                         [['text', 'GUARD: Halt! Only trainers with the EARTH BADGE may pass to INDIGO PLATEAU!']]]]} ,
        ],
        encounters={'grass': {'rate': 25, 'slots': [
            {'species': 16, 'level': 30, 'weight': 20}, {'species': 19, 'level': 30, 'weight': 20},
            {'species': 20, 'level': 31, 'weight': 10}, {'species': 56, 'level': 31, 'weight': 10},
            {'species': 21, 'level': 31, 'weight': 10}, {'species': 16, 'level': 32, 'weight': 10},
            {'species': 19, 'level': 32, 'weight': 5}, {'species': 20, 'level': 32, 'weight': 5},
            {'species': 56, 'level': 33, 'weight': 5}, {'species': 21, 'level': 33, 'weight': 5}]}},
        items=[],
        hidden=[{'x': 10, 'y': 1, 'item': 'full_restore', 'count': 1, 'flag': 'r22_h_fullrestore'}],
        events=[
            {'id': 'sign_west', 'x': 2, 'y': 8, 'trigger': 'interact', 'script': [['text', 'ROUTE 22 - VIRIDIAN CITY west']]} ,
            {'id': 'sign_east', 'x': 9, 'y': 8, 'trigger': 'interact', 'script': [['text', 'ROUTE 22 - INDIGO PLATEAU east! (EAST BADGE gate ahead)']]} ,
        ]))

    # ---------------- INDIGO PLATEAU 24x20 (west: Route 22) ----------------
    g = G(24, 20)
    border(g, 't')
    g.vline(0, 9, 10, 'p')     # west -> Route 22
    g.vline(11, 0, 19, 'p'); g.vline(12, 0, 19, 'p')
    g.hline(3, 20, 8, 'p'); g.hline(3, 20, 16, 'p')
    for (x, y) in [(1,2),(5,2),(18,2),(22,3),(2,12),(6,13),(17,12),(21,13),(2,18),(8,18),(15,18),(22,18)]:
        g.set(x, y, 'f')
    house(g, 3, 4); g.set(5, 4, 'C')     # center
    house(g, 16, 4)                      # house
    # ELITE FOUR building x9-14 y3-7, doors (11,7),(12,7)
    g.rect(9, 3, 6, 1, 'D'); g.rect(9, 4, 6, 2, 'R'); g.rect(9, 6, 6, 1, 'H')
    g.set(10, 6, 'O'); g.set(13, 6, 'O'); g.rect(9, 7, 6, 1, 'H'); g.set(11, 7, 'd'); g.set(12, 7, 'd')
    g.set(9, 2, 'n')                     # plateau sign by the building
    g.set(10, 10, 'n'); g.set(13, 17, 'n'); g.set(14, 10, 'n')
    write(M('indigo_plateau', 'INDIGO PLATEAU', 'overworld', legend(OW, TOWN), g.rows(),
        warps=[
            {'x': 5, 'y': 8, 'to': 'indigo_center', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 18, 'y': 8, 'to': 'indigo_house', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 11, 'y': 7, 'to': 'elite_four_hall', 'x2': 6, 'y2': 12, 'dir': 'S'},
            {'x': 12, 'y': 7, 'to': 'elite_four_hall', 'x2': 7, 'y2': 12, 'dir': 'S'},
        ],
        npcs=[
            {'id': 'lass', 'sprite': 'lass', 'x': 7, 'y': 12, 'dir': 'E', 'type': 'wander'},
            {'id': 'youngster', 'sprite': 'youngster', 'x': 20, 'y': 18, 'dir': 'W', 'type': 'look',
             'script': [["text", "Only the Elite Four and the CHAMPION stand between you and glory!"]]} ,
        ],
        encounters={'grass': {'rate': 0, 'slots': []}},
        items=[],
        events=[
            {'id': 'sign_plateau', 'x': 9, 'y': 2, 'trigger': 'interact', 'script': [['text', 'INDIGO PLATEAU - The ultimate destination of FAKEMON trainers!']]} ,
            {'id': 'sign_hall', 'x': 14, 'y': 10, 'trigger': 'interact', 'script': [['text', 'ELITE FOUR (north building) - LORELEI, BRUNO, AGATHA, LANCE, and the CHAMPION!']]} ,
            {'id': 'sign_west', 'x': 13, 'y': 17, 'trigger': 'interact', 'script': [['text', 'ROUTE 22 west - VIRIDIAN CITY!']]} ,
            {'id': 'sign_city', 'x': 10, 'y': 10, 'trigger': 'interact', 'script': [['text', 'INDIGO PLATEAU - The highest plateau in KANTO!']]} ,
        ]))

    simple_interior('indigo_center', 'FAKEMON CENTER', 'indigo_plateau', 5, 9, [
        {'id': 'nurse', 'sprite': 'nurse', 'x': 4, 'y': 1, 'dir': 'S', 'type': 'static',
         'script': [['text', '{center:greeting}'], ['heal'], ['sound', 'heal'], ['text', '{center:healed}']]} ,
        {'id': 'pc_user', 'sprite': 'gentleman', 'x': 1, 'y': 2, 'dir': 'E', 'type': 'static',
         'script': [["text", "It's the FAKEMON STORAGE SYSTEM!"], ['pc']]}], floor=',')
    simple_interior('indigo_house', 'INDIGO HOUSE', 'indigo_plateau', 18, 9, [
        {'id': 'woman', 'sprite': 'lass', 'x': 6, 'y': 3, 'dir': 'W', 'type': 'static',
         'script': [["text", "WOMAN: My son is in the ELITE FOUR! He trains dragons!"]]}],
        extra=lambda g: (g.rect(1, 1, 3, 2, 'E'), g.set(7, 1, 'V'), g.rect(2, 4, 6, 2, 'T')))

    # ---------------- ELITE FOUR HALL 14x14 (entered from Indigo Plateau) ----------------
    g = G(14, 14, ',')
    border(g, 'W', 'NESW')
    g.rect(6, 13, 2, 1, 'm')            # exit mat
    g.vline(6, 2, 13, 'c'); g.vline(7, 2, 13, 'c')   # red carpet
    g.rect(1, 1, 3, 1, 'B'); g.rect(10, 1, 3, 1, 'B')
    write(M('elite_four_hall', 'ELITE FOUR HALL', 'interior', legend(INT), g.rows(),
        warps=[{'x': 6, 'y': 13, 'to': 'indigo_plateau', 'x2': 11, 'y2': 8, 'dir': 'N'},
               {'x': 7, 'y': 13, 'to': 'indigo_plateau', 'x2': 12, 'y2': 8, 'dir': 'N'}],
        npcs=[
            {'id': 'lorelei', 'sprite': 'elite_lorelei', 'x': 6, 'y': 11, 'dir': 'S', 'type': 'static', 'battle': 'lorelei', 'flag': 'lorelei_done',
             'script': [['text', 'LORELEI: Welcome to the INDIGO PLATEAU! Ice types freeze all!'],
                        ['battle', 'lorelei', 'lorelei_defeated'], ['set_flag', 'lorelei_defeated'],
                        ['move_npc', 'lorelei', 3, 11, 'W'],
                        ['text', 'LORELEI: You may pass...']]} ,
            {'id': 'bruno', 'sprite': 'elite_bruno', 'x': 6, 'y': 9, 'dir': 'S', 'type': 'static', 'battle': 'bruno', 'flag': 'bruno_done',
             'script': [['text', 'BRUNO: My fighting FAKEMON will crush you!'],
                        ['battle', 'bruno', 'bruno_defeated'], ['set_flag', 'bruno_defeated'],
                        ['move_npc', 'bruno', 9, 9, 'E'],
                        ['text', 'BRUNO: Go on!']]} ,
            {'id': 'agatha', 'sprite': 'elite_agatha', 'x': 6, 'y': 6, 'dir': 'S', 'type': 'static', 'battle': 'agatha', 'flag': 'agatha_done',
             'script': [['text', 'AGATHA: Ghosts and poison... you cannot escape!'],
                        ['battle', 'agatha', 'agatha_defeated'], ['set_flag', 'agatha_defeated'],
                        ['move_npc', 'agatha', 3, 6, 'W'],
                        ['text', 'AGATHA: Onward!']]} ,
            {'id': 'lance', 'sprite': 'elite_lance', 'x': 6, 'y': 3, 'dir': 'S', 'type': 'static', 'battle': 'lance', 'flag': 'lance_done',
             'script': [['text', 'LANCE: Dragons are the strongest! No one can defeat me!'],
                        ['battle', 'lance', 'lance_defeated'], ['set_flag', 'lance_defeated'],
                        ['move_npc', 'lance', 9, 3, 'E'],
                        ['text', 'LANCE: The CHAMPION awaits!']]} ,
            {'id': 'champion', 'sprite': 'rival', 'x': 6, 'y': 1, 'dir': 'S', 'type': 'static', 'battle': 'champion', 'flag': 'champion_done',
             'script': [['text', 'RIVAL: {player}! I became CHAMPION before you! Now... the final battle!'],
                        ['battle', 'champion', 'champion_defeated'], ['set_flag', 'champion_defeated'],
                        ['text', 'RIVAL: ...Not bad. Not bad at all! You are the new CHAMPION!'],
                        ['sound', 'badge'], ['end']]} ,
        ],
        events=[]))

if __name__ == '__main__':
    build()
    print('maps K written')
