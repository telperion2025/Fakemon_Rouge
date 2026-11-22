# Scripted walkthrough — frame every 10 ticks

137 frames (`f0001.png` … `f0137.png`, 480x432 = 160x144 buffer at 3x) captured
while running the scripted headless playthrough
(`tests/test_playthrough.py::test_full_playthrough`) via
`tools/capture_walkthrough.py` (seed 1234, deterministic).

`walkthrough_log.txt` maps each frame to tick / scene / map / position / battle
phase. Route covered: player house -> Pallet Town -> Oak's lab -> starter choice
-> rival battle -> Route 1 wild battle + catch -> all map-connection crossings
-> Viridian mart errand -> parcel delivery to Oak -> Pewter Gym -> Brock ->
BOULDER BADGE (run ends with `badges=['boulder'] caught=2`).

Regenerate with:

```bash
python3 tools/capture_walkthrough.py docs/screenshots/walkthrough 10
```
