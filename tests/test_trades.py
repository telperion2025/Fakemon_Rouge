"""In-game trades (data/trades.json + the 'trade' script op): pick a party mon;
if its species matches the trade's want_species it is swapped for the offer mon
(new OT, traded flag, pokedex updated). Wrong species -> polite refusal."""
import random
from conftest import press, A, DOWN
from battle.pokemon import Pokemon
from overworld.scene import OverworldScene
from ui.dialogue import DialogueScene
from ui.party import PartyScene


def drive(g, max_ticks=2000):
    from battle.engine import BattleScene
    n = 0
    while n < max_ticks:
        top = g.scenes.top()
        if isinstance(top, OverworldScene):
            return True
        if isinstance(top, (DialogueScene,)) or isinstance(top, PartyScene) or \
           (isinstance(top, BattleScene) and top.phase in ('msg', 'menu', 'fight')):
            press(g, A)
        else:
            g.tick()
        n += 1
    return False


def test_trade_success(game):
    g = game
    g.state.party.append(Pokemon(1, 20, ot='TESTER', rng=random.Random(1)))   # starter, idx 0
    g.state.party.append(Pokemon(66, 20, ot='TESTER', rng=random.Random(2)))  # MACHOP, idx 1
    g.start_overworld('cerulean_house', 3, 3, 'W')
    ow = g.scenes.top()
    assert isinstance(ow, OverworldScene)
    ow.run_script([['trade', 'trade_machop_abra']])
    assert isinstance(g.scenes.top(), PartyScene), 'party picker opened'
    press(g, DOWN)          # cursor -> idx 1 (the MACHOP)
    press(g, A)             # confirm
    assert drive(g), 'trade dialogue completed'
    dexes = [m.dex for m in g.state.party]
    assert 66 not in dexes and 63 in dexes, dexes
    abra = [m for m in g.state.party if m.dex == 63][0]
    assert abra.ot == 'TRADER' and getattr(abra, 'traded', False)
    assert abra.level == 20
    assert 63 in g.state.pokedex_caught and 66 in g.state.pokedex_seen


def test_trade_wrong_species_refused(game):
    g = game
    g.state.party.append(Pokemon(1, 20, ot='TESTER', rng=random.Random(1)))   # only a Bulbasaur
    g.start_overworld('cerulean_house', 3, 3, 'W')
    ow = g.scenes.top()
    ow.run_script([['trade', 'trade_machop_abra']])
    assert isinstance(g.scenes.top(), PartyScene)
    press(g, A)             # pick idx 0 (Bulbasaur) -> refusal
    assert drive(g)
    assert [m.dex for m in g.state.party] == [1], 'party unchanged'
    assert 63 not in g.state.pokedex_caught


def test_trade_via_npc_interact(game):
    """Full path: talk to the trader NPC in cerulean_house through interact()."""
    g = game
    g.state.party.append(Pokemon(66, 20, ot='TESTER', rng=random.Random(2)))
    g.start_overworld('cerulean_house', 3, 3, 'W')   # facing the trader at (2,3)
    ow = g.scenes.top()
    press(g, A)             # interact -> text, then trade picker
    assert drive_talk(g) , 'intro text done'
    assert isinstance(g.scenes.top(), PartyScene), 'trade picker opened via NPC script'
    press(g, A)             # pick idx 0 (MACHOP)
    assert drive(g)
    assert any(m.dex == 63 for m in g.state.party)


def drive_talk(g, max_ticks=1500):
    n = 0
    while n < max_ticks:
        top = g.scenes.top()
        if isinstance(top, PartyScene):
            return True
        if isinstance(top, DialogueScene):
            press(g, A)
        else:
            g.tick()
        n += 1
    return False
