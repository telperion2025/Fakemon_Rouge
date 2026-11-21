"""Menu/input regression tests (GB behaviour): only the D-pad auto-repeats;
holding A/B/START must not run away menus or re-trigger scripts; overlays render
on top of the map; START opens and closes the START menu."""
from conftest import press, hold, A, B, START, DOWN
from overworld.scene import OverworldScene
from ui.startmenu import StartMenuScene
from ui.dialogue import DialogueScene
from ui.pokedex import PokedexScene

def names(g):
    return [type(s).__name__ for s in g.scenes.stack]

def test_start_menu_hold_start_no_autoselect(game):
    g = game
    press(g, START)
    press(g, START)                       # title -> name entry -> overworld
    assert isinstance(g.scenes.top(), OverworldScene)
    hold(g, START, 60)                    # held START: open once, select nothing
    assert isinstance(g.scenes.top(), StartMenuScene)
    assert names(g) == ['TitleScene', 'OverworldScene', 'StartMenuScene']
    press(g, A)                           # open DEX
    assert isinstance(g.scenes.top(), PokedexScene)
    press(g, B)                           # back to START menu
    assert isinstance(g.scenes.top(), StartMenuScene)
    press(g, START)                       # START closes the menu
    assert isinstance(g.scenes.top(), OverworldScene)

def test_overlays_render_over_map(game):
    g = game
    press(g, START)
    press(g, START)
    g.renderer.clear(0)
    g.scenes.render(g.renderer)
    p = g.renderer.buffer.get_at((10, 10))
    g.scenes.push(DialogueScene(g, ['hi']))
    g.renderer.clear(0)
    g.scenes.render(g.renderer)
    assert g.renderer.buffer.get_at((10, 10)) == p   # map still visible under dialogue
    g.scenes.pop()

def test_held_a_is_single_press(game):
    g = game
    press(g, START)
    press(g, START)
    g.start_overworld('oak_lab', 5, 3, 'N')   # face Oak
    hold(g, A, 120)                           # one fresh press -> one talk, no repeat storm
    ds = [s for s in g.scenes.stack if isinstance(s, DialogueScene)]
    assert ds, 'talking to Oak opened a dialogue'
    ds = ds[-1]
    assert ds.tb.done and ds.idx == 0         # text typed out but was NOT auto-advanced
    press(g, A)                               # a real tap advances the line
    assert ds.idx == 1 or not any(isinstance(s, DialogueScene) for s in g.scenes.stack)

def test_dpad_still_auto_repeats(game):
    g = game
    press(g, START)
    press(g, START)
    assert g.state.map_id == 'player_house'
    hold(g, DOWN, 60)                         # held D-pad keeps walking through the door
    assert g.state.map_id == 'pallet_town', g.state.map_id
