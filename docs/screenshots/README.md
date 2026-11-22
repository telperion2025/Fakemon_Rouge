# Verification screenshots

Captured headlessly from the real game loop (160x144 buffer scaled 4x), one per
bug fixed. All are current `main` behavior unless marked "was".

| File | Verifies |
|------|----------|
| `01_title.png` | Title screen: centered logo/text, no crash on ENTER |
| `02_name_entry.png` | Name entry: typed text visible in the box |
| `03_overworld_player_house.png` | Overworld render: room tiles, player sprite, map-name toast |
| `04_dialogue_over_map.png` | Dialogue box renders over the map (stack render), dark text on light box |
| `05_talk_to_mom_text_visible.png` | Talking to the NPC in the first room: readable text, map visible behind |
| `06_battle_wild.png` | Wild battle: sprites, HP boxes, intro text |
| `07_pallet_door_exit_no_black.png` | Stepping out the door: no black gap columns (SRCALPHA composed maps) |
| `08_seam_before.png` / `09_seam_after_crossing.png` | Seamless Pallet -> Route 1 crossing: sprite stays centered, path aligns |
| `10_route1_inside.png` / `11_route1_west_trees.png` | Route 1 interior and west tree border: no black voids, trees correct |
| `12_route2_frame0.png` / `13_route2_frame1_was_flickering.png` | Two animation frames of Route 2 *before* the fix (grass/path flickered; 1392 px changed) |
| `14_route2_fixed_path_edges.png` | After the fix: static grass, path edge-join borders |
| `15_pallet_fixed.png` / `16_viridian_fixed.png` | Town maps after the fix: no title-text bleed-through, no black areas |
| `17_cerulean_water_anim.png` | Cerulean water still animates (water is the only animated tile now) |

Regenerate/verify any time with: `python3 -m pytest tests/ -q` (46 tests,
including pixel-level assertions for text visibility, black-pixel absence at
seams, seam coordinate consistency, and water-only animation).
