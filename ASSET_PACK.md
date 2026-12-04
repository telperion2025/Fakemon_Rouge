# FakeMon Rouge — Asset Pack v1 (tiles, characters, full dex fallback set)

All assets are drawn programmatically as original pixel art in a classic handheld
style, per the design document §9.1 pipeline: indexed PNGs with per-asset
**16-color palettes** (Commodore Amiga 1200-grade), `gfx/` naming contract.
Slots 1–4 of every asset palette keep the classic 4-shade GB ramp
(#f8f8d8 / #a8b820 / #506820 / #102010); slots 5–16 are per-tileset materials,
per-species type-hue shade ramps, and per-character skin/cloth/hair/hat colors
(see `tools/gfxlib.py`). Nothing is extracted from any ROM or
copyrighted source; every pixel is computed by the included generator scripts.

## Palette (index 0 = transparent; slots 1–4 fixed GB shades)

| idx | hex |
|-----|-----|
| 1 (light) | #f8f8d8 |
| 2 (mid) | #a8b820 |
| 3 (dark) | #506820 |
| 4 (outline) | #102010 |
| 5–16 | per-asset material colors (see `PALETTES` in `tools/gen_tiles.py`, `ramp_palette`/`char_pal` in `tools/gfxlib.py`) |

## Contents

```
gfx/
  tilesets/{outworld...}.png        16x16 tiles, strip layout (see data/tilesets/*.json)
    overworld  32 tiles  grass, tall grass, flowers, path + all edge joins,
                        water (2 animation frames), sand, ledges, trees, forest,
                        boulder, rock wall, cave hole, sign, fence, pokeball
    town        9 tiles  walls, brick, roofs, ridge, window, door, mart/pokemon
                        center/gym signs
    interior   15 tiles  floors (wood/tile/carpet), wall, bookshelf, table,
                        PC, TV, bed, plant, mart shelf, counter, stairs, door mat,
                        mansion_floor (burnt ruin floor; encounter zone 'mansion')
    cave        6 tiles  floor x2, wall, rubble, water, ledge
  overworld/
    {character}.png                 sheet: rows = N/E/S/W, cols = stand/walk1/walk2
    {character}/{dir}_{frame}.png   individual 16x16 frames (E rendered as flipped W)
              30 characters: player, rival, mother, Oak, nurse, mart clerk,
              gym guide, youngster, lass, bug catcher, fisher, hiker, rocker,
              psychic, gentleman, officer, guard, twin, the 8 gym leaders,
              the 4 Elite Four (front sprites; back variants in gfx/battle/trainers)
  battle/
    front/{dex:03d}.png             56x56 front sprites, all 151 species
    back/{dex:03d}.png              56x56 back sprites, all 151 species
    trainers/{name}.png             56x56: player, rival, Oak, 8 gym leaders,
                                    4 Elite Four; *_back.png = seen-from-behind
data/
  tilesets/{name}.json             tilename -> column index in the strip
  species_spec.json                per-species design spec (archetype, scale,
                                   feature tokens) used by the fallback painter
_previews/                        contact sheets for eyeballing
tools/                            the generator scripts themselves (stdlib only,
                                   run e.g. `python3 gen_tiles.py out`)
```

## The dex fallback wave

Per §9, the 151 battle sprites here are the *silhouette-fallback wave*: original
stylised designs parameterised by `data/species_spec.json` (archetype e.g. quad,
biped, bird, serpent, fish, blob, ghost, crab, star, plus feature tokens such as
`ears_L`, `tail_flame`, `shell`, `wings_l`). Upgrading any species to the
hand-pixelled 1:1 recreation is pure data work: drop the new PNGs at
`gfx/battle/{front,back}/{dex:03d}.png`; no code change needed. The validation
script (`validate_and_sheets.py`) re-checks the full contract:
every species front+back present, 8-bit indexed, <=16-colour palette, 56x56.

## Regenerating

```
python3 gen_tiles.py out
python3 gen_chars.py out
python3 tools/gen_pokemon.py out     (module: gen_pokemon.py + gen_pokemon_2.py)
python3 gen_trainers.py out
python3 validate_and_sheets.py out
```
