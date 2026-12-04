"""NPCs: static, wanderer, looker, sightline trainer (doc 4.4)."""
import random, zlib
from engine.spritesheet import OverworldChar

class NPC:
    def __init__(self, data, spec):
        self.data = data
        self.id = spec['id']
        self.sprite_name = spec.get('sprite', 'youngster')
        self.x, self.y = spec['x'], spec['y']
        self.dir = spec.get('dir', 'S')
        self.type = spec.get('type', 'static')
        self.sight = spec.get('sight', 0)
        self.battle = spec.get('battle')
        self.flag = spec.get('flag')
        self.script = spec.get('script')
        self.dialog = spec.get('dialog')
        self.cond_flag = spec.get('cond_flag')
        self._char = None
        self._wander_timer = 0
        # stable per-id seed: hash() is salted per process (PYTHONHASHSEED),
        # which would make wander/look NPC behaviour differ between runs
        self._rng = random.Random(zlib.crc32(self.id.encode()) & 0xffffffff)
        self.moving = 0
        self.step = 0

    @property
    def char(self):
        if self._char is None:
            self._char = OverworldChar(self.data, self.sprite_name)
        return self._char

    def visible(self, flags):
        return self.cond_flag is None or self.cond_flag in flags

    def update(self, dt, game):
        if self.type == 'wander':
            self._wander_timer -= 1
            if self._wander_timer <= 0 and self.moving == 0:
                self._wander_timer = 90 + self._rng.randrange(120)
                d = self._rng.choice(['N', 'S', 'E', 'W'])
                self.dir = d
                self.step = (self.step + 1) % 3
        elif self.type == 'look':
            self._wander_timer -= 1
            if self._wander_timer <= 0:
                self._wander_timer = 60 + self._rng.randrange(90)
                self.dir = self._rng.choice(['N', 'S', 'E', 'W'])

    def move_to(self, x, y, direction=None):
        self.x, self.y = x, y
        if direction:
            self.dir = direction

    def facing_tile(self):
        d = {'N': (0, -1), 'S': (0, 1), 'W': (-1, 0), 'E': (1, 0)}[self.dir]
        return self.x + d[0], self.y + d[1]

    def sight_cone(self):
        """Tiles this sightline trainer watches."""
        d = {'N': (0, -1), 'S': (0, 1), 'W': (-1, 0), 'E': (1, 0)}[self.dir]
        return [(self.x + d[0] * i, self.y + d[1] * i) for i in range(1, self.sight + 1)]

    def render(self, ren, px, py, tick):
        """px, py = composed pixel position on screen (already camera-adjusted)."""
        step = 0 if self.moving == 0 else (1 if (tick // 8) % 2 == 0 else 2)
        frame = self.char.frame(self.dir, step)
        ren.buffer.blit(frame, (px, py))
