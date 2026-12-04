"""Maps part J: the Viridian Gym leg of the walkthrough (GameFAQs 64175 order:
Cinnabar -> ... -> Viridian Gym, Earth Badge). The lobby (viridian_gym_lobby,
maps_a.py) already exists; its city door gate now opens with the 7th badge
(volcano/blaine_defeated) and its north door leads here.

No new connections (Viridian City is already in the graph).
Run order: maps_a.py ... maps_i.py, maps_j.py.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maps_common import M, write, legend, INT
from maps_a import G, border

def build():
    # ---------------- VIRIDIAN GYM 14x10 (entered from the lobby north door) ----------------
    g = G(14, 10, ',')
    border(g, 'W', 'NESW')
    g.rect(6, 9, 2, 1, 'c')
    g.vline(6, 2, 9, 'c'); g.vline(7, 2, 9, 'c')
    g.hline(2, 11, 2, 'c')
    g.rect(1, 1, 3, 1, 'B'); g.rect(10, 1, 3, 1, 'B')   # bookshelves
    g.set(1, 8, 'k')                                     # TM26 after win
    write(M('viridian_gym', 'VIRIDIAN GYM', 'interior', legend(INT, {'k': 'overworld:pokeball'}), g.rows(),
        warps=[{'x': 6, 'y': 9, 'to': 'viridian_gym_lobby', 'x2': 5, 'y2': 7, 'dir': 'N'},
               {'x': 7, 'y': 9, 'to': 'viridian_gym_lobby', 'x2': 6, 'y2': 7, 'dir': 'N'}],
        npcs=[
            {'id': 'vgym_a', 'sprite': 'gentleman', 'x': 2, 'y': 5, 'dir': 'E', 'type': 'sight', 'sight': 3, 'battle': 'viridian_gym_trainer_a', 'flag': 'vgym_a_done', 'dialog': 'viridian_gym_trainer_a'},
            {'id': 'vgym_b', 'sprite': 'gentleman', 'x': 11, 'y': 5, 'dir': 'W', 'type': 'sight', 'sight': 3, 'battle': 'viridian_gym_trainer_b', 'flag': 'vgym_b_done', 'dialog': 'viridian_gym_trainer_b'},
            {'id': 'giovanni', 'sprite': 'gym_leader_giovanni', 'x': 6, 'y': 1, 'dir': 'S', 'type': 'static', 'battle': 'giovanni', 'flag': 'giovanni_done',
             'script': [['text', 'GIOVANNI: Hah! You are 7 badges strong... but GROUND types will end you!'],
                        ['battle', 'giovanni', 'giovanni_defeated'],
                        ['give_badge', 'earth'], ['sound', 'badge'], ['give_item', 'tm26', 1],
                        ['set_flag', 'giovanni_defeated'], ['set_flag', 'earth_badge'],
                        ['text', 'GIOVANNI: Take TM26! You earned the EARTH BADGE!']]} ,
            {'id': 'guide', 'sprite': 'gym_guide', 'x': 10, 'y': 8, 'dir': 'W', 'type': 'static',
             'script': [["text", "GYM GUIDE: Ground is weak to WATER, GRASS, and ICE!"]]} ,
        ],
        items=[{'x': 1, 'y': 8, 'item': 'tm26', 'count': 1, 'flag': 'gym_tm26', 'cond_flag': 'giovanni_defeated'}],
        events=[]))

if __name__ == '__main__':
    build()
    print('maps J written')
