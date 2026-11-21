"""Trainer AI tiers (doc 6.7): wild = random; basic = random; smart = scored
(super-effective > neutral > status); elite = scored + item use + hard switch."""
import random

class TrainerAI:
    def __init__(self, tier='basic', rng=None):
        self.tier = tier
        self.rng = rng or random.Random()

    def choose_move(self, mon, foe, battle):
        usable = [i for i, m in enumerate(mon.moves) if m['pp'] > 0]
        if not usable:
            return len(mon.moves)  # struggle slot
        if self.tier in ('basic',):
            return self.rng.choice(usable)
        scored = []
        chart = battle.chart
        for i in usable:
            m = battle.data.move(mon.moves[i]['name'])
            eff = 1.0
            for t in foe.types:
                eff *= chart.get(m['type'], {}).get(t, 1.0)
            cat = m['category']
            score = eff * (m['power'] / 100.0 if m['power'] else 0.3)
            if cat == 'status':
                score = 0.8 * eff
            if eff >= 2:
                score += 2
            scored.append((score, i))
        scored.sort(reverse=True)
        return scored[0][1]

    def choose_switch(self, side, active, battle):
        """Elite tier: hard-switch to a mon with a super-effective move. Returns index or None."""
        if self.tier != 'elite':
            return None
        best, best_score = None, 0
        for i, m in enumerate(side):
            if m is active or m.fainted:
                continue
            score = 0
            for mv in m.moves:
                md = battle.data.move(mv['name'])
                eff = 1.0
                for t in active.types:
                    eff *= battle.chart.get(md['type'], {}).get(t, 1.0)
                score = max(score, eff * md['power'])
            if score > best_score:
                best, best_score = i, score
        if best is not None and best_score >= 200:
            return best
        return None

    def should_use_item(self, side, active, battle):
        """Elite tier: potion below 25% HP."""
        if self.tier != 'elite':
            return None
        if active.hp > 0 and active.hp <= active.max_hp() * 0.25:
            for item in ('hyper_potion', 'super_potion', 'potion'):
                if battle.game.state.count_item(item) > 0:
                    return item
        return None
