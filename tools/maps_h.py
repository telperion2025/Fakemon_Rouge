"""Maps part H: the Fuchsia City leg of the walkthrough (GameFAQs 64175 order:
Celadon -> Route 16 -> Route 17 (Cycling Road) -> Fuchsia City -> Fuchsia Gym,
Soul Badge; plus the SAFARI ZONE gate lobby and the zone itself (entry fee,
500-step counter, safari-only balls, bait/rock).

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
        {'id': 'trader', 'sprite': 'officer', 'x': 2, 'y': 3, 'dir': 'E', 'type': 'static',
         'script': [['text', 'SWIMMER: My SEEL for your SLOWPOKE! Water for... slow. Deal!'],
                    ['trade', 'trade_slowpoke_seel'],
                    ['text', 'SWIMMER: Splash!']]},
        {'id': 'man', 'sprite': 'fisher', 'x': 6, 'y': 3, 'dir': 'W', 'type': 'static',
         'script': [["if_not_flag", "got_hm03",
                     [["text", "MAN: KOGA used to be a ninja! Now he runs the FUCHSIA GYM!"],
                      ["give_item", "hm03", 1], ["set_flag", "got_hm03"],
                      ["give_item", "hm04", 1], ["set_flag", "got_hm04"],
                      ["text", "MAN: HM03 SURF and HM04 STRENGTH - the sea and the boulders obey now!"]],
                     [["text", "MAN: KOGA used to be a ninja! Now he runs the FUCHSIA GYM!"]]]]}],
        extra=lambda g: (g.rect(1, 1, 3, 2, 'E'), g.set(7, 1, 'V'), g.rect(2, 4, 6, 2, 'T')))
    # SAFARI ZONE gate lobby: pay the warden, then the north gate (event-gated)
    # warps into the zone itself
    WARDEN_SCRIPT = [
        ['if_flag', 'safari_active',
         [["text", "WARDEN: You already paid! Head north through the gate!"]],
         [
             ['text', 'WARDEN: Welcome to the SAFARI ZONE! ¥500 buys 500 steps and 30 SAFARI BALLS!'],
             ['menu', ['YES - ¥500', 'NO'], 'choice'],
             ['if_var_eq', 'choice', 0,
              [
                  ['if_money', 500,
                   [
                       ['take_money', 500],
                       ['give_item', 'safari_ball', 30],
                       ['set_state_var', 'safari_steps', 500],
                       ['set_flag', 'safari_active'],
                       ['sound', 'item'],
                       ['text', 'WARDEN: Head north through the gate. Good luck out there!'],
                   ],
                   [
                       ['text', "WARDEN: You don't have enough money! Come back when you do!"],
                   ]],
              ],
              [
                  ['text', "WARDEN: Come back when you're ready!"],
              ]],
         ]],
    ]
    GATE_SCRIPT = [
        ['if_flag', 'safari_active',
         [['warp', 'safari_zone', 11, 16, 'N']],
         [['text', 'WARDEN: You must pay the ¥500 entry fee at the counter first!']]],
    ]
    g = G(10, 9, '.')
    border(g, 'W', 'NESW')
    g.set(4, 8, 'm'); g.set(5, 8, 'm')          # south exit -> fuchsia_city
    g.set(4, 0, 'm'); g.set(5, 0, 'm')          # north gate -> safari_zone (event-gated)
    g.rect(1, 2, 3, 1, 'K')                     # counter (leaves x>=4 open for the gate path)
    g.set(1, 1, 'S'); g.set(8, 4, 'L')
    write(M('fuchsia_safari', 'SAFARI ZONE', 'interior', legend(INT), g.rows(),
        warps=[{'x': 4, 'y': 8, 'to': 'fuchsia_city', 'x2': 18, 'y2': 17, 'dir': 'N'},
               {'x': 5, 'y': 8, 'to': 'fuchsia_city', 'x2': 19, 'y2': 17, 'dir': 'N'},
               {'x': 4, 'y': 0, 'to': 'safari_zone', 'x2': 11, 'y2': 16, 'dir': 'N', 'event': 'gate'},
               {'x': 5, 'y': 0, 'to': 'safari_zone', 'x2': 12, 'y2': 16, 'dir': 'N', 'event': 'gate'}],
        npcs=[{'id': 'warden', 'sprite': 'fisher', 'x': 4, 'y': 1, 'dir': 'S', 'type': 'static',
               'script': WARDEN_SCRIPT}],
        events=[],
        scripts={'gate': GATE_SCRIPT}))

    # ---------------- SAFARI ZONE 24x20 (the actual zone) ----------------
    g = G(24, 20, '.')
    border(g, 't', 'NESW')
    g.rect(3, 3, 8, 5, 'G')                    # tall grass patches (encounters)
    g.rect(14, 3, 7, 4, 'F')
    g.rect(4, 11, 6, 5, 'F')
    g.rect(15, 10, 6, 6, 'G')
    g.rect(11, 5, 4, 3, 'w')                   # pond (needs SURF to cross)
    g.rect(11, 1, 2, 18, 'p')                  # main path x=11,12 (south gate at y=18)
    g.rect(1, 8, 22, 1, 'p')                   # east-west paths
    g.rect(1, 14, 22, 1, 'p')
    g.rect(8, 17, 3, 1, 'X'); g.rect(13, 17, 3, 1, 'X')   # gate fence posts
    g.set(10, 2, 'n'); g.set(13, 9, 'n'); g.set(10, 15, 'n')
    g.set(2, 18, 'b'); g.set(21, 18, 'b')
    write(M('safari_zone', 'SAFARI ZONE', 'overworld', legend(OW), g.rows(),
        warps=[{'x': 11, 'y': 18, 'to': 'fuchsia_safari', 'x2': 4, 'y2': 1, 'dir': 'S'},
               {'x': 12, 'y': 18, 'to': 'fuchsia_safari', 'x2': 5, 'y2': 1, 'dir': 'S'}],
        npcs=[{'id': 'ranger', 'sprite': 'officer', 'x': 16, 'y': 12, 'dir': 'W', 'type': 'look',
               'script': [["text", "RANGER: Throw BAIT to calm them down, or a ROCK to anger them!"]]}],
        encounters={'grass': {'rate': 40, 'slots': [
            {'species': 29, 'level': 24, 'weight': 20},   # Nidoran F
            {'species': 32, 'level': 24, 'weight': 20},   # Nidoran M
            {'species': 46, 'level': 25, 'weight': 10},   # Paras
            {'species': 102, 'level': 26, 'weight': 10},  # Exeggcute
            {'species': 111, 'level': 28, 'weight': 10},  # Rhyhorn
            {'species': 128, 'level': 28, 'weight': 6},   # Tauros
            {'species': 115, 'level': 30, 'weight': 6},   # Kangaskhan
            {'species': 113, 'level': 30, 'weight': 6},   # Chansey
            {'species': 123, 'level': 30, 'weight': 6},   # Scyther
            {'species': 127, 'level': 30, 'weight': 6},   # Pinsir
        ]}},
        hidden=[
            {'x': 3, 'y': 3, 'item': 'safari_ball', 'count': 5, 'flag': 'sz_ball1'},
            {'x': 20, 'y': 4, 'item': 'bait', 'count': 2, 'flag': 'sz_bait'},
            {'x': 5, 'y': 15, 'item': 'rock', 'count': 2, 'flag': 'sz_rock'},
            {'x': 18, 'y': 15, 'item': 'full_restore', 'count': 1, 'flag': 'sz_fullrestore'},
        ],
        events=[
            {'id': 'sign_welcome', 'x': 10, 'y': 2, 'trigger': 'interact',
             'script': [["text", "SAFARI ZONE - 500 steps, 30 SAFARI BALLS per entry. Catch rare FAKEMON!"]]} ,
            {'id': 'sign_pond', 'x': 13, 'y': 9, 'trigger': 'interact',
             'script': [["text", "A quiet pond. Something might be surfacing..."]]} ,
            {'id': 'sign_tips', 'x': 10, 'y': 15, 'trigger': 'interact',
             'script': [["text", "TIPS: BAIT raises the catch rate. You can't run from battles here!"]]} ,
        ]))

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
