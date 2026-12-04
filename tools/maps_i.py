"""Maps part I: the Cinnabar Island leg of the walkthrough (GameFAQs 64175 order:
Fuchsia -> Route 18 (sea route) -> Cinnabar Island -> Cinnabar Gym, Volcano Badge;
the POKEMON MANSION ruin (1F/2F/top) is explored here too, with wild encounters and
a MEWTWO slot on the top floor.
Also flips data/walkthrough.json saffron_gym to implemented (already built and
exercised by the playthrough in the Saffron leg) so that cinnabar/volcano (7th)
keeps the badges_order prefix invariant.

Connections for this leg are owned by maps_b.py (it writes
data/map_connections.json): route18.W<->fuchsia_city.E (offset 0),
route18.E<->cinnabar_island.W (offset 0).
Run order: maps_a.py ... maps_h.py, maps_i.py.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maps_common import M, write, legend, OW, TOWN, INT
from maps_a import G, border, house
from maps_b import simple_interior

def build():
    # ---------------- ROUTE 18 12x12 (west: Fuchsia City, east: Cinnabar Island) ----------------
    g = G(12, 12)
    border(g, 't')
    g.vline(0, 9, 10, 'p')     # west -> Fuchsia City
    g.vline(11, 9, 10, 'p')    # east -> Cinnabar Island
    g.hline(0, 11, 9, 'p'); g.hline(0, 11, 10, 'p')
    for (x, y) in [(1,2),(3,3),(8,2),(10,4),(2,5),(9,6),(1,7),(10,7),(5,1),(6,3),(4,7),(7,8)]:
        g.set(x, y, 'G')
    for (x, y) in [(5,5),(8,4)]:
        g.set(x, y, 'f')
    g.set(2, 8, 'n'); g.set(9, 8, 'n')
    write(M('route18', 'ROUTE 18', 'overworld', legend(OW), g.rows(),
        warps=[],
        npcs=[
            {'id': 'r18a', 'sprite': 'fisher', 'x': 3, 'y': 4, 'dir': 'S', 'type': 'sight', 'sight': 2, 'battle': 'route18_swimmer_a', 'flag': 'r18a_done', 'dialog': 'route18_swimmer_a'},
            {'id': 'r18b', 'sprite': 'fisher', 'x': 8, 'y': 5, 'dir': 'N', 'type': 'sight', 'sight': 2, 'battle': 'route18_swimmer_b', 'flag': 'r18b_done', 'dialog': 'route18_swimmer_b'},
        ],
        encounters={'grass': {'rate': 20, 'slots': [
            {'species': 72, 'level': 30, 'weight': 20}, {'species': 98, 'level': 30, 'weight': 20},
            {'species': 16, 'level': 30, 'weight': 10}, {'species': 21, 'level': 30, 'weight': 10},
            {'species': 72, 'level': 31, 'weight': 10}, {'species': 98, 'level': 31, 'weight': 10},
            {'species': 16, 'level': 31, 'weight': 5}, {'species': 21, 'level': 31, 'weight': 5},
            {'species': 73, 'level': 32, 'weight': 5}, {'species': 90, 'level': 32, 'weight': 5}]}},
        items=[],
        hidden=[{'x': 10, 'y': 1, 'item': 'max_potion', 'count': 1, 'flag': 'r18_h_maxpotion'}],
        events=[
            {'id': 'sign_west', 'x': 2, 'y': 8, 'trigger': 'interact', 'script': [['text', 'ROUTE 18 - FUCHSIA CITY west']]} ,
            {'id': 'sign_east', 'x': 9, 'y': 8, 'trigger': 'interact', 'script': [['text', 'ROUTE 18 - CINNABAR ISLAND east!']]} ,
        ]))

    # ---------------- CINNABAR ISLAND 24x20 (west: Route 18) ----------------
    g = G(24, 20)
    border(g, 't')
    g.vline(0, 9, 10, 'p')     # west -> Route 18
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
    # POKEMON MANSION x15-22 y12-16, doors (18,16),(19,16)
    g.rect(15, 12, 8, 1, 'D'); g.rect(15, 13, 8, 2, 'R'); g.rect(15, 15, 8, 1, 'H')
    g.set(16, 15, 'O'); g.set(21, 15, 'O'); g.rect(15, 16, 8, 1, 'H'); g.set(18, 16, 'd'); g.set(19, 16, 'd')
    g.set(10, 10, 'n'); g.set(13, 17, 'n'); g.set(14, 10, 'n'); g.set(20, 11, 'n')
    write(M('cinnabar_island', 'CINNABAR ISLAND', 'overworld', legend(OW, TOWN), g.rows(),
        warps=[
            {'x': 5, 'y': 8, 'to': 'cinnabar_mart', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 18, 'y': 8, 'to': 'cinnabar_center', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 11, 'y': 7, 'to': 'cinnabar_gym', 'x2': 6, 'y2': 8, 'dir': 'S'},
            {'x': 12, 'y': 7, 'to': 'cinnabar_gym', 'x2': 7, 'y2': 8, 'dir': 'S'},
            {'x': 5, 'y': 16, 'to': 'cinnabar_house', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 18, 'y': 16, 'to': 'cinnabar_mansion', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 19, 'y': 16, 'to': 'cinnabar_mansion', 'x2': 5, 'y2': 7, 'dir': 'S'},
        ],
        npcs=[
            {'id': 'girl', 'sprite': 'girl_twin', 'x': 9, 'y': 12, 'dir': 'E', 'type': 'wander'},
            {'id': 'scientist', 'sprite': 'psychic', 'x': 8, 'y': 13, 'dir': 'N', 'type': 'look',
             'script': [["text", "SCIENTIST: The POKEMON MANSION burned down years ago... but something still lurks inside!"]]} ,
            {'id': 'youngster', 'sprite': 'youngster', 'x': 20, 'y': 18, 'dir': 'W', 'type': 'look',
             'script': [["text", "CINNABAR GYM is north - BLAINE's fire types are scorching!"]]} ,
        ],
        encounters={'grass': {'rate': 0, 'slots': []}},
        items=[],
        hidden=[{'x': 1, 'y': 18, 'item': 'full_restore', 'count': 1, 'flag': 'cin_h_fullrestore'}],
        events=[
            {'id': 'sign_island', 'x': 10, 'y': 10, 'trigger': 'interact', 'script': [['text', 'CINNABAR ISLAND - A Volcanic Island!']]} ,
            {'id': 'sign_west', 'x': 13, 'y': 17, 'trigger': 'interact', 'script': [['text', 'ROUTE 18 west - FUCHSIA CITY!']]} ,
            {'id': 'sign_gym', 'x': 14, 'y': 10, 'trigger': 'interact', 'script': [["text", "CINNABAR GYM (north) - BLAINE's fire types!"]]} ,
            {'id': 'sign_mansion', 'x': 20, 'y': 11, 'trigger': 'interact', 'script': [['text', 'POKEMON MANSION - burned ruins. Do not enter!']]} ,
        ]))

    simple_interior('cinnabar_center', 'FAKEMON CENTER', 'cinnabar_island', 18, 9, [
        {'id': 'nurse', 'sprite': 'nurse', 'x': 4, 'y': 1, 'dir': 'S', 'type': 'static',
         'script': [['text', '{center:greeting}'], ['heal'], ['sound', 'heal'], ['text', '{center:healed}']]} ,
        {'id': 'pc_user', 'sprite': 'youngster', 'x': 1, 'y': 2, 'dir': 'E', 'type': 'static',
         'script': [["text", "It's the FAKEMON STORAGE SYSTEM!"], ['pc']]}], floor=',')
    simple_interior('cinnabar_mart', 'FAKEMON MART', 'cinnabar_island', 5, 9, [
        {'id': 'clerk', 'sprite': 'mart_clerk', 'x': 4, 'y': 1, 'dir': 'S', 'type': 'static',
         'script': [['text', '{mart:greeting}'], ['mart', ['potion', 'super_potion', 'hyper_potion', 'full_restore', 'poke_ball', 'great_ball', 'ultra_ball', 'antidote', 'burn_heal', 'ice_heal', 'awakening', 'full_heal', 'repel', 'super_repel', 'escape_rope', 'revive', 'max_revive', 'x_attack', 'x_speed', 'dire_hit', 'poke_doll']]]}],
        extra=lambda g: (g.set(1, 1, 'S'), g.set(8, 1, 'S'), g.set(1, 4, 'S'), g.set(8, 4, 'S')))
    simple_interior('cinnabar_house', 'CINNABAR HOUSE', 'cinnabar_island', 5, 17, [
        {'id': 'woman', 'sprite': 'lass', 'x': 6, 'y': 3, 'dir': 'W', 'type': 'static',
         'script': [["text", "WOMAN: My CLEFAIRY... sorry, my FAKEMON loves the warm island air!"]]}],
        extra=lambda g: (g.rect(1, 1, 3, 2, 'E'), g.set(7, 1, 'V'), g.rect(2, 4, 6, 2, 'T')))
    # ---------------- POKEMON MANSION (burned ruin: 1F, 2F, top floor) ----------------
    # Floors 10x9, interior tileset; 'x' = burnt floor (interior:mansion_floor) with
    # the 'mansion' wild-encounter zone; the top floor can spawn MEWTWO (dex 150).
    # All floors: up-stairs 'U' at (4,1),(5,1), down-stairs 'U' at (4,8),(5,8).
    # 1F
    g = G(10, 9, '.')
    border(g, 'W', 'NESW')
    g.set(4, 8, 'm'); g.set(5, 8, 'm')          # exit -> cinnabar_island
    g.set(4, 1, 'U'); g.set(5, 1, 'U')          # up -> mansion_f2
    g.rect(1, 3, 2, 2, 'x'); g.rect(7, 4, 2, 2, 'x')   # burnt patches (encounters)
    g.set(1, 1, 'B'); g.set(8, 7, 'k')          # plaque, TM44 ball
    write(M('cinnabar_mansion', 'POKEMON MANSION 1F', 'interior', legend(INT, {'k': 'overworld:pokeball'}), g.rows(),
        warps=[
            {'x': 4, 'y': 8, 'to': 'cinnabar_island', 'x2': 18, 'y2': 17, 'dir': 'N'},
            {'x': 5, 'y': 8, 'to': 'cinnabar_island', 'x2': 19, 'y2': 17, 'dir': 'N'},
            {'x': 4, 'y': 1, 'to': 'mansion_f2', 'x2': 4, 'y2': 7, 'dir': 'N'},
            {'x': 5, 'y': 1, 'to': 'mansion_f2', 'x2': 5, 'y2': 7, 'dir': 'N'},
        ],
        npcs=[
            {'id': 'scientist', 'sprite': 'psychic', 'x': 7, 'y': 2, 'dir': 'S', 'type': 'static',
             'script': [["text", "SCIENTIST: The MANSION burned years ago... but something still lurks on the top floor!"]]} ,
        ],
        items=[{'x': 8, 'y': 7, 'item': 'tm44', 'count': 1, 'flag': 'mansion_tm44'}],
        events=[
            {'id': 'plaque', 'x': 1, 'y': 1, 'trigger': 'interact', 'script': [['text', 'A charred plaque: POKEMON MANSION - built in the last century. Restricted area.']]} ,
        ],
        encounters={'mansion': {'rate': 25, 'slots': [
            {'species': 88, 'level': 33, 'weight': 20}, {'species': 109, 'level': 33, 'weight': 20},
            {'species': 19, 'level': 33, 'weight': 10}, {'species': 88, 'level': 34, 'weight': 10},
            {'species': 109, 'level': 34, 'weight': 10}, {'species': 89, 'level': 35, 'weight': 10},
            {'species': 110, 'level': 36, 'weight': 5}, {'species': 126, 'level': 37, 'weight': 5},
            {'species': 20, 'level': 34, 'weight': 5}, {'species': 132, 'level': 38, 'weight': 5}]}}))
    # 2F
    g = G(10, 9, '.')
    border(g, 'W', 'NESW')
    g.set(4, 8, 'U'); g.set(5, 8, 'U')          # down -> 1F
    g.set(4, 1, 'U'); g.set(5, 1, 'U')          # up -> top floor
    g.rect(1, 2, 3, 3, 'x'); g.rect(6, 2, 3, 3, 'x')
    g.set(1, 7, 'k')                            # TM29 ball
    write(M('mansion_f2', 'POKEMON MANSION 2F', 'interior', legend(INT, {'k': 'overworld:pokeball'}), g.rows(),
        warps=[
            {'x': 4, 'y': 8, 'to': 'cinnabar_mansion', 'x2': 4, 'y2': 2, 'dir': 'S'},
            {'x': 5, 'y': 8, 'to': 'cinnabar_mansion', 'x2': 5, 'y2': 2, 'dir': 'S'},
            {'x': 4, 'y': 1, 'to': 'mansion_f3', 'x2': 4, 'y2': 7, 'dir': 'N'},
            {'x': 5, 'y': 1, 'to': 'mansion_f3', 'x2': 5, 'y2': 7, 'dir': 'N'},
        ],
        npcs=[
            {'id': 'burglar', 'sprite': 'rocker', 'x': 2, 'y': 5, 'dir': 'E', 'type': 'static',
             'script': [["text", "BURGLAR: This ruin is mine! Beat me and search it!"],
                        ['battle', 'mansion_burglar', 'mansion_burglar_done'],
                        ["text", "BURGLAR: Robbed!"]]} ,
            {'id': 'scientist2', 'sprite': 'psychic', 'x': 7, 'y': 5, 'dir': 'W', 'type': 'static',
             'script': [["text", "SCIENTIST: My FAKEMON experiments escaped into the mansion!"],
                        ['battle', 'mansion_scientist', 'mansion_scientist_done'],
                        ["text", "SCIENTIST: Fascinating!"]]} ,
        ],
        items=[{'x': 1, 'y': 7, 'item': 'tm29', 'count': 1, 'flag': 'mansion_tm29'}],
        events=[],
        encounters={'mansion': {'rate': 30, 'slots': [
            {'species': 88, 'level': 35, 'weight': 20}, {'species': 109, 'level': 35, 'weight': 20},
            {'species': 89, 'level': 36, 'weight': 15}, {'species': 110, 'level': 37, 'weight': 10},
            {'species': 126, 'level': 38, 'weight': 10}, {'species': 19, 'level': 35, 'weight': 10},
            {'species': 20, 'level': 36, 'weight': 5}, {'species': 132, 'level': 37, 'weight': 10}]}}))
    # Top floor: the whole floor is burnt rubble (encounter zone); MEWTWO can appear
    g = G(10, 9, '.')
    border(g, 'W', 'NESW')
    g.set(4, 8, 'U'); g.set(5, 8, 'U')          # down -> 2F
    g.rect(1, 1, 8, 6, 'x')
    g.rect(3, 3, 4, 1, 'c')                     # altar carpet
    g.set(1, 7, 'k')                            # MAX REVIVE ball
    write(M('mansion_f3', 'POKEMON MANSION TOP', 'interior', legend(INT, {'k': 'overworld:pokeball'}), g.rows(),
        warps=[
            {'x': 4, 'y': 8, 'to': 'mansion_f2', 'x2': 4, 'y2': 2, 'dir': 'S'},
            {'x': 5, 'y': 8, 'to': 'mansion_f2', 'x2': 5, 'y2': 2, 'dir': 'S'},
        ],
        npcs=[
            {'id': 'scientist3', 'sprite': 'psychic', 'x': 8, 'y': 2, 'dir': 'W', 'type': 'static',
             'script': [["text", "SCIENTIST: The top floor... MEWTWO was created here!"],
                        ['battle', 'mansion_scientist_b', 'mansion_scientist_b_done'],
                        ["text", "SCIENTIST: It waits in the ashes..."]]} ,
        ],
        items=[{'x': 1, 'y': 7, 'item': 'max_revive', 'count': 1, 'flag': 'mansion_maxrevive'}],
        events=[
            {'id': 'diary', 'x': 4, 'y': 3, 'trigger': 'interact', 'script': [["text", "A burned diary: '...it grew too strong. It waits in the ashes above.'"]]} ,
        ],
        encounters={'mansion': {'rate': 40, 'slots': [
            {'species': 89, 'level': 38, 'weight': 25}, {'species': 110, 'level': 38, 'weight': 25},
            {'species': 126, 'level': 39, 'weight': 15}, {'species': 88, 'level': 38, 'weight': 10},
            {'species': 109, 'level': 38, 'weight': 10}, {'species': 150, 'level': 70, 'weight': 15}]}}))

    # ---------------- CINNABAR GYM 14x10 ----------------
    g = G(14, 10, ',')
    border(g, 'W', 'NESW')
    g.rect(6, 9, 2, 1, 'c')
    g.vline(6, 2, 9, 'c'); g.vline(7, 2, 9, 'c')
    g.hline(2, 11, 2, 'c')
    g.set(1, 1, 'L'); g.set(12, 1, 'L')   # planters
    g.set(1, 8, 'k')                      # TM38 after win
    write(M('cinnabar_gym', 'CINNABAR GYM', 'interior', legend(INT, {'k': 'overworld:pokeball'}), g.rows(),
        warps=[{'x': 6, 'y': 9, 'to': 'cinnabar_island', 'x2': 11, 'y2': 8, 'dir': 'N'},
               {'x': 7, 'y': 9, 'to': 'cinnabar_island', 'x2': 12, 'y2': 8, 'dir': 'N'}],
        npcs=[
            {'id': 'cgym_a', 'sprite': 'psychic', 'x': 2, 'y': 5, 'dir': 'E', 'type': 'sight', 'sight': 3, 'battle': 'cinnabar_gym_trainer_a', 'flag': 'cgym_a_done', 'dialog': 'cinnabar_gym_trainer_a'},
            {'id': 'cgym_b', 'sprite': 'psychic', 'x': 11, 'y': 5, 'dir': 'W', 'type': 'sight', 'sight': 3, 'battle': 'cinnabar_gym_trainer_b', 'flag': 'cgym_b_done', 'dialog': 'cinnabar_gym_trainer_b'},
            {'id': 'blaine', 'sprite': 'gym_leader_blaine', 'x': 6, 'y': 1, 'dir': 'S', 'type': 'static', 'battle': 'blaine', 'flag': 'blaine_done',
             'script': [['text', 'BLAINE: Hah! Fire types are the hottest! My GYM is a furnace!'],
                        ['battle', 'blaine', 'blaine_defeated'],
                        ['give_badge', 'volcano'], ['sound', 'badge'], ['give_item', 'tm38', 1],
                        ['set_flag', 'blaine_defeated'],
                        ['text', 'BLAINE: Take TM38! You earned the VOLCANO BADGE!']]} ,
            {'id': 'guide', 'sprite': 'gym_guide', 'x': 10, 'y': 8, 'dir': 'W', 'type': 'static',
             'script': [["text", "GYM GUIDE: Fire is weak to WATER, GROUND, and ROCK!"]]} ,
        ],
        items=[{'x': 1, 'y': 8, 'item': 'tm38', 'count': 1, 'flag': 'gym_tm38', 'cond_flag': 'blaine_defeated'}],
        events=[]))

if __name__ == '__main__':
    build()
    print('maps I written')
