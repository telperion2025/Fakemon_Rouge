"""Player: tile-locked movement (doc 4.1). Position is kept in COMPOSED map
coordinates (cx, cy / px, py) so the camera and rendering stay consistent when
crossing seamlessly-stitched map edges; x, y are the local mirror kept in sync
by the scene on arrival (for save state and local lookups)."""

DIRS = {'up': (0, -1, 'N'), 'down': (0, 1, 'S'), 'left': (-1, 0, 'W'), 'right': (1, 0, 'E')}
DIRS_DIR = {'N': (0, -1), 'S': (0, 1), 'W': (-1, 0), 'E': (1, 0)}

class Player:
    def __init__(self, cx, cy, direction='S'):
        self.cx, self.cy = cx, cy
        self.x, self.y = cx, cy
        self.dir = direction
        self.px = cx * 16   # pixel position in composed map space (float)
        self.py = cy * 16
        self.moving = False
        self.progress = 0.0
        self.step = 0
        self.speed = 1.0   # px/tick: walk ~3.75 tiles/s, run (hold B) x2 - GB feel

    def update(self, inp, world, scene):
        """scene provides try_step(dx,dy)->bool, on_arrive(), interact()."""
        # hold B = run x2 (doc 4.1)
        running = inp.is_held('b')
        self.speed = 2.0 if running else 1.0
        if self.moving:
            self.progress += self.speed
            if self.progress >= 16:
                self.moving = False
                self.progress = 0
                self.cx += DIRS_DIR[self.dir][0]
                self.cy += DIRS_DIR[self.dir][1]
                self.px, self.py = self.cx * 16, self.cy * 16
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
