"""Build data/items.json (Appendix D), data/badges.json (Appendix C.2 with the
doc's HM badge-gate table), data/trainers.json (Appendix B Red trainer parties)
and data/text/en.json (dialogue/menu strings)."""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def W(name, obj):
    p = os.path.join(ROOT, 'data', name)
    json.dump(obj, open(p, 'w'), indent=1)
    print(name, '->', p)

# ---------------- items (Appendix D) ----------------
def item(name, pocket, price=0, sell=None, desc='', **kw):
    d = {'name': name, 'pocket': pocket, 'price': price, 'sell': sell if sell is not None else price // 2, 'desc': desc}
    d.update(kw)
    return d

ITEMS = {
 # D.1 medicine
 'potion': item('Potion', 'items', 300, 150, 'Restores 20 HP.', heal_hp=20, usable_battle=True, usable_field=True),
 'super_potion': item('Super Potion', 'items', 700, 350, 'Restores 50 HP.', heal_hp=50, usable_battle=True, usable_field=True),
 'hyper_potion': item('Hyper Potion', 'items', 1500, 750, 'Restores 200 HP.', heal_hp=200, usable_battle=True, usable_field=True),
 'max_potion': item('Max Potion', 'items', 2500, 1250, 'Restores all HP.', heal_hp='full', usable_battle=True, usable_field=True),
 'full_restore': item('Full Restore', 'items', 3000, 1500, 'Restores all HP and cures status.', heal_hp='full', heal_status=True, usable_battle=True, usable_field=True),
 'fresh_water': item('Fresh Water', 'items', 200, 100, 'Restores 50 HP.', heal_hp=50, usable_battle=True, usable_field=True),
 'soda_pop': item('Soda Pop', 'items', 300, 150, 'Restores 60 HP.', heal_hp=60, usable_battle=True, usable_field=True),
 'lemonade': item('Lemonade', 'items', 350, 175, 'Restores 80 HP.', heal_hp=80, usable_battle=True, usable_field=True),
 'ether': item('Ether', 'items', 0, 0, 'Restores 10 PP to one move.', pp=10, usable_field=True),
 'max_ether': item('Max Ether', 'items', 0, 0, 'Restores all PP to one move.', pp='full', usable_field=True),
 'elixer': item('Elixer', 'items', 0, 0, 'Restores 10 PP to all moves.', pp=10, pp_all=True, usable_field=True),
 'max_elixer': item('Max Elixer', 'items', 0, 0, 'Restores all PP to all moves.', pp='full', pp_all=True, usable_field=True),
 'revive': item('Revive', 'items', 1500, 750, 'Revives with half HP.', revive=0.5, usable_field=True),
 'max_revive': item('Max Revive', 'items', 0, 2000, 'Revives with full HP.', revive=1.0, usable_field=True),
 'antidote': item('Antidote', 'items', 100, 50, 'Cures poison.', cure='psn', usable_field=True),
 'burn_heal': item('Burn Heal', 'items', 250, 125, 'Cures burn.', cure='brn', usable_field=True),
 'ice_heal': item('Ice Heal', 'items', 250, 125, 'Cures freeze.', cure='frz', usable_field=True),
 'awakening': item('Awakening', 'items', 200, 100, 'Cures sleep.', cure='slp', usable_field=True),
 'parlyz_heal': item('Parlyz Heal', 'items', 200, 100, 'Cures paralysis.', cure='par', usable_field=True),
 'full_heal': item('Full Heal', 'items', 600, 300, 'Cures any status.', heal_status=True, usable_field=True),
 'hp_up': item('HP Up', 'items', 9800, 4900, 'Raises HP EVs.', vitamin='hp', usable_field=True),
 'protein': item('Protein', 'items', 9800, 4900, 'Raises Attack EVs.', vitamin='atk', usable_field=True),
 'iron': item('Iron', 'items', 9800, 4900, 'Raises Defense EVs.', vitamin='def', usable_field=True),
 'carbos': item('Carbos', 'items', 9800, 4900, 'Raises Speed EVs.', vitamin='spe', usable_field=True),
 'calcium': item('Calcium', 'items', 9800, 4900, 'Raises Special EVs.', vitamin='spa', usable_field=True),
 'rare_candy': item('Rare Candy', 'items', 0, 2400, 'Raises level by 1.', rare_candy=True, usable_field=True),
 'pp_up': item('PP Up', 'items', 0, 0, 'Raises a move\'s max PP.', pp_up=True, usable_field=True),
 # D.2 balls
 'poke_ball': item('Fake Ball', 'balls', 200, 100, 'A ball for catching wild Fakemon.', ball=1.0, usable_battle=True),
 'great_ball': item('Great Ball', 'balls', 600, 300, 'A better ball.', ball=1.5, usable_battle=True),
 'ultra_ball': item('Ultra Ball', 'balls', 1200, 600, 'An even better ball.', ball=2.0, usable_battle=True),
 'safari_ball': item('Safari Ball', 'balls', 0, 0, 'A ball for the Safari Zone.', ball=1.5, usable_battle=True),
 'master_ball': item('Master Ball', 'balls', 0, 10, 'Never fails.', ball=255, usable_battle=True),
 # D.3 battle items
 'x_accuracy': item('X Accuracy', 'items', 950, 475, 'Moves always hit this turn.', battle_acc=True, usable_battle=True),
 'guard_spec': item('Guard Spec.', 'items', 700, 350, 'Blocks stat drops.', battle_guard=True, usable_battle=True),
 'dire_hit': item('Dire Hit', 'items', 650, 325, 'Raises crit ratio.', battle_crit=True, usable_battle=True),
 'x_attack': item('X Attack', 'items', 500, 250, 'Raises Attack 1 stage.', battle_stat={'atk':1}, usable_battle=True),
 'x_defend': item('X Defend', 'items', 550, 275, 'Raises Defense 1 stage.', battle_stat={'def':1}, usable_battle=True),
 'x_speed': item('X Speed', 'items', 350, 175, 'Raises Speed 1 stage.', battle_stat={'spe':1}, usable_battle=True),
 'x_special': item('X Special', 'items', 350, 175, 'Raises Special 1 stage.', battle_stat={'spa':1,'spd':1}, usable_battle=True),
 # D.4 general
 'repel': item('Repel', 'items', 350, 175, 'Repels weak wild Fakemon for 100 steps.', repel=100),
 'super_repel': item('Super Repel', 'items', 500, 250, 'Repels for 200 steps.', repel=200),
 'max_repel': item('Max Repel', 'items', 700, 350, 'Repels for 250 steps.', repel=250),
 'escape_rope': item('Escape Rope', 'items', 550, 275, 'Warps to the last Center used.', escape_rope=True, usable_field=True),
 'nugget': item('Nugget', 'items', 0, 5000, 'Sell for a high price.'),
 'poke_doll': item('Fake Doll', 'items', 1000, 500, 'Flee from any wild battle.', flee=True, usable_battle=True),
 'moon_stone': item('Moon Stone', 'items', 0, 10, 'Evolves certain Fakemon.', stone='moonstone', usable_field=True),
 'fire_stone': item('Fire Stone', 'items', 2100, 1050, 'Evolves certain Fakemon.', stone='firestone', usable_field=True),
 'thunderstone': item('Thunderstone', 'items', 2100, 1050, 'Evolves certain Fakemon.', stone='thunderstone', usable_field=True),
 'water_stone': item('Water Stone', 'items', 2100, 1050, 'Evolves certain Fakemon.', stone='waterstone', usable_field=True),
 'leaf_stone': item('Leaf Stone', 'items', 2100, 1050, 'Evolves certain Fakemon.', stone='leafstone', usable_field=True),
 'exp_all': item('Exp. All', 'items', 0, 10, 'Shares EXP with the party.', exp_all=True),
 # D.5 key items
 'bicycle': item('Bicycle', 'key', 0, 0, 'Travel fast; access Cycling Road.', bicycle=True),
 'bike_voucher': item('Bike Voucher', 'key', 0, 0, 'Trade for a Bicycle.'),
 'card_key': item('Card Key', 'key', 0, 0, 'Opens Silph Co. gates.'),
 'coin_case': item('Coin Case', 'key', 0, 0, 'Holds Game Corner coins.'),
 'gold_teeth': item('Gold Teeth', 'key', 0, 0, 'Return to the Safari Zone warden.'),
 'itemfinder': item('Itemfinder', 'key', 0, 0, 'Detects hidden items.', itemfinder=True, usable_field=True),
 'lift_key': item('Lift Key', 'key', 0, 0, 'Opens Rocket Hideout gates.'),
 'oaks_parcel': item("Oak's Parcel", 'key', 0, 0, 'Deliver to Professor Oak.'),
 'poke_flute': item('Fake Flute', 'key', 0, 0, 'Wakes sleeping Fakemon.', flute=True, usable_field=True),
 'ss_ticket': item('S.S. Ticket', 'key', 0, 0, 'Board the S.S. Anne.'),
 'secret_key': item('Secret Key', 'key', 0, 0, 'Opens the Cinnabar Gym.'),
 'silph_scope': item('Silph Scope', 'key', 0, 0, 'Reveals ghosts.'),
 'town_map': item('Town Map', 'key', 0, 0, 'Map of the Kanto region.', usable_field=True),
 'old_rod': item('Old Rod', 'key', 0, 0, 'Fish for Magikarp.', rod='old', usable_field=True),
 'good_rod': item('Good Rod', 'key', 0, 0, 'Fish for better Fakemon.', rod='good', usable_field=True),
 'super_rod': item('Super Rod', 'key', 0, 0, 'Fish for the best Fakemon.', rod='super', usable_field=True),
 'dome_fossil': item('Dome Fossil', 'key', 0, 0, 'Revives Kabuto.'),
 'helix_fossil': item('Helix Fossil', 'key', 0, 0, 'Revives Omanyte.'),
 'old_amber': item('Old Amber', 'key', 0, 0, 'Revives Aerodactyl.'),
}
# D.6 TM/HM machines (reconstructed in the spec)
TM_MOVES = {
 'TM01':'Mega Punch','TM02':'Razor Wind','TM03':'Swords Dance','TM04':'Whirlwind','TM05':'Mega Kick',
 'TM06':'Toxic','TM07':'Horn Drill','TM08':'Body Slam','TM09':'Take Down','TM10':'Double-Edge',
 'TM11':'BubbleBeam','TM12':'Water Gun','TM13':'Ice Beam','TM14':'Blizzard','TM15':'Hyper Beam',
 'TM16':'Pay Day','TM17':'Submission','TM18':'Counter','TM19':'Seismic Toss','TM20':'Rage',
 'TM21':'Mega Drain','TM22':'SolarBeam','TM23':'Dragon Rage','TM24':'Thunderbolt','TM25':'Thunder',
 'TM26':'Earthquake','TM27':'Fissure','TM28':'Dig','TM29':'Psychic','TM30':'Teleport',
 'TM31':'Mimic','TM32':'Double Team','TM33':'Reflect','TM34':'Bide','TM35':'Metronome',
 'TM36':'Selfdestruct','TM37':'Egg Bomb','TM38':'Fire Blast','TM39':'Swift','TM40':'Skull Bash',
 'TM41':'Softboiled','TM42':'Dream Eater','TM43':'Sky Attack','TM44':'Rest','TM45':'Thunder Wave',
 'TM46':'Psywave','TM47':'Explosion','TM48':'Rock Slide','TM49':'Tri Attack','TM50':'Substitute',
 'HM01':'Cut','HM02':'Fly','HM03':'Surf','HM04':'Strength','HM05':'Flash',
}
for tm, mv in TM_MOVES.items():
    ITEMS[tm.lower()] = item(tm + ' ' + mv, 'tms', 0 if tm.startswith('HM') else 0,
                             10 if tm.startswith('TM') else 0,
                             f'Teaches {mv}.', tm=tm, move=mv,
                             hm=tm.startswith('HM'), usable_field=tm.startswith('HM'))
W('items.json', ITEMS)

# ---------------- badges (Appendix C.2; HM gates per the doc's own table) ----------------
BADGES = [
 {'id':'boulder','name':'Boulder Badge','leader':'Brock','gym':'Pewter Gym','type':'Rock','stat_boost':'atk','obedience':None,'hm':'HM05'},
 {'id':'cascade','name':'Cascade Badge','leader':'Misty','gym':'Cerulean Gym','type':'Water','stat_boost':None,'obedience':30,'hm':'HM01'},
 {'id':'thunder','name':'Thunder Badge','leader':'Lt. Surge','gym':'Vermilion Gym','type':'Electric','stat_boost':'def','obedience':None,'hm':'HM02'},
 {'id':'rainbow','name':'Rainbow Badge','leader':'Erika','gym':'Celadon Gym','type':'Grass','stat_boost':None,'obedience':50,'hm':'HM04'},
 {'id':'soul','name':'Soul Badge','leader':'Koga','gym':'Fuchsia Gym','type':'Poison','stat_boost':'spe','obedience':None,'hm':'HM03'},
 {'id':'marsh','name':'Marsh Badge','leader':'Sabrina','gym':'Saffron Gym','type':'Psychic','stat_boost':None,'obedience':70,'hm':None},
 {'id':'volcano','name':'Volcano Badge','leader':'Blaine','gym':'Cinnabar Gym','type':'Fire','stat_boost':'spa','obedience':None,'hm':None},
 {'id':'earth','name':'Earth Badge','leader':'Giovanni','gym':'Viridian Gym','type':'Ground','stat_boost':None,'obedience':101,'hm':None},
]
W('badges.json', BADGES)

# ---------------- trainers (Appendix B, Red parties) ----------------
def mon(dex, level, moves):
    return {'species': dex, 'level': level, 'moves': moves}

TRAINERS = {
 'rival1_charmander': {'name':'RIVAL','cls':'Rival','sprite':'rival','ai':'smart','prize':175,
   'party':[mon(4,5,['Scratch','Growl'])],
   'intro':'RIVAL: Yo! {player}! Let\'s battle!','win':'RIVAL: What!?','lose':'RIVAL: Yeah! Am I great or what?'},
 'rival1_squirtle': {'name':'RIVAL','cls':'Rival','sprite':'rival','ai':'smart','prize':175,
   'party':[mon(7,5,['Tackle','Tail Whip'])],
   'intro':'RIVAL: Yo! {player}! Let\'s battle!','win':'RIVAL: What!?','lose':'RIVAL: Yeah! Am I great or what?'},
 'rival1_bulbasaur': {'name':'RIVAL','cls':'Rival','sprite':'rival','ai':'smart','prize':175,
   'party':[mon(1,5,['Tackle','Growl'])],
   'intro':'RIVAL: Yo! {player}! Let\'s battle!','win':'RIVAL: What!?','lose':'RIVAL: Yeah! Am I great or what?'},
 'bug_catcher_a': {'name':'BUG CATCHER','cls':'Bug Catcher','sprite':'bug_catcher','ai':'basic','prize':60,
   'party':[mon(13,6,['Poison Sting','String Shot']), mon(10,6,['Tackle','String Shot'])],
   'intro':'Yo! You have Fakemon! Come on!','win':'Hmm, that was fun.','lose':'Oh no! My bugs!'},
 'bug_catcher_b': {'name':'BUG CATCHER','cls':'Bug Catcher','sprite':'bug_catcher','ai':'basic','prize':70,
   'party':[mon(13,7,['Poison Sting','String Shot']), mon(14,7,['Harden']), mon(13,7,['Poison Sting','String Shot'])],
   'intro':'I just caught these! Let\'s go!','win':'My bugs lost...','lose':'I win! Yay!'},
 'bug_catcher_c': {'name':'BUG CATCHER','cls':'Bug Catcher','sprite':'bug_catcher','ai':'basic','prize':90,
   'party':[mon(13,9,['Poison Sting','String Shot'])],
   'intro':'Fakemon in the forest are mine!','win':'That wasn\'t fair!','lose':'Take that!'},
 'jr_trainer_a': {'name':'JR. TRAINER','cls':'Jr. Trainer','sprite':'youngster','ai':'basic','prize':220,
   'party':[mon(50,11,['Scratch']), mon(27,11,['Scratch','Sand-Attack'])],
   'intro':'Stop right there, kid!','win':'You\'re good!','lose':'Don\'t mess with me!'},
 'brock': {'name':'BROCK','cls':'Gym Leader','sprite':'gym_brock','ai':'elite','prize':1386,'gym':'pewter','badge':'boulder',
   'party':[mon(74,12,['Tackle','Defense Curl']), mon(95,14,['Tackle','Screech','Bide'])],
   'intro':'I\'m BROCK! I\'m the PEWTER GYM LEADER! I believe in rock-solid defense!','win':'I took you for granted...','lose':'You\'re Champion material!'},
 'rocket_j': {'name':'ROCKET','cls':'Team Rocket','sprite':'rocker','ai':'basic','prize':480,
   'party':[mon(20,16,['Tackle','Tail Whip','Quick Attack','Hyper Fang'])],
   'intro':'Stop! This is a holdup!','win':'Oww! Beaten!','lose':'Ha! You\'re nothing!'},
 'rocket_k': {'name':'ROCKET','cls':'Team Rocket','sprite':'rocker','ai':'basic','prize':390,
   'party':[mon(19,13,['Tackle','Tail Whip','Quick Attack']), mon(41,13,['Leech Life','Supersonic'])],
   'intro':'The Fossil? Hand it over!','win':'Fine, keep it!','lose':'Team Rocket blasts off again!'},
 'misty': {'name':'MISTY','cls':'Gym Leader','sprite':'gym_misty','ai':'elite','prize':2079,'gym':'cerulean','badge':'cascade',
   'party':[mon(120,18,['Tackle','Water Gun']), mon(121,21,['Tackle','Water Gun','BubbleBeam'])],
   'intro':'Hi! I\'m MISTY of CERULEAN GYM! Water-type Fakemon are my specialty!','win':'You\'re too much!','lose':'You earned the CASCADE BADGE!'},
 'rival3': {'name':'RIVAL','cls':'Rival','sprite':'rival','ai':'elite','prize':1300,
   'party':[mon(17,18,['Gust','Sand-Attack','Quick Attack']), mon(20,16,['Tackle','Tail Whip','Quick Attack','Hyper Fang']),
            mon(63,20,['Teleport','Confusion','Disable']), mon(5,22,['Scratch','Growl','Ember','Leer'])],
   'intro':'RIVAL: {player}! Grr! You picked a good one!','win':'RIVAL: Argh!','lose':'RIVAL: Hmph! I\'ll get you next time!'},
 'route3_bugcatcher': {'name':'BUG CATCHER','cls':'Bug Catcher','sprite':'bug_catcher','ai':'basic','prize':90,
   'party':[mon(10,9,['Tackle','String Shot']), mon(13,9,['Poison Sting','String Shot']), mon(10,9,['Tackle','String Shot'])],
   'intro':'My bugs are tough!','win':'Beaten by bugs...','lose':'My bugs win!'},
 'route3_youngster': {'name':'YOUNGSTER','cls':'Youngster','sprite':'youngster','ai':'basic','prize':330,
   'party':[mon(16,11,['Gust','Sand-Attack']), mon(19,11,['Tackle','Tail Whip','Quick Attack']), mon(27,11,['Scratch','Sand-Attack'])],
   'intro':'This tunnel is mine!','win':'Diglett would have won!','lose':'Haha! Take that!'},
 'route3_lass': {'name':'LASS','cls':'Lass','sprite':'lass','ai':'basic','prize':240,
   'party':[mon(39,12,['Sing','Pound']), mon(16,12,['Gust','Quick Attack'])],
   'intro':"I'm on my way to MT. MOON!",'win':"I'll train more!",'lose':"You're strong!"},
 'route4_lass': {'name':'LASS','cls':'Lass','sprite':'lass','ai':'basic','prize':420,
   'party':[mon(16,14,['Gust','Sand-Attack','Quick Attack']), mon(29,14,['Tackle','Scratch','Poison Sting'])],
   'intro':"You're going to CERULEAN? Me too!",'win':"I'll get stronger!",'lose':"Wow! So strong!"},
 'route5_lass': {'name':'LASS','cls':'Lass','sprite':'lass','ai':'basic','prize':480,
   'party':[mon(43,15,['Absorb','Poison Sting']), mon(16,15,['Gust','Sand-Attack']), mon(52,16,['Scratch','Bite'])],
   'intro':'The UNDERGROUND PATH leads to VERMILION CITY!','win':"I'll train more!",'lose':"You're strong!"},
 'route6_youngster': {'name':'YOUNGSTER','cls':'Youngster','sprite':'youngster','ai':'basic','prize':480,
   'party':[mon(16,15,['Gust','Quick Attack']), mon(19,15,['Tackle','Tail Whip']), mon(54,16,['Scratch','Water Gun'])],
   'intro':'My team is charged up!','win':'Shocking loss...','lose':'Watt a win!'},
 'route6_lass': {'name':'LASS','cls':'Lass','sprite':'lass','ai':'basic','prize':480,
   'party':[mon(52,16,['Scratch','Bite']), mon(56,16,['Scratch','Leer'])],
   'intro':"VERMILION is just south!",'win':"I'll get stronger!",'lose':"Too strong!"},
 'vermilion_gym_trainer': {'name':'YOUNGSTER','cls':'Youngster','sprite':'youngster','ai':'basic','prize':630,
   'party':[mon(81,21,['Thunder Shock','Screech']), mon(100,21,['Quick Attack','Thunder Wave'])],
   'intro':'The TRASH CANS hide the way!','win':'Zapped...','lose':'You win!'},
 'surge': {'name':'LT. SURGE','cls':'Gym Leader','sprite':'gym_surge','ai':'elite','prize':2574,'gym':'vermilion','badge':'thunder',
   'party':[mon(25,18,['Thunder Shock','Growl','Quick Attack']), mon(100,21,['Thunder Wave','Quick Attack']), mon(82,24,['Thunderbolt','Supersonic','Screech'])],
   'intro':'I\'m LT. SURGE of VERMILION GYM! Electric types never lose!','win':'You\'re one shocking trainer!','lose':'You earned the THUNDER BADGE!'},
 'ss_anne_sailor': {'name':'SAILOR','cls':'Sailor','sprite':'fisher','ai':'basic','prize':630,
   'party':[mon(90,21,['Tackle','Withdraw']), mon(72,21,['Supersonic','Water Gun'])],
   'intro':'Nothing beats a battle at sea!','win':'Sunk!','lose':'You\'re a landlubber... no, a winner!'},
 'ss_anne_youngster': {'name':'YOUNGSTER','cls':'Youngster','sprite':'youngster','ai':'basic','prize':570,
   'party':[mon(16,19,['Gust','Quick Attack']), mon(20,21,['Tackle','Quick Attack','Hyper Fang'])],
   'intro':'I snuck aboard for a battle!','win':'Blasted!','lose':'Nice boarding!'},
 'route11_youngster_a': {'name':'YOUNGSTER','cls':'Youngster','sprite':'youngster','ai':'basic','prize':480,
   'party':[mon(23,16,['Wrap','Poison Sting']), mon(27,16,['Scratch','Sand-Attack'])],
   'intro':'ROUTE 11 is my turf!','win':'Taken down!','lose':'You win!'},
 'route11_youngster_b': {'name':'YOUNGSTER','cls':'Youngster','sprite':'youngster','ai':'basic','prize':480,
   'party':[mon(21,16,['Peck','Sand-Attack']), mon(16,16,['Gust','Quick Attack'])],
   'intro':'Catching SPEAROW here is easy!','win':'Fallen!','lose':'Too strong!'},
 'route12_youngster': {'name':'YOUNGSTER','cls':'Youngster','sprite':'youngster','ai':'basic','prize':840,
   'party':[mon(16,28,['Gust','Quick Attack']), mon(48,28,['Supersonic','Leech Life']), mon(43,29,['Absorb','Poison Sting'])],
   'intro':'LAVENDER TOWN is just south!','win':'Beaten!','lose':'You win!'},
 'route12_fisher': {'name':'FISHER','cls':'Fisherman','sprite':'fisher','ai':'basic','prize':900,
   'party':[mon(72,30,['Supersonic','Water Gun']), mon(90,30,['Tackle','Withdraw'])],
   'intro':'I fish in the sea south of LAVENDER! ...not really. Battle!','win':'Hauled in!','lose':'You\'re the catch!'},
 'tower_channeler_a': {'name':'CHANNELER','cls':'Channeler','sprite':'psychic','ai':'basic','prize':660,
   'party':[mon(92,22,['Lick','Hypnosis','Confuse Ray'])],
   'intro':'...eee...eee...','win':'The spirits thank you...','lose':'...boo...!'},
 'tower_channeler_b': {'name':'CHANNELER','cls':'Channeler','sprite':'psychic','ai':'basic','prize':690,
   'party':[mon(92,23,['Lick','Hypnosis']), mon(93,24,['Lick','Confuse Ray','Night Shade'])],
   'intro':'I see... the other side...','win':'Released from the tower...','lose':'Taken by the tower...'},
 'tower_channeler_c': {'name':'CHANNELER','cls':'Channeler','sprite':'psychic','ai':'basic','prize':750,
   'party':[mon(93,25,['Hypnosis','Dream Eater','Night Shade'])],
   'intro':'Rest here, child...','win':'The spirits are calm.','lose':'The spirits are angry!'},
 'rival4': {'name':'RIVAL','cls':'Rival','sprite':'rival','ai':'elite','prize':1680,
   'party':[mon(17,25,['Gust','Sand-Attack','Quick Attack']), mon(20,24,['Tackle','Tail Whip','Quick Attack','Hyper Fang']),
            mon(63,26,['Teleport','Confusion','Disable']), mon(5,28,['Scratch','Growl','Ember','Leer'])],
   'intro':'RIVAL: {player}! I trained hard! Let\'s see how strong you are now!','win':'RIVAL: Argh! Not again!','lose':'RIVAL: Yeah! I\'m still the best!'},
}
W('trainers.json', TRAINERS)

# ---------------- text (en) ----------------
TEXT = {
 'title': {'press_start': 'PRESS START', 'new_game': 'NEW GAME', 'continue': 'CONTINUE', 'version': 'FAKEMON ROUGE v1.0'},
 'intro': {
   'oak_welcome': 'OAK: Hello there! Welcome to the world of FAKEMON! My name is OAK! People call me the FAKEMON PROF!',
   'oak_fighters': 'OAK: This world is inhabited by creatures called FAKEMON! For some people, FAKEMON are pets. Others use them for fights. Myself... I study FAKEMON as a profession.',
   'oak_lab': 'OAK: {player}! Your very own FAKEMON legend is about to unfold! A world of dreams and adventures with FAKEMON awaits! Let\'s go!',
   'rival_intro': 'RIVAL: Grampa! I\'m fed up with waiting!',
   'oak_choose': 'OAK: Oh! {rival}! You want one too? Fine! Choose, {player}!',
   'got_mon': 'OAK: {player} got {mon}!',
   'rival_picks': 'RIVAL: I\'ll take this one, then! {mon}, I choose you!',
   'rival_challenge': 'RIVAL: Wait, {player}! Let\'s check out our FAKEMON! Come on, I\'ll take you on!',
   'after_rival': 'OAK: {player}! Raise your young FAKEMON by making it battle! It will grow strong!',
   'rival_wait': 'RIVAL: Heh! You don\'t even have a FAKEMON yet! Pick one from the table first!',
 },
 'menus': {'pokedex':'FAKEDEX','pokemon':'FAKEMON','bag':'BAG','player':'{player}','save':'SAVE','option':'OPTION','exit':'EXIT'},
 'mart': {'greeting':'Welcome! May I help you?','buy':'Buy','sell':'Sell','quit':'Quit','thanks':'Thanks for shopping!','no_money':'You don\'t have enough money.','bag_full':'Your BAG is full.','sold':'Sold {item} for ¥{money}!'},
 'center': {'greeting':'Welcome to our FAKEMON CENTER!','heal':'We\'ll restore your FAKEMON to full health!','healed':'There we go! Your FAKEMON are all healed!','pc':'Access the PC?','bye':'See you again!'},
 'battle': {'wild_appeared':'Wild {mon} appeared!','go':'Go! {mon}!','trainer_wants':'{trainer} wants to battle!','sent_out':'{trainer} sent out {mon}!','i_choose':'{trainer} sent out {mon}! Go! {mon}!','fight':'FIGHT','bag':'BAG','pokemon':'FAKEMON','run':'RUN','what':'What will {mon} do?','used':'{mon} used {move}!','missed':'But it missed!','critical':'A critical hit!','super':'It\'s super effective!','notvery':'It\'s not very effective...','no_effect':'It doesn\'t affect {mon}...','fainted':'{mon} fainted!','win_money':'{player} got ¥{money} for winning!','got_exp':'{mon} got {exp} EXP. Points!','level_up':'{mon} grew to level {level}!','learned':'{mon} learned {move}!','learn_forgot':'{mon} forgot {old} and learned {move}!','no_learn':'{mon} did not learn {move}.','fled':'Got away safely!','cant_flee':'Can\'t escape!','already_out':'{mon} is already in battle!','no_pp':'No PP left for this move!','but_failed':'But it failed!','confused':'{mon} is confused!','hurt_itself':'It hurt itself in its confusion!','paralyzed':'{mon} is paralyzed! It can\'t move!','asleep':'{mon} is fast asleep!','frozen':'{mon} is frozen solid!','burned':'{mon} was burned!','poisoned':'{mon} was poisoned!','badly_poisoned':'{mon} was badly poisoned!','thawed':'{mon} thawed out!','woke_up':'{mon} woke up!','cant_move':'{mon} can\'t move!','recoil':'{mon} is hit with recoil!','drained':'{mon}\'s health is sapped!','seeded':'{mon} was seeded!','leech_seed':'LEECH SEED saps {mon}!','recharge':'{mon} must recharge!','start_sleep':'{mon} began to sleep!','rested':'{mon} slept and became healthy!','bind':'{mon} is squeezed by {move}!','flinch':'{mon} flinched!','confused_itself':'It confused itself!','cant_escape':'You can\'t run from a trainer battle!','threw_ball':'{player} threw a {ball}!','wobble':'Wobble... wobble...','oh_no':'Oh no! The FAKEMON broke free!','almost':'Aww! It appeared to be caught!','so_close':'Aww! It was so close!','gotcha':'Gotcha! {mon} was caught!','dex_registered':'{mon}\'s data was newly registered!','no_wild':'There\'s no will to fight!','exp_share':'The EXP. ALL shared the experience!','switch':'Come back, {mon}!','go_new':'Go! {mon}!','come_back':'Come back!','enemy_weak':'Enemy {mon} is weak! Go! {mon}!','which':'Which move to forget?'},
 'signs': {'pallet': ['PALLET TOWN','Shades of your journey await!'],
           'route1': ['ROUTE 1','North: VIRIDIAN CITY','South: PALLET TOWN']},
 'flags': {},
}
W('text/en.json', TEXT)
print('done')
