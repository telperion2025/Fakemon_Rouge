"""Capture formulas (doc 6.5 modern default; Appendix A.5 Gen 1 in Nostalgia).
Returns (caught, wobbles, message) where message in ok/broke/appeared/close/missed."""
import math
import random

BALL_RATES = {'poke_ball': 1.0, 'great_ball': 1.5, 'ultra_ball': 2.0, 'safari_ball': 1.5, 'master_ball': 255.0}
STATUS_MULT_MODERN = {'SLP': 2.0, 'FRZ': 2.0, 'PAR': 1.5, 'BRN': 1.5, 'PSN': 1.5, 'TOX': 1.5}

class CaptureLogic:
    def __init__(self, nostalgia=False):
        self.nostalgia = nostalgia

    def attempt(self, mon, ball_item, rng=None):
        rng = rng or random.Random()
        ball_rate = BALL_RATES.get(ball_item, 1.0)
        if getattr(mon, '_baited', False):   # Safari Zone bait: easier to catch
            ball_rate *= 1.5
        if getattr(mon, '_rocked', False):   # thrown rock: angrier, harder to catch
            ball_rate *= 0.5
        if ball_rate >= 255:
            return True, 3, 'gotcha'
        if self.nostalgia:
            return self._gen1(mon, ball_item, ball_rate, rng)
        return self._modern(mon, ball_item, ball_rate, rng)

    def _modern(self, mon, ball_item, ball_rate, rng):
        catch_rate = mon.species['catch_rate']
        a = ((3 * mon.max_hp() - 2 * mon.hp) * catch_rate * ball_rate) // (3 * mon.max_hp())
        a = int(a * STATUS_MULT_MODERN.get(mon.status, 1.0))
        a = min(a, 255)
        p = a / 255.0
        wobbles = sum(1 for _ in range(3) if rng.random() < p)
        if wobbles >= 3:
            return True, 3, 'gotcha'
        msg = 'missed' if wobbles == 0 else ('broke' if wobbles == 1 else 'appeared')
        return False, wobbles, msg

    def _gen1(self, mon, ball_item, ball_rate, rng):
        # A.5
        b = 256 if ball_item == 'poke_ball' else (201 if ball_item == 'great_ball' else 151)
        s = 25 if mon.status in ('SLP', 'FRZ') else (12 if mon.status in ('BRN', 'PSN', 'PAR', 'TOX') else 0)
        c = mon.species['catch_rate']
        x = rng.randrange(b)
        if x < s:
            return True, 3, 'gotcha'
        if x > s + c:
            return False, 0, 'missed'
        m = mon.max_hp()
        g = 8 if ball_item == 'great_ball' else 12
        r = rng.randrange(256)
        threshold = min(255, (m * 255 // g) // max(1, mon.hp // 4))
        if r <= threshold:
            return True, 3, 'gotcha'
        wob = int(c * 100 * min(255, (m * 255 // g) // max(1, mon.hp // 4)) // b // 255) + s
        if wob > 255:
            return False, 3, 'so_close'
        if wob < 10: msg = 'missed'
        elif wob < 30: msg = 'broke'
        elif wob < 70: msg = 'appeared'
        else: msg = 'so_close'
        return False, 1 if wob < 30 else (2 if wob < 70 else 3), msg
