"""Damage calculation. Strategy injection per doc 6.4: ModernStrategy (default,
doc 6.1 formula) vs Gen1Strategy (Appendix A.4), selected by the Nostalgia toggle -
never if-branches buried in the engine."""
import math
import random

TYPE_PHYSICAL_MODERN = {'Normal', 'Fighting', 'Poison', 'Ground', 'Flying', 'Bug', 'Rock', 'Ghost', 'Steel'}

class DamageStrategy:
    def effectiveness(self, move_type, defender_types, chart):
        mult = 1.0
        for t in defender_types:
            mult *= chart.get(move_type, {}).get(t, 1.0)
        return mult

class ModernStrategy(DamageStrategy):
    name = 'modern'

    def crit_rate(self, user, move, rng):
        stage = 1 if move.get('effect', {}).get('crit_high') else 0
        return [0.0625, 0.125, 0.25, 0.5, 0.5][min(stage, 4)] if stage else 0.0625

    def damage(self, user, defender, move, chart, rng, weather=None):
        if move['power'] <= 0:
            return 0, 1.0, False
        eff = self.effectiveness(move['type'], defender.types, chart)
        if eff == 0:
            return 0, 0.0, False
        cat = move['category']
        if cat == 'status':
            return 0, eff, False
        atk_key = 'atk' if cat == 'physical' else 'spa'
        def_key = 'def' if cat == 'physical' else 'spd'
        A = max(1, user.battle_stat(atk_key))
        D = max(1, defender.battle_stat(def_key))
        L = user.level
        crit = rng.random() < self.crit_rate(user, move, rng)
        if crit:
            A = max(1, user.stat(atk_key))  # modern crit ignores stages? modern uses stages; keep simple: unboosted
        base = (math.floor(math.floor(math.floor(2 * L / 5 + 2) * move['power'] * A / D) / 50) + 2)
        stab = 1.5 if move['type'] in user.types else 1.0
        rand = rng.uniform(0.85, 1.0)
        burn = 0.5 if (user.status == 'BRN' and cat == 'physical') else 1.0
        dmg = math.floor(base * crit_mult(crit) * rand * stab * eff * burn)
        return max(1, min(dmg, 999)), eff, crit   # 999 cap shared with Gen1Strategy

def crit_mult(crit):
    return 1.5 if crit else 1.0

class Gen1Strategy(DamageStrategy):
    """Appendix A.4 step algorithm (Nostalgia mode)."""
    name = 'gen1'

    def crit_rate(self, user, move, rng):
        # A.3: speed-based high crit
        s = user.species['base_gen1']['spe']
        f = 0.5 if getattr(user, '_focus_energy_bug', False) else 2
        c = 4 if move.get('effect', {}).get('crit_high') else 0.5
        chance = math.floor(math.floor(math.floor(s / 2) * f) * c)
        return min(255, chance) / 256.0

    def damage(self, user, defender, move, chart, rng, weather=None):
        if move['power'] <= 0:
            return 0, 1.0, False
        chart15 = chart  # gen1 chart passed in
        eff = 1.0
        for t in defender.species['types_gen1']:
            eff *= chart15.get(move['type'], {}).get(t, 1.0)
        if eff == 0:
            return 0, 0.0, False
        physical = move['type'] in ('Normal', 'Fighting', 'Ground', 'Flying', 'Bug', 'Rock', 'Ghost', 'Poison')
        crit = rng.random() < self.crit_rate(user, move, rng)
        L = user.level * 2 if crit else user.level
        A = max(1, user.stat('atk' if physical else 'spa'))
        D = max(1, defender.stat('def' if physical else 'spa'))
        if A >= 256 or D >= 256:
            A = (A // 4) % 256 or 1
            D = (D // 4) % 256 or 1
        base = min(997, (math.floor(L * 2 / 5) + 2) * move['power'] * A // D // 50) + 2
        mod = base + base // 2 if move['type'] in user.species['types_gen1'] else base
        mod = math.floor(mod * eff)
        final = math.floor(mod * rng.randrange(217, 256) / 255)
        return max(1, min(final, 999)), eff, crit

def get_strategy(nostalgia):
    return Gen1Strategy() if nostalgia else ModernStrategy()
