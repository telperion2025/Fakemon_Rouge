#!/usr/bin/env python3
"""FakeMon Rouge - entry point. CLI: --scale N, --fullscreen, --headless, --seed N.

Spiritual remake of Pokemon Red (Gen 1) per the design doc: full data-driven
content, fixed 60 Hz loop, 160x144 GB-resolution rendering, chiptune audio."""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    ap = argparse.ArgumentParser(description='FakeMon Rouge')
    ap.add_argument('--scale', type=int, default=3, help='window scale (2/3/4), nearest-neighbour')
    ap.add_argument('--fullscreen', action='store_true')
    ap.add_argument('--headless', action='store_true', help='run without display (tests/CI)')
    ap.add_argument('--seed', type=int, default=None, help='seed RNG for reproducible runs')
    ap.add_argument('--ticks', type=int, default=0, help='headless: run N ticks then quit')
    ap.add_argument('--new', action='store_true', help='headless: start a new game immediately')
    ap.add_argument('--name', default='ROUGE')
    args = ap.parse_args()

    if args.seed is not None:
        import random
        random.seed(args.seed)

    from engine.game import Game
    game = Game(scale=args.scale, fullscreen=args.fullscreen, headless=args.headless, sound=not args.headless, seed=args.seed)
    if args.headless:
        game.new_game(args.name)
        if args.new:
            from ui.title import NameScene
            # skip name entry
            game.state.name = args.name
            game.start_overworld('player_house', 4, 6, 'S')
        n = 0
        while game.running or n < args.ticks:
            game.tick()
            n += 1
            if args.ticks and n >= args.ticks:
                break
            if not args.ticks:
                break
        print('headless run completed:', n, 'ticks')
    else:
        game.new_game(args.name)
        game.run()

if __name__ == '__main__':
    main()
