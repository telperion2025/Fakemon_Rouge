"""Status conditions, modern semantics by default (doc 6.1), Gen 1 set in
Nostalgia mode (Appendix A/C.4). Non-volatile: BRN PSN TOX PAR SLP FRZ."""
import random

NONVOLATILE = {'BRN', 'PSN', 'TOX', 'PAR', 'SLP', 'FRZ'}

NAMES = {'BRN': 'BRN', 'PSN': 'PSN', 'TOX': 'PSN', 'PAR': 'PAR', 'SLP': 'SLP', 'FRZ': 'FRZ'}

class StatusLogic:
    def __init__(self, nostalgia=False):
        self.nostalgia = nostalgia

    def speed_multiplier(self, mon):
        if mon.status == 'PAR':
            return 0.25 if self.nostalgia else 0.5
        return 1.0

    def attack_multiplier(self, mon):
        if mon.status == 'BRN':
            return 0.5
        return 1.0

    def can_move(self, mon, rng):
        """Returns (can_move, message_key or None)."""
        st = mon.status
        if st == 'SLP':
            if mon.sleep_turns > 0:
                mon.sleep_turns -= 1
                return False, 'asleep'
            mon.cure_status()
            return True, 'woke_up'
        if st == 'FRZ':
            if self.nostalgia:
                return False, 'frozen'  # gen1: never thaws naturally
            if rng.random() < 0.2:
                mon.cure_status()
                return True, 'thawed'
            return False, 'frozen'
        if st == 'PAR':
            if rng.random() < 0.25:
                return False, 'paralyzed'
            return True, None
        return True, None

    def end_of_turn(self, mon, rng):
        """Returns (damage, message_key)."""
        st = mon.status
        if st == 'BRN':
            d = max(1, mon.max_hp() // (16 if self.nostalgia else 8))
            return d, 'burn_tick'
        if st == 'PSN':
            d = max(1, mon.max_hp() // (16 if self.nostalgia else 8))
            return d, 'psn_tick'
        if st == 'TOX':
            mon.toxic_counter += 1
            d = max(1, mon.max_hp() * mon.toxic_counter // 16)
            return d, 'psn_tick'
        return 0, None

    def on_switch_out(self, mon):
        if mon.status == 'TOX':
            mon.status = 'PSN'
            mon.toxic_counter = 0

    def can_receive(self, mon, status, move_type=None):
        if status == 'BRN' and 'Fire' in mon.types and move_type == 'Fire':
            return False
        if status == 'FRZ' and 'Ice' in mon.types:
            return False
        if status in ('PSN', 'TOX') and ('Poison' in mon.types or 'Steel' in mon.types):
            return False
        if mon.status is not None:
            return False
        return True

    def thaw_on_fire_hit(self, mon):
        if mon.status == 'FRZ':
            mon.cure_status()
            return True
        return False
