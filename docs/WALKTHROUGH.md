# FakeMon Rouge — Walkthrough & progress checklist

A checkable playthrough of the implemented slice. Tick each box as you verify
it in the real game (`python3 main.py`); the **Auto** column points at the
headless test that proves the same step, and **Frames** points at captured
screenshots in `docs/screenshots/walkthrough/` (see `walkthrough_log.txt` for
the tick/map/position of each frame).

## Running the game

```bash
python3 main.py          # windowed, 160x144 Game Boy screen scaled x4
python3 -m pytest tests/ -q   # headless verification (61 tests)
```

| Action | Keys |
|--------|------|
| Move | Arrow keys or WASD (hold **X** = run) |
| A (confirm / talk) | **Z** or **Enter** |
| B (cancel / back) | **X** or **Backspace** |
| START (menu) | **M** |
| SELECT | **Shift** or **Tab** |
| Type a name | letter keys, Backspace deletes, Enter confirms |

## 1. Boot & title — [ ] — Auto: `test_render_smoke`, `test_ui_visibility` — Frames: f0001–f0002

- [ ] Game boots to the title screen; `FAKEMON ROUGE` logo and the version
      line at the bottom are fully on screen (nothing cut off)
- [ ] `PRESS START` blinks; pressing START (M/Enter) opens NEW GAME / CONTINUE
- [ ] Name entry: type your name, Backspace edits, Enter confirms; the typed
      name shows inside the box

## 2. Player's house, Pallet Town — [ ] — Auto: `test_full_playthrough` — Frames: f0001–f0019

- [ ] You start in your house in Pallet Town; room tiles, table, TV, bed render
- [ ] START menu opens over the map: DEX / FAKEMON / BAG / (name) / SAVE /
      OPTION, all labels fully readable, B or START closes it
- [ ] Talk to Mom: dialogue box appears at the bottom, text scrolls line by
      line, A advances, B/after-lines closes
- [ ] Walk out the front door: **no black/blank gap** around the map edges;
      the `PALLET TOWN` name toast appears top-left
- [ ] Signposts (e.g. the lab sign) are solid tiles; facing one + A reads it
- [ ] Map seams: walking off the north edge of Pallet crosses into Route 1
      seamlessly — no black bars, path lines up, sprite stays centered

## 3. Oak's Lab — starter & rival — [ ] — Auto: `test_full_playthrough`, `test_review_fixes::test_rival_no_battle_before_starter` — Frames: f0020–f0062

- [ ] Enter the lab (NE building in Pallet); the three starter balls are
      visible on the table (no blank squares)
- [ ] Talk to Oak (top middle): intro text
- [ ] Talk to the rival **before** picking a ball: he talks, **no battle**
      (previously this instantly blacked you out)
- [ ] Examine a ball on the table: starter choice menu, pick one
- [ ] Rival battle starts automatically: FIGHT → pick a move → win;
      EXP gain + level-up text work
- [ ] Leave the lab; the exit warps you back to Pallet

## 4. Route 1 — wild battles & catching — [ ] — Auto: `test_full_playthrough` — Frames: f0063–f0094

- [ ] Walk north into the tall grass: a wild battle can trigger
      (wild intro: "Wild X appeared!")
- [ ] Battle menu: FIGHT / BAG / FAKEMON / RUN — all four labels inside the box
- [ ] FIGHT → move list (2 columns) fits the box; PP shown; pick best move
- [ ] BAG → throw a POKE BALL at a weakened wild mon → catch sequence
      (wobble… gotcha!), FAKEDEX registers it, party grows
- [ ] RUN from a wild battle works; RUN from a trainer battle says "Can't escape!"
- [ ] Pick up the item ball on Route 1 (sparkles on the ground); after pickup
      the ground tile shows through (no hole)
- [ ] If your party faints: "X blacked out!" and you wake in front of your
      house (or the last FAKEMON CENTER you healed at), money halved

## 5. Viridian City — mart errand, center, gate — [ ] — Auto: `test_full_playthrough` — Frames: f0087–f0114

- [ ] Enter Viridian (north of Route 1); buildings, signs, NPCs render
- [ ] FAKEMON MART: counter row renders; talk to the clerk behind the counter:
      greeting → shop menu BUY/SELL/QUIT; buy a POTION (money decreases);
      he gives you OAK'S PARCEL (first visit)
- [ ] FAKEMON CENTER: talk to the nurse → party healed (HP/PP restored);
      this sets your respawn point; PC access works (store/withdraw)
- [ ] The old man blocks the north gate until you deliver the parcel and get
      the FAKEDEX

## 6. Back to Oak — FAKEDEX — [ ] — Auto: `test_full_playthrough`

- [ ] Deliver the parcel to Oak in the lab → FAKEDEX + TOWN MAP items;
      the old man in Viridian moves aside (north gate open → Route 2)

## 7. Pewter City & Gym — Boulder Badge — [ ] — Auto: `test_full_playthrough` — Frames: f0115–f0133

- [ ] Route 2 → Viridian Forest → Pewter City (seamless edges, forest tiles)
- [ ] Pewter Gym: battle the youngster trainer (sightline exclamation "!"),
      then BROCK → **BOULDER BADGE** + TM34
- [ ] Badge count shows in START → (name) stats

## 8. Route 3 → Mt. Moon → Route 4 → Cerulean City — Cascade Badge — [ ] — Auto: `test_full_playthrough` — Frames: f0144–f0178

- [ ] Route 3, Mt. Moon (cave tiles, item balls, trainers), Route 4
- [ ] Cerulean City: mart (bigger stock), center, bike-shop NPC dialogue
- [ ] Cerulean Gym: trainer + MISTY → **CASCADE BADGE** + TM11
- [ ] South exit from Cerulean crosses seamlessly into ROUTE 5 (no black bars)

## 9. Route 5 → Underground Path → Route 6 → Vermilion City — [ ] — Auto: `test_full_playthrough` — Frames: f0179–f0337

- [ ] Route 5: tall grass battles, sightline LASS battle, entrance house at the south end
- [ ] Underground Path: cave tiles, both ends warp back out (Route 5 west / Route 6 east),
      ether ball, hidden item, two NPCs
- [ ] Route 6: trainers, south seam crosses seamlessly into VERMILION CITY
- [ ] Vermilion City: mart (bigger stock incl. Repels), center, fan club, houses,
      harbor + pier, signs; hidden item near the edge

## 10. S.S. Anne — HM01 Cut — [ ] — Auto: `test_full_playthrough` — Frames: f0338–f0364

- [ ] Board the S.S. ANNE from the pier (top-right of Vermilion); gangway warps back
- [ ] Battle the SAILOR / YOUNGSTER on deck (sightline "!")
- [ ] Talk to the CAPTAIN in his cabin → **HM01 (CUT)**; PP Up ball on deck

## 11. Vermilion Gym — Thunder Badge — Route 11 — [ ] — Auto: `test_full_playthrough` — Frames: f0365–f0412

- [ ] Vermilion Gym: youngster trainer (sightline), then **LT. SURGE** →
      **THUNDER BADGE** + TM24 (Thunderbolt)
- [ ] East seam from Vermilion crosses seamlessly into ROUTE 11 (trainers, grass,
      sign pointing on toward Route 12 / Lavender)

## 12. Route 12 → Lavender Town → Pokémon Tower — [ ] — Auto: `test_full_playthrough` — Frames: f0462–f1097

- [ ] Route 11 east seam crosses seamlessly into ROUTE 12 (trainers, grass,
      signs); Route 12 south seam into LAVENDER TOWN
- [ ] Lavender Town: mart, center, houses (incl. Mr. Fuji), tower sign, hidden item
- [ ] POKEMON TOWER (north building): channeler trainers (sightline "!"),
      Elixer + Rare Candy balls, MAROWAK spirit sign, and **RIVAL at the top**
      (scripted battle → `rival4_done`); exit warp back to Lavender

## 13. Route 10 → Rock Tunnel → Route 9 → Cerulean City — [ ] — Auto: `test_full_playthrough` — Frames: f1098–f1249

- [ ] Lavender Town south seam crosses seamlessly into ROUTE 10 (hiker +
      youngster sightline trainers, electric-type grass, Great Ball hidden item)
- [ ] Route 10 south cave mouth warps into ROCK TUNNEL (west end)
- [ ] Rock Tunnel: cave encounters (Zubat/Geodude/Machop/Onix), sightline
      trainers (scripted corridor battle → `rta_done`), Full Restore + Great
      Ball item balls, hidden Ether/Super Potion, east mouth warps to Route 9
- [ ] ROUTE 9 corridor (bug catcher + youngster, grass, signs); west seam
      back into CERULEAN CITY (east exit) — closes the loop

## 14. Route 8 → Celadon City → Celadon Gym — [ ] — Auto: `test_full_playthrough` — Frames: f1250–f1559

- [ ] Backtrack Cerulean → Route 9 → Rock Tunnel → Route 10 → Lavender Town
      (trainer flags already set, no re-battles; wild encounters suppressed on
      the scripted cave corridor)
- [ ] Lavender east seam crosses seamlessly into ROUTE 8 (2 sightline trainers,
      grass, signs, hidden Ether); Route 8 east seam into CELADON CITY
- [ ] Celadon City: department store mart, center, houses (game corner), gym sign,
      hidden PP Up
- [ ] CELADON GYM: 2 sightline trainers (lass/beauty), then **ERIKA** →
      **RAINBOW BADGE** + TM19; exit warp back to Celadon

## 15. Route 7 → Saffron City → Saffron Gym — [ ] — Auto: `test_full_playthrough` — Frames: f1560–f2055

- [ ] Celadon east seam crosses seamlessly into ROUTE 7 (2 sightline trainers,
      grass, signs, hidden Ultra Ball); Route 7 east seam into SAFFRON CITY
- [ ] Saffron City: mart, center, house, SILPH CO. tower (1F lobby → 2F with
      LIFT KEY → 3F lab: scientist gives the CARD KEY, ULTRA BALLs → top floor
      gate locked until `got_card_key`, GIOVANNI boss → `giovanni_silph_defeated`
      → PRESIDENT gives the MASTER BALL), signs, hidden Full Heal, officer NPC
      foreshadowing Team Rocket
- [ ] SAFFRON GYM: 2 psychic sightline trainers, then **SABRINA** → **MARSH
      BADGE** + TM46 (earned in the scripted run; in `data/walkthrough.json` the
      gym stays a planned `saffron_gym` area after Fuchsia so implemented badges
      keep following `badges_order`); exit warp back to Saffron

## 16. Route 16 → Route 17 (Cycling Road) → Fuchsia City → Fuchsia Gym — [ ] — Auto: `test_full_playthrough` — Frames: f2056–f2216

- [ ] Celadon south seam into ROUTE 16 (2 sightline trainers, grass, hidden
      Great Ball); Route 16 south seam into ROUTE 17 CYCLING ROAD (2 biker
      sightline trainers, grass, hidden Max Ether); Route 17 south seam into
      FUCHSIA CITY
- [ ] Fuchsia City: mart, center, house, SAFARI ZONE lobby (zone itself is a
      later leg), signs, hidden Safari Balls
- [ ] FUCHSIA GYM: 2 ninja sightline trainers, then **KOGA** → **SOUL BADGE**
      + TM06 (Toxic); exit warp back to Fuchsia

## 17. Route 18 → Cinnabar Island → Cinnabar Gym — [ ] — Auto: `test_full_playthrough` — Frames: f2217–f2743

- [ ] Fuchsia east seam into ROUTE 18 sea route (2 swimmer sightline trainers,
      grass, signs, hidden Max Potion); Route 18 east seam into CINNABAR ISLAND
- [ ] Cinnabar Island: mart, center, house, POKEMON MANSION (1F → 2F burglar +
      scientist → top floor; burnt `mansion_floor` tiles are a wild-encounter
      zone, top floor can spawn MEWTWO L70 - caught in the scripted run with the
      Silph MASTER BALL), signs, hidden Full Restore
- [ ] CINNABAR GYM: 2 super-nerd sightline trainers, then **BLAINE** →
      **VOLCANO BADGE** + TM38 (Fire Blast); exit warp back to Cinnabar
- [ ] Also flips `saffron_gym` (Sabrina/Marsh) to implemented in
      `data/walkthrough.json` — the gym was already built and fought in section
      15 — so the volcano badge keeps the `badges_order` prefix invariant

## 18. Viridian Gym — [ ] — Auto: `test_full_playthrough` — Frames: f2744–f3127

- [ ] Viridian City gym door gate opens with the 7th badge (volcano); lobby
      north door warps into the real VIRIDIAN GYM (engine fix: scripted `warp`
      op now releases the input block — the runner survived `load_map`)
- [ ] VIRIDIAN GYM: 2 cooltrainer sightline trainers, then **GIOVANNI** →
      **EARTH BADGE** + TM26 (Earthquake), `earth_badge` flag set; exit back
      through lobby to the city

## 19. Route 22 → Indigo Plateau → Elite Four → Champion — [ ] — Auto: `test_full_playthrough` — Frames: f3128–f3328

- [ ] Viridian east seam into ROUTE 22; gate guard blocks the 1-wide corridor
      until the EARTH BADGE flag is set (steps aside via `move_npc`); 1 sightline
      trainer, grass, hidden Full Restore
- [ ] Route 22 east seam into INDIGO PLATEAU: center, house, ELITE FOUR building
- [ ] ELITE FOUR HALL: LORELEI → BRUNO → AGATHA → LANCE (each steps aside after
      losing), then the CHAMPION (rival) battle at the top; scripted run uses a
      scripted L100 lead for determinism; run ends with all 8 badges +
      `champion_defeated`, flags=27

## 20. Systems — [ ] — Auto: `test_menu_input`, `test_ui_audit`, `test_review_fixes::test_no_text_outside_buffer`

- [ ] Every menu: text stays inside the 160×144 screen (regression-tested)
- [ ] B always closes a menu; D-pad auto-repeats, A/B/START fire once per tap
- [ ] SAVE from the START menu; CONTINUE from the title restores party, bag,
      badges, position (versioned atomic save file)
- [ ] OPTIONS: text speed, battle anim, sound, palette, Nostalgia (Gen-1
      damage math), reusable TMs
- [ ] Pokedex lists seen/caught counts; party screen shows HP bars with
      Gen-1 color thresholds; PC boxes hold 20 per box

## Automated progress tracker

| Milestone | Test | Status |
|-----------|------|--------|
| Full scripted run house→Champion (all 8 badges, Safari + HM legs) | `tests/test_playthrough.py::test_full_playthrough` | passing (90/90 suite) |
| HM field use (Cut/Strength/Flash/Fly/Surf) | `tests/test_hm_field.py` | passing |
| In-game trades (data/trades.json, 'trade' op) | `tests/test_trades.py` + `test_trades_data` | passing |
| Silph Co. tower + Pokemon Mansion (stairs, CARD KEY gate, Giovanni, Master Ball, MEWTWO catch) | `tests/test_silph_mansion.py` + playthrough legs | passing |
| Safari Zone + EXP. ALL (fee/steps/balls, battle rules, bait/rock) | `tests/test_safari_expall.py` | passing |
| Battle animations (slide/lunge/flash/faint/ball/HP tick) | `tests/test_battle_anim.py` | passing |
| Walkthrough encoded as data | `tests/test_data_validation.py::test_walkthrough_data` (`data/walkthrough.json`) | passing |
| Frame capture of the run | `tools/capture_walkthrough.py` → `docs/screenshots/walkthrough/` | 4116 frames + log |
| Text always on screen | `test_review_fixes.py::test_no_text_outside_buffer` | passing |
| No blank map cells / item balls on ground | `test_review_fixes.py::test_no_blank_map_cells` | passing |
| Whiteout respawn at home/last center | `test_review_fixes.py::test_whiteout_respawn_at_home`, `test_heal_records_last_center` | passing |
| Rival waits until you have a FAKEMON | `test_review_fixes.py::test_rival_no_battle_before_starter` | passing |

Regenerate the frame capture after any visual change:

```bash
python3 tools/capture_walkthrough.py docs/screenshots/walkthrough 10
```

## Known limits of this slice (see README "Playable slice")

- The scripted run now completes the whole walkthrough: all 8 gym badges plus
  the Elite Four and Champion; **every area in `data/walkthrough.json` is
  implemented**, including the Silph Co. tower (CARD KEY gate, GIOVANNI boss,
  MASTER BALL reward) and the Pokemon Mansion (wild encounters on burnt floors,
  MEWTWO catchable on the top floor). Remaining known limit: map-name toast is
  fixed 2 s
- In-game trades (`data/trades.json` + the 'trade' script op): trader NPCs in
  Cerulean/Vermilion/Celadon/Fuchsia houses swap a wanted species for their
  offer mon (new OT, traded flag, pokedex updated). Covered by
  `tests/test_trades.py` + the scripted playthrough (Machop->Abra in Cerulean)
- HM field use (`OverworldScene.use_hm`, badge-gated via badges.json 'hm' links,
  requires a party mon knowing the move): HM01 CUT fells trees to stumps,
  HM04 STRENGTH moves boulders aside, HM05 FLASH lights dark cave maps
  (tile-light radius otherwise), HM02 FLY warps to visited towns (recorded in
  `state.vars['fly_towns']`), HM03 SURF gates water. Cut/Strength persist via
  `cut|map|x|y` / `str|map|x|y` flags, Flash via `flashed|map`. HM handouts:
  HM01 S.S. Anne captain, HM05 Viridian old man, HM02 Mr. Fuji, HM03+HM04
  Fuchsia house. Covered by `tests/test_hm_field.py` + the scripted playthrough
- Safari Zone (`safari_zone` map + gate lobby): ¥500 entry buys 500 steps + 30
  SAFARI BALLS (persistent `state.vars['safari_steps']`); each step in the zone
  burns one; at 0 steps or 0 balls the Safari Game ends and warps you back.
  Battles there allow only SAFARI BALLs and no running. BAIT/ROCK items modify
  the catch rate (x1.5 / x0.5). EXP. ALL item (Celadon Dept. Store) shares half
  EXP with benched party members. Script ops added: `if_money`, `take_money`,
  `if_var_eq`, `set_state_var`, `add_state_var`. Covered by
  `tests/test_safari_expall.py` and the scripted playthrough
- Silph Co. tower + Pokemon Mansion interiors (`tools/maps_g.py`, `tools/maps_i.py`):
  multi-floor stair warps, event-gated stairs (`event` warp + `card_gate` script),
  the new `interior:mansion_floor` tile (props.encounter = 'mansion') for indoor
  wild battles. Covered by `tests/test_silph_mansion.py` + the scripted playthrough
- Battle animations (BATTLE ANIM option, `battle/engine.py`): entry slide-in,
  attack lunge, white hit-flash + shake on the target, faint sink, pokeball
  throw/wobble, HP bars tick down to the real value. They run concurrently with
  text and never block message advance (scripted-run tick budget unchanged).
  Covered by `tests/test_battle_anim.py`
