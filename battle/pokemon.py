"""Pokemon instance: stats (modern formula by default, Gen 1 in Nostalgia mode),
EV/IV, moves with PP, status, EXP/level, evolution (doc 6.6, Appendix A.1/C.5)."""
import random
from dataclasses import dataclass, field
from data import get_data

def _growth_exp(group, level):
    n = level
    if group == 'fast':
        return (4 * n ** 3) // 5
    if group == 'medium_fast':
        return n ** 3
    if group == 'medium_slow':
        return (6 * n ** 3) // 5 - 15 * n * n + 100 * n - 140
    if group == 'slow':
        return (5 * n ** 3) // 4
    if group == 'erratic':
        if n <= 50: return (n ** 3) * (100 - n) // 50
        if n <= 68: return (n ** 3) * (150 - n) // 100
        if n <= 98: return (n ** 3) * (1911 - 10 * n) // 3 // 500
        return (n ** 3) * (160 - n) // 100
    if group == 'fluctuating':
        if n <= 15: return (n ** 3) * ((n + 1) // 3 + 24) // 50
        if n <= 36: return (n ** 3) * (n + 14) // 50
        return (n ** 3) * (n // 2 + 32) // 50
    raise ValueError(group)

@dataclass
class BattleVolatile:
    stages: dict = field(default_factory=lambda: {'atk': 0, 'def': 0, 'spa': 0, 'spd': 0, 'spe': 0, 'acc': 0, 'eva': 0})
    confused: bool = False
    seeded: bool = False
    flinch: bool = False
    bound: int = 0
    bound_by: object = None
    trapped: bool = False
    semi: bool = False
    charging: object = None
    lock: bool = False
    screen: object = None

class Pokemon:
    def __init__(self, dex, level, moves=None, ivs=None, evs=None, ot='OT', trainer_id=0,
                 exp=None, status=None, hp=None, nick=None, rng=None):
        data = get_data()
        self.data = data
        self.dex = dex
        self.species = data.species(dex)
        self.level = level
        self.ot = ot
        self.trainer_id = trainer_id
        self.nick = nick
        rng = rng if rng is not None else random
        self.ivs = ivs or {k: rng.randrange(32) for k in ('hp', 'atk', 'def', 'spa', 'spd', 'spe')}
        self.evs = evs or {k: 0 for k in ('hp', 'atk', 'def', 'spa', 'spd', 'spe')}
        self.exp = exp if exp is not None else _growth_exp(self.species['growth'], level)
        self.status = status  # None | 'BRN' | 'PSN' | 'PAR' | 'SLP' | 'FRZ' | 'TOX'
        self.sleep_turns = 0
        self.toxic_counter = 0
        self.moves = []
        for mv in (moves if moves is not None else self.default_moves(level)):
            m = data.move(mv)
            self.moves.append({'name': data.move_name(mv), 'pp': m['pp'], 'max_pp': m['pp']})
        self._stats = None
        self.volatile = BattleVolatile()   # battle-only state; not serialized
        self.held_item = None
        self.hp = hp if hp is not None else self.max_hp()

    # ---- naming / types ----
    @property
    def name(self):
        return self.nick or self.species['name']

    @property
    def types(self):
        if self.game_nostalgia():
            return self.species['types_gen1']
        return self.species['types']

    _nostalgia = False
    _badges = set()
    def game_nostalgia(self):
        return Pokemon._nostalgia

    # ---- stats ----
    def base(self, key: str):
        if self.game_nostalgia() and key != 'hp':
            g = self.species['base_gen1']
            return {'atk': g['atk'], 'def': g['def'], 'spe': g['spe'], 'spa': g['spc'], 'spd': g['spc']}[key]
        return self.species['base'][key]

    def max_hp(self) -> int:
        if self.game_nostalgia():
            b, iv, ev, l = self.species['base_gen1']['hp'], self.ivs_gen1('atk'), 0, self.level
            # gen1: HP IV derived from other IVs
            import math
            e = sum(self.evs.values())
            hp_iv = (self.ivs_gen1('atk') & 1) * 8 + (self.ivs_gen1('def') & 1) * 4 + (self.ivs_gen1('spe') & 1) * 2 + (self.ivs_gen1('spa') & 1)
            return (((b + hp_iv) * 2 + (math.ceil(math.sqrt(min(ev, 65535))) // 4)) * l // 100) + l + 10
        b = self.species['base']['hp']
        return (((2 * b + self.ivs['hp'] + self.evs['hp'] // 4) * self.level) // 100) + self.level + 10

    def ivs_gen1(self, key):
        # gen1 IVs 0-15 derived from the modern 0-31 IVs
        return self.ivs[{'atk': 'atk', 'def': 'def', 'spe': 'spe', 'spa': 'spa'}[key]] // 2

    def stat(self, key: str) -> int:
        if self.game_nostalgia():
            import math
            g = self.species['base_gen1']
            base = {'atk': g['atk'], 'def': g['def'], 'spe': g['spe'], 'spa': g['spc'], 'spd': g['spc']}[key]
            iv = self.ivs_gen1(key)
            ev = min(self.evs.get(key, 0), 65535)
            v = (((base + iv) * 2 + (math.ceil(math.sqrt(ev)) // 4)) * self.level // 100) + 5
            # Gen 1 badge boosts (Appendix A)
            if self.game_nostalgia():
                try:
                    for b in get_data().badges:
                        if b['id'] in Pokemon._badges and b.get('stat_boost') == key:
                            v = int(v * 9 / 8)
                except Exception:
                    pass
            return v
        b = self.species['base'][key]
        return (((2 * b + self.ivs[key] + self.evs[key] // 4) * self.level) // 100) + 5

    def stats(self):
        return {k: self.stat(k) for k in ('atk', 'def', 'spa', 'spd', 'spe')} | {'hp': self.max_hp()}

    def battle_stat(self, key: str) -> int:
        """Effective battle stat: base * stage multiplier * status modifiers."""
        base = self.stat(key)
        stage = self.volatile.stages.get(key, 0)
        mult = (2 + stage) / 2 if stage >= 0 else 2 / (2 - stage)
        v = int(base * mult)
        if key == 'spe' and self.status == 'PAR':
            v = int(v * (0.25 if self.game_nostalgia() else 0.5))
        if key == 'atk' and self.status == 'BRN':
            v = v // 2
        return max(1, v)

    # ---- moves ----
    def default_moves(self, level: int):
        """Last up-to-4 level-up moves at or below level (Appendix F.3)."""
        ls = self.species['learnset']
        known = []
        for lv in sorted(int(k) for k in ls):
            if lv <= level:
                known.extend(ls[str(lv)])
        known = known[-4:] or ['Tackle']
        return known

    def learn_new_moves(self):
        """Moves the species learns exactly at its current level. Returns list of names."""
        ls = self.species['learnset']
        return list(ls.get(str(self.level), []))

    # ---- exp / level ----
    def exp_to_next(self) -> int:
        if self.level >= 100:
            return 0
        return _growth_exp(self.species['growth'], self.level + 1) - self.exp

    def gain_exp(self, amount: int, rng=None):
        """Returns list of events: ('level', new_level), ('learn', move), ('evo', dex)."""
        rng = rng or random.Random()
        events = []
        if self.level >= 100:
            return events
        self.exp = max(0, self.exp + amount)  # experience underflow fixed (doc G.3)
        while self.level < 100 and self.exp >= _growth_exp(self.species['growth'], self.level + 1):
            self.level += 1
            events.append(('level', self.level))
            for mv in self.learn_new_moves():
                events.append(('learn', mv))
            evo = self.evolution()
            if evo:
                events.append(('evo', evo))
        return events

    def gain_evs(self, defeated_species: dict) -> None:
        for k, v in defeated_species['base'].items():
            if self.game_nostalgia():
                self.evs[k] = min(65535, self.evs[k] + v)
            else:
                self.evs[k] = min(252, self.evs[k] + v)
        if not self.game_nostalgia():
            total = sum(self.evs.values())
            if total > 510:
                scale = 510 / total
                self.evs = {k: min(252, int(v * scale)) for k, v in self.evs.items()}

    def evolution(self):
        """Returns target dex or None for level-up evolutions."""
        for evo in self.species.get('evolution', []):
            if evo['method'] == 'level' and self.level >= evo['level']:
                return evo['to']
        return None

    def item_evolution_target(self, item_id):
        """Target dex for a stone/item evolution, or None (item_id is an item key)."""
        from data import get_data
        item = None
        try:
            item = get_data().item(item_id)
        except Exception:
            item = None
        stone = item.get('stone') if item else None
        for evo in self.species.get('evolution', []):
            if evo['method'] in ('stone', 'item'):
                if stone is not None and evo.get('stone') == stone:
                    return evo['to']
                if evo.get('item') == item_id:
                    return evo['to']
        return None

    def trade_evolution_target(self, item_id=None):
        """Target dex for a trade evolution, or None (item_id optional held item)."""
        for evo in self.species.get('evolution', []):
            if evo['method'] == 'trade':
                if evo.get('item') is None or evo.get('item') == item_id:
                    return evo['to']
            if evo['method'] == 'trade_item' and item_id is not None and evo.get('item') == item_id:
                return evo['to']
        return None

    def evolve(self, into_dex: int) -> None:
        data = get_data()
        old = self.species
        self.dex = into_dex
        self.species = data.species(into_dex)
        self._stats = None
        self.volatile = BattleVolatile()
        # keep nickname if unset
        self.hp = min(self.hp, self.max_hp())

    def try_evolve_with_item(self, item_id):
        target = self.item_evolution_target(item_id)
        if target is not None:
            self.evolve(target)
            return True
        return False

    def try_evolve_trade(self, item_id=None):
        target = self.trade_evolution_target(item_id)
        if target is not None:
            self.evolve(target)
            return True
        return False

    # ---- battle state helpers ----
    def take_damage(self, d: int) -> None:
        self.hp = max(0, self.hp - d)

    def heal(self, amount: int) -> None:
        self.hp = min(self.max_hp(), self.hp + amount)

    @property
    def fainted(self):
        return self.hp <= 0

    def cure_status(self) -> None:
        self.status = None
        self.sleep_turns = 0
        self.toxic_counter = 0

    # ---- serialization ----
    def to_dict(self) -> dict:
        return {'dex': self.dex, 'level': self.level, 'ot': self.ot, 'trainer_id': self.trainer_id,
                'nick': self.nick, 'ivs': self.ivs, 'evs': self.evs, 'exp': self.exp,
                'status': self.status, 'hp': self.hp, 'moves': self.moves, 'held_item': self.held_item}

    @classmethod
    def from_dict(cls, d):
        p = cls(d['dex'], d['level'], moves=[m['name'] for m in d['moves']], ivs=d['ivs'], evs=d['evs'],
                ot=d.get('ot', 'OT'), trainer_id=d.get('trainer_id', 0), exp=d['exp'],
                status=d.get('status'), hp=d.get('hp'), nick=d.get('nick'))
        p.held_item = d.get('held_item')
        for m, sd in zip(p.moves, d['moves']):
            m['pp'] = sd['pp']
            m['max_pp'] = sd.get('max_pp', m['pp'])
        return p
