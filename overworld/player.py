"""Player: strict tile grid, tile-lock stepping, hold-B run x2 (doc 4.1)."""
DIRS = {'up': (0, -1, 'N'), 'down': (0, 1, 'S'), 'left': (-1, 0, 'W'), 'right': (1, 0, 'E')}

class Player:
    def __init__(self, x, y, direction='S'):
        self.x, self.y = x, y
        self.dir = direction
        self.px = x * 16   # pixel position (float)
        self.py = y * 16
        self.moving = False
        self.progress = 0.0
        self.step = 0
        self.speed = 2.0

    def update(self, inp, world, scene):
        """scene provides try_step(dx,dy)->bool-ish, on_arrive(), interact()."""
        # hold B = run x2 (doc 4.1)
        running = inp.is_held('b')
        self.speed = 4.0 if running else 2.0
        if self.moving:
            self.progress += self.speed
            if self.progress >= 16:
                self.moving = False
                self.progress = 0
                self.x += DIRS_DIR[self.dir][0]
                self.y += DIRS_DIR[self.dir][1]
                self.px, self.py = self.x * 16, self.y * 16
                scene.on_arrive()
            else:
                self.px = self.start_px + DIRS_DIR[self.dir][0] * self.progress
                self.py = self.start_py + DIRS_DIR[self.dir][1] * self.progress
                self.step = 1 if int(self.progress // 4) % 2 == 0 else 2
            return
        d = inp.dpad()
        if d:
            dx, dy, nd = DIRS[d]
            self.dir = nd
            if scene.try_step(dx, dy):
                self.moving = True
                self.progress = 0.0
                self.start_px, self.start_py = self.px, self.py
        elif inp.was_pressed('a'):
            scene.interact()

DIRS_DIR = {'N': (0, -1), 'S': (0, 1), 'W': (-1, 0), 'E': (1, 0)}
