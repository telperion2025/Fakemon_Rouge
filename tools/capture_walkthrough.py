"""Capture a screenshot every 10 ticks while running the scripted playthrough
headless. Output: docs/screenshots/walkthrough/NNNN.png + walkthrough_log.txt.

Usage: python3 tools/capture_walkthrough.py [outdir] [every_n_ticks]
"""
import os, sys
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tests'))

import pygame
pygame.init()
pygame.display.set_mode((160, 144))

from engine.game import Game

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'docs', 'screenshots', 'walkthrough')
EVERY = int(sys.argv[2]) if len(sys.argv) > 2 else 10
SCALE = 3

def main():
    os.makedirs(OUT, exist_ok=True)
    g = Game(headless=True, sound=False, seed=1234)
    g.new_game('TESTER')
    orig_tick = g.tick
    state = {'n': 0, 'log': open(os.path.join(OUT, 'walkthrough_log.txt'), 'w')}

    def tick_shot():
        orig_tick()
        state['n'] += 1
        if state['n'] % EVERY == 0:
            top = g.scenes.top()
            frame = 'f%04d' % (state['n'] // EVERY)
            pygame.image.save(
                pygame.transform.scale(g.renderer.buffer, (160 * SCALE, 144 * SCALE),
                                       pygame.Surface((160 * SCALE, 144 * SCALE))),
                os.path.join(OUT, frame + '.png'))
            extra = ''
            if hasattr(top, 'phase'):
                extra = ' phase=%s' % top.phase
            state['log'].write('%s tick=%d scene=%s map=%s pos=%d,%d%s\n' % (
                frame, state['n'], type(top).__name__, g.state.map_id,
                g.state.x, g.state.y, extra))

    g.tick = tick_shot

    import test_playthrough as tp
    tp.test_full_playthrough(g)
    state['log'].write('DONE ticks=%d frames=%d badges=%s caught=%d\n' % (
        state['n'], state['n'] // EVERY, g.state.badges, len(g.state.pokedex_caught)))
    state['log'].close()
    print('captured %d frames to %s' % (state['n'] // EVERY, OUT))

if __name__ == '__main__':
    main()
