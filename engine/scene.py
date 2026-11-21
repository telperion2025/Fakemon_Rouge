"""Scene base class + SceneManager stack (doc 3): overlays push onto the base
overworld scene and pop on close; battles replace the stack top."""

class Scene:
    def __init__(self, game):
        self.game = game

    def enter(self):
        pass

    def exit(self):
        pass

    def handle_input(self, inp):
        pass

    def update(self, dt):
        pass

    def render(self, ren):
        pass

class SceneManager:
    def __init__(self, game):
        self.game = game
        self.stack = []

    def push(self, scene):
        if self.stack:
            self.stack[-1].exit()
        self.stack.append(scene)
        scene.enter()

    def pop(self):
        if self.stack:
            s = self.stack.pop()
            s.exit()
        if self.stack:
            self.stack[-1].enter()
        return self.stack[-1] if self.stack else None

    def replace(self, scene):
        if self.stack:
            self.stack[-1].exit()
            self.stack[-1] = scene
        else:
            self.stack.append(scene)
        scene.enter()

    def top(self):
        return self.stack[-1] if self.stack else None

    def handle_input(self, inp):
        if self.stack:
            self.stack[-1].handle_input(inp)

    def update(self, dt):
        if self.stack:
            self.stack[-1].update(dt)

    def render(self, ren):
        if self.stack:
            self.stack[-1].render(ren)
        # render underlying scenes dimmed? keep simple: top only, overlays draw their own bg
