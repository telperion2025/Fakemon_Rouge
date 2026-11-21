"""Encounter rolls (doc 4.4 / A.10): per-step rate/256, 10-slot weighted table,
3-step grace after a battle, repel support."""
import random
from battle.pokemon import Pokemon

class EncounterLogic:
    def __init__(self, rng=None):
        self.rng = rng or random.Random()
        self.steps_since_battle = 999

    def on_step(self, zone):
        self.steps_since_battle += 1
        if self.steps_since_battle < 3:
            return None
        if self.rng.randrange(256) >= zone['rate']:
            return None
        slots = zone['slots']
        total = sum(s['weight'] for s in slots)
        r = self.rng.randrange(total)
        acc = 0
        for s in slots:
            acc += s['weight']
            if r < acc:
                return s
        return slots[-1]

    def make_mon(self, slot, ot, trainer_id=0):
        return Pokemon(slot['species'], slot['level'], ot=ot, trainer_id=trainer_id, rng=self.rng)

    def after_battle(self):
        self.steps_since_battle = 0
