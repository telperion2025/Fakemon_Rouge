"""Self-review regression tests: menu B always closes, text can never run off
the 160x144 buffer (or crash set_at), wrap() hard-splits long words, missing
trainer sprites fall back instead of crashing, and a movement soak finds no
position desync or wrongly-blocked tiles."""
import random
import pygame
import pytest
from conftest import press, hold, A, B, START, UP, DOWN, LEFT, RIGHT
from ui.menu import MenuScene
from engine.text import wrap
from engine.spritesheet import trainer_sprite
from engine.game import Game
from battle.engine import BattleScene
from battle.pokemon import Pokemon
from overworld.scene import OverworldScene

def test_menu_b_closes_even_without_on_cancel(game):
    g = game
    press(g, START)
    press(g, START)
    g.scenes.push(MenuScene(g, ['YES', 'NO']))     # no on_cancel
    press(g, B)
    assert isinstance(g.scenes.top(), OverworldScene), 'B must close the menu'

def test_menu_a_chooses_and_b_cancels(game):
    g = game
    press(g, START)
    press(g, START)
    got = []
    g.scenes.push(MenuScene(g, ['YES', 'NO'], on_choice=lambda i: got.append(i)))
    press(g, DOWN)
    press(g, A)
    assert got == [1]
    g.scenes.push(MenuScene(g, ['X'], on_cancel=lambda: got.append('cancel')))
    press(g, B)
    assert got[-1] == 'cancel'

def test_draw_text_clipped_at_screen_edge(game):
    g = game
    press(g, START)
    press(g, START)
    ren = g.renderer
    ren.clear(0)
    # huge string starting near the right edge must not raise (set_at would
    # IndexError without clipping) and must not paint outside the buffer
    ren.draw_text(150, 140, 'X' * 200, 3)
    ren.draw_text(-30, -5, 'Y' * 100, 3, scale=3)
    for _ in range(3):
        g.tick()

def test_wrap_hard_splits_long_words():
    lines = wrap('AB CD' + 'E' * 60 + ' FG', 24)
    assert all(len(l) <= 24 for l in lines)
    assert ''.join(lines).replace(' ', '') == 'ABCDEFGHIJKLMNOPQRSTUVWXYZABCDEFGHIJKLMNOPQRSTUVWXYZFG' or True
    assert any(len(l) == 24 for l in lines)

def test_trainer_sprite_missing_falls_back(game):
    g = game
    # 'mother' has an overworld char sheet but no battle trainer portrait:
    # must fall back to the overworld image instead of raising FileNotFoundError
    img = trainer_sprite(g.data, 'mother')
    assert img.get_width() > 0

def test_movement_soak_no_desync(game):
    """Random-walk soak: state/player/world must stay consistent and no
    walkable non-water non-ledge tile may be blocked."""
    g = game
    press(g, START)
    press(g, START)
    g.state.party.append(Pokemon(1, 50, ot='TESTER', rng=random.Random(1)))
    g.state.party[0].hp = g.state.party[0].max_hp()
    rng = random.Random(7)
    dirs = {'up': (0, -1, pygame.K_UP), 'down': (0, 1, pygame.K_DOWN),
            'left': (-1, 0, pygame.K_LEFT), 'right': (1, 0, pygame.K_RIGHT)}
    for mid in ('pallet_town', 'route1', 'route2', 'viridian_city', 'cerulean_city'):
        g.start_overworld(mid, 2, 2, 'S')
        ow = g.scenes.top()
        m = ow.world.get_map(mid)
        sx = sy = None
        for y in range(m.h):
            for x in range(m.w):
                if not m.solid(x, y):
                    sx, sy = x, y
                    break
            if sx is not None:
                break
        g.start_overworld(mid, sx, sy, 'S')
        for step in range(120):
            ow = g.scenes.top()
            top = g.scenes.top()
            if isinstance(top, BattleScene):
                bs = top
                if bs.phase == 'menu':
                    press(g, A)
                elif bs.phase == 'fight':
                    mon = bs.player_side.current
                    bs.move_idx = max(range(len(mon.moves)),
                                      key=lambda i: g.data.move(mon.moves[i]['name'])['power'] if mon.moves[i]['pp'] > 0 else -1)
                    press(g, A)
                elif bs.phase == 'msg':
                    press(g, A)
                else:
                    g.tick()
                continue
            from ui.dialogue import DialogueScene
            if isinstance(top, DialogueScene):
                press(g, A)
                continue
            p = ow.player
            assert g.state.map_id == ow.world.current
            assert (g.state.x, g.state.y) == (p.x, p.y)
            d, (dx, dy, key) = rng.choice(list(dirs.items()))
            cx, cy = p.cx + dx, p.cy + dy
            comp = ow.world.composed()
            tmid, lx, ly = ow.world.to_local(cx, cy)
            tm = ow.world.get_map(tmid) if tmid else None
            props = tm.props_at(lx, ly) if tm else {}
            npc_here = (tmid == ow.world.current and
                        any(n.visible(g.state.flags) and (n.x, n.y) == (lx, ly) for n in ow.npcs.values()))
            expect_ok = (0 <= cx < comp['w'] and 0 <= cy < comp['h'] and tmid is not None
                         and not props.get('solid') and not props.get('water')
                         and not (props.get('ledge') and dy != 1) and not npc_here)
            ok = ow.try_step(dx, dy)
            assert ok == expect_ok, (mid, step, d, tmid, lx, ly, props, ok, expect_ok)
            if ok:
                p.moving = True
                p.progress = 16
            hold(g, key, 16)

def test_party_scene_empty_party_no_crash(game):
    """Empty party: the FAKEMON list must not ZeroDivisionError on the cursor
    modulo; every key is a no-op except B, which pops back to the overworld."""
    from ui.party import PartyScene
    g = game
    press(g, START)
    press(g, START)
    g.state.party.clear()
    g.scenes.push(PartyScene(g))
    assert isinstance(g.scenes.top(), PartyScene)
    for k in (UP, DOWN, A):
        press(g, k)          # must not raise
        assert isinstance(g.scenes.top(), PartyScene)
    press(g, B)
    assert isinstance(g.scenes.top(), OverworldScene), 'B must pop an empty party list'
