"""UI visibility + name-entry regression tests.

Palette is lightest->darkest (0=light bg, 3=dark ink): text drawn with ink 0 on
a light box was invisible. These tests assert dark ink pixels actually appear in
dialogue/menu/battle boxes, and that typing letters in the name entry types text
instead of pressing GB buttons (Z = A, X = B, ...)."""
import pygame
import pytest
from conftest import press, A, B, START
from overworld.scene import OverworldScene
from ui.title import NameScene
from ui.dialogue import DialogueScene
from ui.menu import MenuScene
from battle.engine import BattleScene
from battle.pokemon import Pokemon
import random

def type_key(g, key, ch):
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key, unicode=ch))
    g.tick()
    pygame.event.post(pygame.event.Event(pygame.KEYUP, key=key))
    g.tick()

def ink_pixels(g, x0, y0, x1, y1):
    """Render the current stack and count dark-ink (palette 3) pixels in a region."""
    g.renderer.clear(0)
    g.scenes.render(g.renderer)
    dark = g.renderer.colors[3]
    n = 0
    for x in range(x0, x1):
        for y in range(y0, y1):
            if g.renderer.buffer.get_at((x, y)) == dark:
                n += 1
    return n

def test_dialogue_text_visible(game):
    g = game
    press(g, START)
    press(g, START)
    g.scenes.push(DialogueScene(g, ['HELLO WORLD']))
    for _ in range(60):
        g.tick()                       # let the text type out
    assert ink_pixels(g, 8, 104, 150, 130) > 20, 'dialogue text not visible'
    g.scenes.pop()

def test_menu_text_visible(game):
    g = game
    press(g, START)
    press(g, START)
    g.scenes.push(MenuScene(g, ['YES', 'NO']))
    for _ in range(5):
        g.tick()
    assert ink_pixels(g, 40, 8, 120, 40) > 10, 'menu text not visible'
    g.scenes.pop()

def test_battle_text_and_hpbox_visible(game):
    g = game
    press(g, START)
    press(g, START)
    g.state.party.append(Pokemon(1, 10, ot='TESTER', rng=random.Random(1)))
    g.start_battle(wild=Pokemon(16, 3, ot='WILD', rng=random.Random(2)))
    for _ in range(40):
        g.tick()
    assert isinstance(g.scenes.top(), BattleScene)
    assert ink_pixels(g, 8, 8, 72, 24) > 10, 'enemy HP box text not visible'
    g.tick()
    while isinstance(g.scenes.top(), BattleScene):
        bs = g.scenes.top()
        if bs.phase == 'menu':
            press(g, A)
        elif bs.phase == 'fight':
            press(g, A)
        elif bs.phase == 'msg':
            press(g, A)
        else:
            g.tick()

def test_name_entry_typing_not_buttons(game):
    g = game
    press(g, START)                    # title -> name entry
    assert isinstance(g.scenes.top(), NameScene)
    for _ in range(10):                # clear the default name
        type_key(g, pygame.K_BACKSPACE, '')
    type_key(g, pygame.K_z, 'z')       # Z must type, not press A
    type_key(g, pygame.K_x, 'x')       # X must type, not press B
    type_key(g, pygame.K_a, 'a')       # A must type, not move/confirm
    ns = g.scenes.top()
    assert isinstance(ns, NameScene), 'typing a letter key confirmed the name early'
    assert ns.text == 'ZXA', ns.text
    type_key(g, pygame.K_BACKSPACE, '')   # delete A
    type_key(g, pygame.K_BACKSPACE, '')   # delete X
    assert ns.text == 'Z', ns.text
    type_key(g, pygame.K_RETURN, '\r')     # ENTER confirms
    assert g.state.name == 'Z', g.state.name
    assert isinstance(g.scenes.top(), OverworldScene)
