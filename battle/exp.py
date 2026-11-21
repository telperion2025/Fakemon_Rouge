"""EXP curves and yield (doc 6.6): EXP = floor(baseExp * enemyLevel / 7 * trainerBonus),
single-winner full EXP by default. Growth curves are the modern ones mapped from the
Gen 1 groups (fast / medium_fast / medium_slow / slow)."""
from battle.pokemon import _growth_exp

def exp_for_level(group, level):
    return _growth_exp(group, level)

def exp_gain(base_exp, enemy_level, trainer_bonus=1.0):
    return int(base_exp * enemy_level * trainer_bonus // 7)
