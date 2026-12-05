# FakeMon Rouge

A spiritual recreation of Pokémon Red (Gen 1) in Python/pygame, built data-driven
per the design spec: all 151 species, 235 moves, 125 items, trainers, badges and
maps live in JSON under `data/`; the engine only interprets them.

All art and audio are **original, procedurally generated** (16-color palette,
Amiga-1200-grade indexed PNGs + WAV chiptune; classic 4-shade GB ramp kept as
palette slots 1–4). Nothing is extracted from any ROM or copyrighted
source — see `ASSET_PACK.md` and the generators in `tools/`.

## Requirements

- Python 3.10+
- `pygame-ce` (see `requirements.txt`)
- `pytest` for the test suite

```bash
pip install -r requirements.txt
```

## Run

```bash
python3 main.py                 # windowed, 3x scale (use --scale 2|3|4, --fullscreen)
python3 main.py --headless --ticks 600 --new --seed 1   # CI/smoke run, no display
```

CLI flags: `--scale N`, `--fullscreen`, `--headless`, `--seed N` (deterministic RNG),
`--ticks N`, `--new`, `--name NAME`.

## Controls

| Keys | GB button |
|------|-----------|
| Arrows / WASD | D-pad |
| Z / K / Enter | A |
| X / L / Backspace | B |
| M / Keypad-Enter | Start |
| Shift / Tab | Select |

## Tests

```bash
python3 -m pytest tests/ -q
```

90 tests: damage/capture/EXP/status math (both modern and Gen-1 "Nostalgia" rules),
event/save round-trips, data cross-validation (151 species / 235 moves / maps /
trainers / walkthrough.json), and a scripted headless playthrough: new game →
starter → rival → Route 1 wild battle + catch → all map-connection crossings →
mart errand → Parcel delivery → Pewter Gym → Boulder Badge → Cerulean Gym →
Cascade Badge → Route 5 → Underground Path → Route 6 → Vermilion City (+mart,
S.S. Anne → HM01) → Vermilion Gym → Thunder Badge → Route 11 → ... → Saffron City
→ Silph Co. tower (Rocket grunts, CARD KEY gate, GIOVANNI boss → MASTER BALL) →
Saffron Gym → Sabrina → Marsh Badge → ... → Cinnabar Island → Pokemon Mansion
(burnt floors with wild FAKEMON, MEWTWO caught with the MASTER BALL on the top
floor) → Cinnabar Gym → Blaine → Volcano Badge → ... → Elite Four → Champion.

## Architecture

```
main.py            entry point, CLI
engine/            fixed 60 Hz loop, input, 160x144 renderer (scaled x2/3/4),
                   scene stack, audio (music + SFX channels), versioned atomic
                   JSON saves, text box, pixel font
data/              ALL content as JSON: pokedex, moves, typechart (modern + gen1),
                   items, badges, trainers, maps (92), map_connections,
                   walkthrough.json (area order + implemented/planned status), text
overworld/         tile maps + seamless edge connections, NPCs (static/wander/
                   sightline trainers), player movement, wild encounters
                   (rate/256, 10 weighted slots, 3-step grace), event script
                   interpreter (text/menu/flags/give/battle/warp/mart/...)
battle/            Pokemon (stats, EV/IV, EXP, evolution), damage strategies
                   (ModernStrategy default, Gen1Strategy via Nostalgia toggle -
                   strategy injection, no buried if-branches), status, capture
                   (modern + gen1 formulas), trainer AI tiers, battle scene
ui/                title/name entry, GB-style START menu, party, bag, pokedex,
                   shop, PC, options (incl. Nostalgia mode)
assets/            generated gfx (tilesets, overworld chars, 151 front/back
                   sprites, trainers) + sfx/music WAVs
tools/             asset generators (gfxlib, gen_tiles/chars/trainers/pokemon,
                   validate_and_sheets, gen_audio) and data builders
                   (build_data/build_moves/build_content, maps_a/maps_b)
tests/             pytest suite incl. scripted playthrough
```

## Design-spec mapping

- §2 architecture → `engine/` (scene stack, fixed timestep, save system §8)
- §3 loop/input → `engine/game.py`, `engine/input.py`
- §4 overworld → `overworld/` (maps, connections, NPCs, encounters, scripts)
- §6 battle → `battle/` (modern math by default; "Nostalgia" toggle injects
  Gen-1 strategy: type chart incl. Ghost→Psychic bug, 1/256 miss, crit by speed,
  badge boosts, burn/paralysis quirks)
- §7 menus → `ui/`
- §9 art/audio → `tools/` generators → `assets/` (procedural, original)
- §10 testing → `tests/`
- Appendix A Gen-1 mechanics → `battle/` strategies; Appendix B walkthrough
  content → `data/walkthrough.json` (area order/status) + trainers/maps/scripts;
  Appendix F databases → `data/`
- Appendix G bugs → fixed-by-design decisions (EXP underflow, 1/256 miss,
  Focus Energy, partial-trap, etc.), noted in code docstrings

## Playable slice

Pallet Town → Route 1 → Viridian City (+mart errand) → Pewter City → Pewter Gym
(Brock, Boulder Badge) → Route 3 → Mt. Moon → Route 4 → Cerulean City (+gym,
Misty, Cascade Badge) → Route 24 → Route 5 → Underground Path → Route 6 →
Vermilion City (+mart, center, fan club, S.S. Anne → HM01 Cut) → Vermilion Gym
(Lt. Surge, Thunder Badge) → Route 11 → Route 12 → Lavender Town → Pokémon
Tower (rival battle at the top) → Route 10 → Rock Tunnel → Route 9 → back to
Cerulean City → back through the tunnel → Route 8 → Celadon City → Celadon Gym
(Erika, Rainbow Badge) → Route 7 → Saffron City (+Silph Co. tower: Rocket
grunts, CARD KEY-gated top floor, GIOVANNI boss → PRESIDENT's MASTER BALL; Saffron
Gym with Sabrina, Marsh Badge) → Route 16 → Route 17 (Cycling Road) → Fuchsia City
(+Safari Zone with entry fee, 500-step counter, safari-only balls and bait/rock,
Fuchsia Gym with Koga, Soul Badge) → Route 18 → Cinnabar
Island (+Pokemon Mansion ruin: wild encounters on burnt floors, MEWTWO slot on
the top floor; Cinnabar Gym with Blaine, Volcano Badge) → Viridian Gym
(Giovanni, Earth Badge) → Route 22 → Indigo Plateau → Elite Four + Champion,
with seamless map-edge connections.
The remaining Kanto areas are planned stubs in `data/walkthrough.json` — the
engine already supports them via the same JSON schema.

Regenerate assets/data after changing generators:

```bash
python3 tools/gen_tiles.py . && python3 tools/gen_chars.py . && \
python3 tools/gen_trainers.py . && python3 tools/gen_pokemon_2.py . && \
python3 tools/validate_and_sheets.py . && python3 tools/gen_audio.py && \
python3 tools/maps_a.py && python3 tools/maps_b.py && python3 tools/maps_c.py && \
python3 tools/maps_d.py && python3 tools/maps_e.py && python3 tools/maps_f.py && \
python3 tools/maps_g.py && python3 tools/maps_h.py && python3 tools/maps_i.py && \
python3 tools/maps_j.py && python3 tools/maps_k.py
```
