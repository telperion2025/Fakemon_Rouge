"""Maps part A: Pallet Town, Route 1, Viridian City, Route 2, Viridian Forest + interiors."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maps_common import M, write, legend, OW, TOWN, INT, CAVE

class G:
    def __init__(self, w, h, fill='.'):
        self.w, self.h = w, h
        self.g = [[fill] * w for _ in range(h)]
    def set(self, x, y, ch):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.g[y][x] = ch
    def rect(self, x, y, w, h, ch):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.set(i, j, ch)
    def hline(self, x0, x1, y, ch):
        for i in range(x0, x1 + 1):
            self.set(i, y, ch)
    def vline(self, x, y0, y1, ch):
        for j in range(y0, y1 + 1):
            self.set(x, j, ch)
    def rows(self):
        return [''.join(r) for r in self.g]

def border(g, ch='t', edges='NESW'):
    if 'N' in edges: g.hline(0, g.w - 1, 0, ch)
    if 'S' in edges: g.hline(0, g.w - 1, g.h - 1, ch)
    if 'W' in edges: g.vline(0, 0, g.h - 1, ch)
    if 'E' in edges: g.vline(g.w - 1, 0, g.h - 1, ch)

def house(g, x, y, w=5, h=5):
    g.rect(x, y, w, 1, 'D')          # roof ridge
    g.rect(x, y + 1, w, h - 3, 'R')  # roof
    g.rect(x, y + h - 2, w, 1, 'H')  # wall w/ window
    g.set(x + 2, y + h - 2, 'O')
    g.rect(x, y + h - 1, w, 1, 'H')  # front wall
    g.set(x + w // 2, y + h - 1, 'd')  # door

OAK_AFTER = [['text', 'OAK: Go on, {player}! Your legend is unfolding! VIRIDIAN, PEWTER, CERULEAN await!']]
OAK_PARCEL = [['text', 'OAK: {player}! You delivered my PARCEL! As promised, take this!'],
              ['set_flag', 'pokedex_received'], ['give_item', 'town_map', 1], ['sound', 'badge'],
              ['text', "OAK: That is the FAKEDEX! It records data on FAKEMON you see and catch! And a TOWN MAP! The old man in VIRIDIAN will let you pass now!"],
              ['set_flag', 'got_pokedex']]
OAK_STARTER = [['text', 'OAK: The MART in VIRIDIAN CITY is holding my PARCEL! Fetch it for me, {player}!']]
OAK_INTRO = [['text', '{intro:oak_welcome}'], ['text', '{intro:oak_fighters}'], ['text', '{intro:oak_lab}']]
OAK_GREETING = [['if_flag', 'pokedex_received', OAK_AFTER,
                 [['if_flag', 'has_parcel', OAK_PARCEL,
                   [['if_flag', 'got_starter', OAK_STARTER, OAK_INTRO]]]]]]

def build():
    # ---------------- PALLET TOWN 20x18 ----------------
    g = G(20, 18)
    border(g, 't')
    g.hline(9, 10, 0, 'p')          # north exit to Route 1
    g.vline(9, 1, 6, 'p')           # street up the west side of the lab
    g.hline(2, 17, 6, 'p')          # street along the house fronts
    # grass patches + flowers
    for (x, y) in [(1,8),(3,9),(5,8),(1,12),(4,14),(6,12),(2,16),(13,8),(16,10),(18,8),(15,13),(17,15),(13,16),(11,16),(14,17)]:
        g.set(x, y, 'f')
    for (x, y) in [(2,9),(5,11),(3,14),(7,16),(12,9),(15,12),(18,15),(13,17),(6,8),(16,9),(11,12),(7,9)]:
        g.set(x, y, 'G')
    house(g, 2, 1)                  # player house, door (4,5)
    house(g, 15, 1)                 # rival house, door (17,5)
    # Oak's lab x10-14, y1-5, door (12,5)
    g.rect(10, 1, 5, 1, 'D'); g.rect(10, 2, 5, 2, 'R')
    g.rect(10, 4, 5, 1, 'H'); g.set(11, 4, 'O'); g.set(13, 4, 'O')
    g.rect(10, 5, 5, 1, 'H'); g.set(12, 5, 'd')
    g.set(8, 5, 'n')                # lab sign (off the street)
    # signs
    g.set(8, 7, 'n'); g.set(8, 2, 'n')
    write(M('pallet_town', 'PALLET TOWN', 'overworld', legend(OW, TOWN),
        g.rows(),
        warps=[
            {'x': 4, 'y': 5, 'to': 'player_house', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 17, 'y': 5, 'to': 'rival_house', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 12, 'y': 5, 'to': 'oak_lab', 'x2': 5, 'y2': 7, 'dir': 'S'},
        ],
        npcs=[
            {'id': 'daisy', 'sprite': 'girl_twin', 'x': 5, 'y': 9, 'dir': 'S', 'type': 'wander'},
        ],
        encounters={'grass': {'rate': 0, 'slots': []}},
        items=[],
        events=[
            {'id': 'sign_town', 'x': 8, 'y': 7, 'trigger': 'interact', 'script': [['text', '{sign:pallet:0}']]} ,
            {'id': 'sign_route', 'x': 8, 'y': 2, 'trigger': 'interact', 'script': [['text', '{sign:route1:0}'], ['text', '{sign:route1:1}']]} ,
            {'id': 'lab_sign', 'x': 8, 'y': 5, 'trigger': 'interact', 'script': [['text', "OAK'S LAB"]]} ,
        ]))

    # ---------------- player_house 10x9 ----------------
    g = G(10, 9, '.')
    border(g, 'W', 'NESW')
    g.rect(4, 8, 2, 1, 'm')
    g.set(4, 8, 'm')
    g.rect(1, 1, 3, 2, 'E')   # bed
    g.set(7, 1, 'V')          # tv
    g.set(8, 1, 'L')          # plant
    g.rect(2, 4, 6, 2, 'T')   # table
    write(M('player_house', "PLAYER'S HOUSE", 'interior', legend(INT),
        g.rows(),
        warps=[{'x': 4, 'y': 8, 'to': 'pallet_town', 'x2': 4, 'y2': 6, 'dir': 'N'}],
        npcs=[{'id': 'mom', 'sprite': 'mother', 'x': 6, 'y': 3, 'dir': 'W',
               'script': [['text', 'MOM: {player}! Your FAKEMON look healthy! Take a POTION from the PC, dear!'],
                          ['if_flag', 'got_potion_from_mom', [], [['give_item', 'potion', 1], ['set_flag', 'got_potion_from_mom'], ['text', 'MOM: There you go!']]]]}],
        events=[]))

    # ---------------- rival_house 10x9 ----------------
    g = G(10, 9, '.')
    border(g, 'W', 'NESW')
    g.set(4, 8, 'm')
    g.rect(1, 1, 3, 2, 'E'); g.set(7, 1, 'V'); g.set(8, 2, 'L')
    g.rect(2, 4, 6, 2, 'T')
    write(M('rival_house', "RIVAL'S HOUSE", 'interior', legend(INT),
        g.rows(),
        warps=[{'x': 4, 'y': 8, 'to': 'pallet_town', 'x2': 15, 'y2': 6, 'dir': 'N'}],
        npcs=[{'id': 'daisy2', 'sprite': 'girl_twin', 'x': 6, 'y': 3, 'dir': 'N',
               'script': [['text', 'DAISY: Hi, {player}! My brother is a handful, isn\'t he?']]}],
        events=[]))

    # ---------------- oak_lab 12x9 ----------------
    g = G(12, 9, '.')
    border(g, 'W', 'NESW')
    g.set(5, 8, 'm'); g.set(6, 8, 'm')
    g.rect(1, 1, 3, 1, 'B'); g.rect(8, 1, 3, 1, 'B')   # bookshelves
    g.rect(4, 1, 4, 1, 'T')                              # table
    g.set(2, 5, 'P'); g.set(9, 5, 'P')                   # PCs
    g.set(5, 3, 'k'); g.set(6, 3, 'k'); g.set(7, 3, 'k')    # pokeballs on table (starter choice)
    write(M('oak_lab', "OAK'S LAB", 'interior', legend(INT, {'k': 'overworld:pokeball'}),
        g.rows(),
        warps=[{'x': 5, 'y': 8, 'to': 'pallet_town', 'x2': 12, 'y2': 6, 'dir': 'N'}],
        npcs=[
            {'id': 'oak', 'sprite': 'oak', 'x': 5, 'y': 2, 'dir': 'S', 'type': 'static',
             'script': 'oak_greeting'},
            {'id': 'rival', 'sprite': 'rival', 'x': 7, 'y': 2, 'dir': 'W', 'type': 'static',
             'script': 'rival_greeting'},
            {'id': 'aide', 'sprite': 'mart_clerk', 'x': 10, 'y': 5, 'dir': 'W', 'type': 'static',
             'script': [['text', 'AIDE: Those are FAKE BALLS! They contain FAKEMON!']]} ,
        ],
        events=[
            {'id': 'ball1', 'x': 5, 'y': 3, 'trigger': 'interact', 'flag': 'chose_starter',
             'script': [['choice_starter', 1]]},
            {'id': 'ball2', 'x': 6, 'y': 3, 'trigger': 'interact', 'flag': 'chose_starter',
             'script': [['choice_starter', 4]]},
            {'id': 'ball3', 'x': 7, 'y': 3, 'trigger': 'interact', 'flag': 'chose_starter',
             'script': [['choice_starter', 7]]},
        ],
        scripts={
            'oak_greeting': OAK_GREETING,
            'rival_greeting': [['text', '{intro:rival_challenge}'],
                               ['if_flag', 'got_starter',
                                [['battle_dynamic', 'rival1', 'rival1_done'],
                                 ['text', '{intro:after_rival}']],
                                [['text', '{intro:rival_wait}']]]],
        }))

    # ---------------- ROUTE 1 10x20 ----------------
    g = G(10, 20)
    border(g, 't')
    g.hline(4, 5, 0, 'p')      # north -> Viridian
    g.hline(4, 5, 19, 'p')     # south -> Pallet
    g.vline(4, 0, 19, 'p'); g.vline(5, 0, 19, 'p')
    for (x, y) in [(1,3),(2,4),(7,3),(8,5),(1,8),(2,9),(7,8),(8,10),(1,13),(2,14),(7,14),(8,16),(2,17)]:
        g.set(x, y, 'G')
    g.set(2, 10, 'k')          # potion ball
    write(M('route1', 'ROUTE 1', 'overworld', legend(OW),
        g.rows(),
        encounters={'grass': {'rate': 25, 'slots': [
            {'species': 16, 'level': 3, 'weight': 20}, {'species': 19, 'level': 3, 'weight': 20},
            {'species': 16, 'level': 4, 'weight': 10}, {'species': 19, 'level': 4, 'weight': 10},
            {'species': 16, 'level': 2, 'weight': 10}, {'species': 19, 'level': 2, 'weight': 10},
            {'species': 16, 'level': 5, 'weight': 5}, {'species': 19, 'level': 5, 'weight': 5},
            {'species': 19, 'level': 3, 'weight': 5}, {'species': 16, 'level': 3, 'weight': 5}]}},
        items=[{'x': 2, 'y': 10, 'item': 'potion', 'count': 1, 'flag': 'route1_potion'}],
        npcs=[],
        events=[{'id': 'sign', 'x': 3, 'y': 18, 'trigger': 'interact', 'script': [['text', '{sign:route1:0}'], ['text', '{sign:route1:1}']]}],
        ))
    # fix: sign tile should be visible
    # (added below by patching ground is unnecessary; event coords can be on grass)

    # ---------------- VIRIDIAN CITY 24x20 ----------------
    g = G(24, 20)
    border(g, 't')
    g.hline(11, 11, 0, 'p')     # north -> Route 2 (old man gate, 1-wide)
    g.hline(11, 12, 19, 'p')    # south -> Route 1
    g.vline(23, 9, 10, 'p')     # east -> Route 22 (Indigo Plateau)
    g.vline(11, 0, 19, 'p')
    g.hline(3, 20, 8, 'p')      # street to mart/center/gym
    g.hline(3, 20, 16, 'p')     # street to houses
    for (x, y) in [(1,2),(5,2),(18,2),(22,3),(2,12),(6,13),(17,12),(21,13),(2,18),(8,18),(15,18),(22,18)]:
        g.set(x, y, 'f')
    for (x, y) in [(4,11),(7,12),(16,11),(19,13),(9,18),(14,13),(21,16),(1,16)]:
        g.set(x, y, 'G')
    # mart x3-7 y4-8 door (5,8); center x16-20 y4-8 door (18,8); gym x9-14 y3-7 door (11,7)
    house(g, 3, 4); g.set(5, 4, 'M')   # mart sign on roof
    house(g, 16, 4); g.set(18, 4, 'C')
    g.rect(9, 3, 6, 1, 'D'); g.rect(9, 4, 6, 2, 'R'); g.rect(9, 6, 6, 1, 'H')
    g.set(10, 6, 'O'); g.set(13, 6, 'O'); g.rect(9, 7, 6, 1, 'H'); g.set(11, 7, 'd'); g.set(12, 7, 'd')
    g.set(9, 2, 'Y')                   # gym sign
    house(g, 3, 12)                    # house door (5,16)
    house(g, 16, 12)                   # house door (18,16)
    g.set(10, 10, 'n'); g.set(13, 17, 'n'); g.set(22, 8, 'n')
    write(M('viridian_city', 'VIRIDIAN CITY', 'overworld', legend(OW, TOWN),
        g.rows(),
        warps=[
            {'x': 5, 'y': 8, 'to': 'viridian_mart', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 18, 'y': 8, 'to': 'viridian_center', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 11, 'y': 7, 'to': 'viridian_gym_lobby', 'x2': 5, 'y2': 7, 'dir': 'S', 'event': 'gym_door'},
            {'x': 12, 'y': 7, 'to': 'viridian_gym_lobby', 'x2': 6, 'y2': 7, 'dir': 'S', 'event': 'gym_door'},
            {'x': 5, 'y': 16, 'to': 'viridian_house', 'x2': 4, 'y2': 7, 'dir': 'S'},
            {'x': 18, 'y': 16, 'to': 'viridian_house2', 'x2': 4, 'y2': 7, 'dir': 'S'},
        ],
        npcs=[
            {'id': 'old_man', 'sprite': 'oak', 'x': 11, 'y': 1, 'dir': 'S', 'type': 'static',
             'script': 'old_man'},
            {'id': 'guard', 'sprite': 'guard', 'x': 12, 'y': 1, 'dir': 'S', 'type': 'static', 'cond_flag': 'old_man_moved',
             'script': [['text', 'The path north is clear now. ROUTE 2 awaits!']]} ,
            {'id': 'lass', 'sprite': 'lass', 'x': 8, 'y': 12, 'dir': 'E', 'type': 'wander'},
            {'id': 'youngster', 'sprite': 'youngster', 'x': 15, 'y': 10, 'dir': 'N', 'type': 'look'},
        ],
        encounters={'grass': {'rate': 10, 'slots': [
            {'species': 16, 'level': 3, 'weight': 20}, {'species': 19, 'level': 3, 'weight': 20},
            {'species': 13, 'level': 4, 'weight': 10}, {'species': 10, 'level': 4, 'weight': 10},
            {'species': 16, 'level': 4, 'weight': 10}, {'species': 19, 'level': 5, 'weight': 10},
            {'species': 25, 'level': 3, 'weight': 5}, {'species': 16, 'level': 5, 'weight': 5},
            {'species': 19, 'level': 4, 'weight': 5}, {'species': 13, 'level': 5, 'weight': 5}]}},
        items=[{'x': 2, 'y': 18, 'item': 'potion', 'count': 1, 'flag': 'viridian_potion'}],
        hidden=[
            {'x': 6, 'y': 18, 'item': 'antidote', 'count': 1, 'flag': 'viridian_h_antidote'},
            {'x': 20, 'y': 18, 'item': 'ether', 'count': 1, 'flag': 'viridian_h_ether'},
            {'x': 21, 'y': 2, 'item': 'great_ball', 'count': 1, 'flag': 'viridian_h_greatball'},
            {'x': 1, 'y': 9, 'item': 'rare_candy', 'count': 1, 'flag': 'viridian_h_candy'},
        ],
        events=[
            {'id': 'sign_city', 'x': 10, 'y': 10, 'trigger': 'interact', 'script': [['text', 'VIRIDIAN CITY - The Eternally Green Paradise']]} ,
            {'id': 'sign_gate', 'x': 13, 'y': 17, 'trigger': 'interact', 'script': [['text', 'ROUTE 2 north - VIRIDIAN FOREST beyond']]} ,
            {'id': 'sign_east', 'x': 22, 'y': 8, 'trigger': 'interact', 'script': [['text', 'ROUTE 22 east - INDIGO PLATEAU (EAST BADGE needed)!']]} ,
        ],
        scripts={
            'old_man': [
                ['if_flag', 'pokedex_received',
                 [['text', 'Ah, {player}! The north path is open! ROUTE 2 and VIRIDIAN FOREST await!'], ['set_flag', 'old_man_moved'], ['move_npc', 'old_man', 10, 1, 'W'],
                  ['if_not_flag', 'got_hm05', [['give_item', 'hm05', 1], ['set_flag', 'got_hm05'], ['text', 'AIDE: Take HM05 FLASH - it lights up dark caves!']], []]],
                 [['text', 'Hold it there, kid! You can\'t go north until you help OAK! Deliver his PARCEL from the MART, get your FAKEDEX!']]],
            ],
            'gym_door': [
                ['if_flag', 'blaine_defeated',
                 [['warp', 'viridian_gym_lobby', 5, 7, 'S']],
                 [['text', 'The GYM door is locked... A sign reads: "VIRIDIAN GYM - closed until 7 BADGES are earned!"']]],
            ],
        }))

    # ---------------- viridian_mart 10x9 ----------------
    g = G(10, 9, '.')
    border(g, 'W', 'NESW')
    g.set(4, 8, 'm'); g.set(5, 8, 'm')
    g.rect(2, 2, 6, 1, 'K')   # counter
    g.set(1, 1, 'S'); g.set(8, 1, 'S')
    g.set(1, 4, 'S'); g.set(8, 4, 'S')
    write(M('viridian_mart', 'FAKEMON MART', 'interior', legend(INT),
        g.rows(),
        warps=[{'x': 4, 'y': 8, 'to': 'viridian_city', 'x2': 5, 'y2': 9, 'dir': 'N'},
               {'x': 5, 'y': 8, 'to': 'viridian_city', 'x2': 5, 'y2': 9, 'dir': 'N'}],
        npcs=[{'id': 'clerk', 'sprite': 'mart_clerk', 'x': 4, 'y': 1, 'dir': 'S', 'type': 'static',
               'script': 'clerk'}],
        events=[],
        scripts={
            'clerk': [
                ['if_flag', 'has_parcel',
                 [['text', '{mart:greeting}'], ['mart', ['potion', 'poke_ball', 'antidote', 'parlyz_heal', 'burn_heal']]],
                 [['text', 'Hey! You can\'t just waltz in! ...Oh, you\'re {player}! OAK sent me a PARCEL for you!'],
                  ['give_item', 'oaks_parcel', 1], ['set_flag', 'has_parcel'],
                  ['text', 'Deliver it to OAK at his LAB in PALLET TOWN! And here, take this!'],
                  ['mart', ['potion', 'poke_ball', 'antidote', 'parlyz_heal', 'burn_heal']]]],
            ],
        }))

    # ---------------- viridian_center 10x9 ----------------
    g = G(10, 9, ',')
    border(g, 'W', 'NESW')
    g.set(4, 8, 'm'); g.set(5, 8, 'm')
    g.rect(2, 2, 6, 1, 'K')
    g.set(1, 1, 'P'); g.set(8, 1, 'P')
    write(M('viridian_center', 'FAKEMON CENTER', 'interior', legend(INT),
        g.rows(),
        warps=[{'x': 4, 'y': 8, 'to': 'viridian_city', 'x2': 18, 'y2': 9, 'dir': 'N'},
               {'x': 5, 'y': 8, 'to': 'viridian_city', 'x2': 18, 'y2': 9, 'dir': 'N'}],
        npcs=[{'id': 'nurse', 'sprite': 'nurse', 'x': 4, 'y': 1, 'dir': 'S', 'type': 'static',
               'script': [['text', '{center:greeting}'], ['heal'], ['sound', 'heal'], ['text', '{center:healed}']]},
              {'id': 'pc_user', 'sprite': 'youngster', 'x': 1, 'y': 2, 'dir': 'E', 'type': 'static',
               'script': [['text', 'It\'s the FAKEMON STORAGE SYSTEM!'], ['pc']]}],
        events=[]))

    # ---------------- viridian_house / house2 10x9 ----------------
    for mid, to, tx, ty, npc in [('viridian_house', 'viridian_city', 5, 17, ('woman', 'lass', 'A little bird told me... FAKEMON hide items in odd places. Try the ITEMFINDER!')),
                                 ('viridian_house2', 'viridian_city', 18, 17, ('scientist', 'psychic', 'TM28 DIG can be found... somewhere in CERULEAN!'))]:
        g = G(10, 9, '.')
        border(g, 'W', 'NESW')
        g.set(4, 8, 'm')
        g.rect(1, 1, 3, 2, 'E'); g.set(7, 1, 'V'); g.rect(2, 4, 6, 2, 'T'); g.set(8, 5, 'L')
        write(M(mid, 'VIRIDIAN HOUSE', 'interior', legend(INT),
            g.rows(),
            warps=[{'x': 4, 'y': 8, 'to': to, 'x2': tx, 'y2': ty, 'dir': 'N'}],
            npcs=[{'id': npc[0], 'sprite': npc[1], 'x': 6, 'y': 3, 'dir': 'W',
                   'script': [['text', npc[2]]]}],
            events=[]))

    # ---------------- viridian_gym_lobby 12x9 (north door -> viridian_gym) ----------------
    g = G(12, 9, ',')
    border(g, 'W', 'NESW')
    g.set(5, 8, 'c'); g.set(6, 8, 'c')
    g.set(5, 0, 'c'); g.set(6, 0, 'c')   # north door to the real gym (walkable carpet)
    g.rect(1, 2, 4, 1, 'K')
    g.set(1, 1, 'S'); g.set(10, 1, 'S')
    write(M('viridian_gym_lobby', 'VIRIDIAN GYM', 'interior', legend(INT),
        g.rows(),
        warps=[{'x': 5, 'y': 8, 'to': 'viridian_city', 'x2': 11, 'y2': 8, 'dir': 'N'},
               {'x': 6, 'y': 8, 'to': 'viridian_city', 'x2': 12, 'y2': 8, 'dir': 'N'},
               {'x': 5, 'y': 0, 'to': 'viridian_gym', 'x2': 6, 'y2': 8, 'dir': 'S'},
               {'x': 6, 'y': 0, 'to': 'viridian_gym', 'x2': 7, 'y2': 8, 'dir': 'S'}],
        npcs=[{'id': 'guide', 'sprite': 'gym_guide', 'x': 7, 'y': 1, 'dir': 'S', 'type': 'static',
               'script': [['text', 'GYM GUIDE: GIOVANNI waits through the north door! Earn 7 BADGES to enter!']]}],
        events=[]))

    # ---------------- ROUTE 2 12x24 ----------------
    g = G(12, 24)
    border(g, 't')
    g.hline(5, 5, 0, 'p')     # north -> Pewter
    g.hline(5, 5, 23, 'p')    # south -> Viridian
    g.vline(5, 0, 23, 'p')
    for (x, y) in [(1,3),(2,4),(3,5),(8,3),(9,4),(10,6),(1,8),(2,9),(3,10),(8,8),(9,9),(10,11),(1,14),(2,15),(3,16),(8,14),(9,15),(10,17),(1,19),(2,20),(8,20),(9,21),(10,22)]:
        g.set(x, y, 'G')
    for (x, y) in [(4,2),(7,5),(4,12),(7,18),(3,21)]:
        g.set(x, y, 'f')
    g.vline(0, 10, 13, 'p')   # forest gate: warp tiles must be on walkable path (signs are solid), with a walkable approach
    g.set(1, 10, 'n'); g.set(1, 13, 'n')   # forest gate signs
    write(M('route2', 'ROUTE 2', 'overworld', legend(OW),
        g.rows(),
        warps=[
            {'x': 0, 'y': 10, 'to': 'viridian_forest', 'x2': 8, 'y2': 16, 'dir': 'S'},
            {'x': 0, 'y': 13, 'to': 'viridian_forest', 'x2': 8, 'y2': 1, 'dir': 'N'},
        ],
        encounters={'grass': {'rate': 25, 'slots': [
            {'species': 10, 'level': 3, 'weight': 20}, {'species': 13, 'level': 3, 'weight': 20},
            {'species': 16, 'level': 4, 'weight': 10}, {'species': 19, 'level': 4, 'weight': 10},
            {'species': 10, 'level': 5, 'weight': 10}, {'species': 13, 'level': 5, 'weight': 10},
            {'species': 25, 'level': 3, 'weight': 5}, {'species': 16, 'level': 5, 'weight': 5},
            {'species': 19, 'level': 5, 'weight': 5}, {'species': 10, 'level': 6, 'weight': 5}]}},
        hidden=[{'x': 3, 'y': 18, 'item': 'hp_up', 'count': 1, 'flag': 'route2_h_hpup'}],
        events=[
            {'id': 'sign_forest_s', 'x': 1, 'y': 10, 'trigger': 'interact', 'script': [['text', 'VIRIDIAN FOREST - beware of bug FAKEMON!']]} ,
            {'id': 'sign_forest_n', 'x': 1, 'y': 13, 'trigger': 'interact', 'script': [['text', 'VIRIDIAN FOREST north exit']]} ,
        ]))

    # ---------------- VIRIDIAN FOREST 18x18 ----------------
    g = G(18, 18)
    border(g, 't')
    # winding path
    g.hline(8, 9, 17, 'p'); g.hline(8, 9, 0, 'p')
    g.vline(8, 12, 17, 'p'); g.vline(9, 0, 5, 'p')
    g.hline(2, 9, 12, 'p'); g.hline(9, 15, 5, 'p')
    g.vline(2, 6, 12, 'p'); g.vline(15, 5, 12, 'p')
    g.hline(2, 8, 6, 'p')
    for (x, y) in [(1,2),(4,3),(6,2),(12,2),(15,3),(1,8),(3,9),(5,10),(11,8),(13,9),(16,10),(4,14),(6,15),(12,14),(14,16),(2,16),(10,3),(7,7),(11,12)]:
        g.set(x, y, 'G')
    g.set(5, 8, 'k'); g.set(13, 13, 'k')  # potion balls
    write(M('viridian_forest', 'VIRIDIAN FOREST', 'overworld', legend(OW),
        g.rows(),
        warps=[
            {'x': 8, 'y': 17, 'to': 'route2', 'x2': 1, 'y2': 10, 'dir': 'E'},
            {'x': 8, 'y': 0, 'to': 'route2', 'x2': 1, 'y2': 13, 'dir': 'E'},
        ],
        encounters={'grass': {'rate': 30, 'slots': [
            {'species': 10, 'level': 4, 'weight': 20}, {'species': 13, 'level': 4, 'weight': 20},
            {'species': 11, 'level': 5, 'weight': 10}, {'species': 14, 'level': 5, 'weight': 10},
            {'species': 10, 'level': 6, 'weight': 10}, {'species': 13, 'level': 6, 'weight': 10},
            {'species': 25, 'level': 5, 'weight': 5}, {'species': 10, 'level': 7, 'weight': 5},
            {'species': 13, 'level': 7, 'weight': 5}, {'species': 25, 'level': 3, 'weight': 5}]}},
        items=[{'x': 5, 'y': 8, 'item': 'potion', 'count': 1, 'flag': 'forest_potion1'},
               {'x': 13, 'y': 13, 'item': 'potion', 'count': 1, 'flag': 'forest_potion2'}],
        npcs=[
            {'id': 'bc1', 'sprite': 'bug_catcher', 'x': 4, 'y': 7, 'dir': 'E', 'type': 'sight', 'sight': 3, 'battle': 'bug_catcher_a', 'flag': 'bc1_done',
             'dialog': 'bug_catcher_a'},
            {'id': 'bc2', 'sprite': 'bug_catcher', 'x': 12, 'y': 7, 'dir': 'W', 'type': 'sight', 'sight': 3, 'battle': 'bug_catcher_b', 'flag': 'bc2_done',
             'dialog': 'bug_catcher_b'},
            {'id': 'bc3', 'sprite': 'bug_catcher', 'x': 7, 'y': 14, 'dir': 'N', 'type': 'sight', 'sight': 4, 'battle': 'bug_catcher_c', 'flag': 'bc3_done',
             'dialog': 'bug_catcher_c'},
        ],
        events=[],
        hidden=[{'x': 16, 'y': 2, 'item': 'antidote', 'count': 1, 'flag': 'forest_h_antidote'},
                {'x': 1, 'y': 15, 'item': 'potion', 'count': 1, 'flag': 'forest_h_potion'}]))

if __name__ == '__main__':
    build()
    print('maps A written')
