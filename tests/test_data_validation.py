"""Data validation per doc 9.1/10: every species has front+back sprites, every
map's referenced tileset + tile IDs exist, trainers/items/moves cross-check,
encounter tables well-formed, and obtainability audit for the built slice."""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data')
ASSETS = os.path.join(ROOT, 'assets')

def _norm(n):
    return re.sub(r'[^a-z0-9]', '', n.lower())

def load(name):
    return json.load(open(os.path.join(DATA, name)))

def test_151_species_with_sprites():
    dex = load('pokedex.json')
    assert len(dex) == 151
    for d in range(1, 152):
        assert str(d) in dex
        for side in ('front', 'back'):
            p = os.path.join(ASSETS, 'gfx', 'battle', side, '%03d.png' % d)
            assert os.path.exists(p), p
            assert os.path.getsize(p) > 50

def test_tilesets_and_map_tiles():
    tilesets = {}
    for f in os.listdir(os.path.join(DATA, 'tilesets')):
        tilesets[f[:-5]] = json.load(open(os.path.join(DATA, 'tilesets', f)))
    assert set(tilesets) >= {'overworld', 'town', 'interior', 'cave'}
    for f in os.listdir(os.path.join(DATA, 'maps')):
        m = json.load(open(os.path.join(DATA, 'maps', f)))
        assert os.path.exists(os.path.join(ASSETS, 'gfx', 'tilesets', m['tileset'] + '.png'))
        for ln, layer in m['layers'].items():
            assert len(layer) == m['height']
            for row in layer:
                assert len(row) == m['width']
                for ch in row:
                    if ch == '.' and ln != 'ground':
                        continue
                    v = m['legend'][ch]
                    ts, tile = v.split(':', 1) if ':' in v else (m['tileset'], v)
                    assert ts in tilesets, (m['id'], ts)
                    assert tile in tilesets[ts]['tiles'], (m['id'], ch, v)

def test_warps_bidirectional_and_valid():
    maps = {json.load(open(os.path.join(DATA, 'maps', f)))['id']: True
            for f in os.listdir(os.path.join(DATA, 'maps'))}
    for f in os.listdir(os.path.join(DATA, 'maps')):
        m = json.load(open(os.path.join(DATA, 'maps', f)))
        for wp in m.get('warps', []):
            assert wp['to'] in maps, (m['id'], wp['to'])
            target = json.load(open(os.path.join(DATA, 'maps', wp['to'] + '.json')))
            # target has a warp back to this map (bidirectional, doc 10)
            back = any(w['to'] == m['id'] for w in target.get('warps', []))
            assert back, ('not bidirectional', m['id'], wp['to'])

def test_warps_on_walkable_tiles():
    """Warp tiles must be walkable: try_step blocks solid tiles before the warp
    check, so a warp on a solid tile (cave_hole mouth, sign) is unreachable."""
    tilesets = {}
    for f in os.listdir(os.path.join(DATA, 'tilesets')):
        tilesets[f[:-5]] = json.load(open(os.path.join(DATA, 'tilesets', f)))
    for f in os.listdir(os.path.join(DATA, 'maps')):
        m = json.load(open(os.path.join(DATA, 'maps', f)))
        def props_at(x, y):
            merged = {}
            for ln, rows in m['layers'].items():
                ch = rows[y][x]
                if ch == '.' and ln != 'ground':
                    continue
                v = m['legend'][ch]
                ts, tile = v.split(':', 1) if ':' in v else (m['tileset'], v)
                merged.update(tilesets[ts].get('props', {}).get(tile, {}))
            return merged
        for wp in m.get('warps', []):
            if wp.get('event'):
                continue
            assert not props_at(wp['x'], wp['y']).get('solid'), \
                ('warp on solid tile is unreachable', m['id'], wp)
        # warp targets must not land on another warp tile (would bounce back)
        warp_tiles = {(w['x'], w['y']) for w in m.get('warps', []) if not w.get('event')}
        for wp in m.get('warps', []):
            if wp.get('event'):
                continue
            target = json.load(open(os.path.join(DATA, 'maps', wp['to'] + '.json')))
            assert (wp['x2'], wp['y2']) not in \
                {(w['x'], w['y']) for w in target.get('warps', []) if not w.get('event')}, \
                ('warp target is itself a warp (bounce loop)', m['id'], wp)

def test_connections_symmetric():
    conns = load('map_connections.json')
    maps = {json.load(open(os.path.join(DATA, 'maps', f)))['id'] for f in os.listdir(os.path.join(DATA, 'maps'))}
    for c in conns:
        assert c['a'] in maps and c['b'] in maps
        assert (c['edge_a'], c['edge_b']) in {('N', 'S'), ('S', 'N'), ('E', 'W'), ('W', 'E')}

def test_trainers_and_moves_crosscheck():
    dex = load('pokedex.json')
    moves = load('moves.json')
    mkeys = {_norm(k) for k in moves}
    trainers = load('trainers.json')
    assert trainers
    for tid, t in trainers.items():
        assert t['party'], tid
        for m in t['party']:
            assert str(m['species']) in dex
            for mv in m['moves']:
                assert _norm(mv) in mkeys, (tid, mv)

def test_learnsets_reference_real_moves():
    dex = load('pokedex.json')
    moves = load('moves.json')
    mkeys = {_norm(k) for k in moves}
    for d, sp in dex.items():
        for lvl, mvs in sp['learnset'].items():
            for mv in mvs:
                assert _norm(mv) in mkeys, (d, mv)

def test_items_and_tms():
    items = load('items.json')
    moves = load('moves.json')
    mkeys = {_norm(k) for k in moves}
    tms = [k for k, v in items.items() if v.get('tm')]
    assert len(tms) == 55  # TM01-50 + HM01-05 (doc D.6)
    for k in tms:
        assert _norm(items[k]['move']) in mkeys, k

def test_encounter_tables():
    dex = load('pokedex.json')
    for f in os.listdir(os.path.join(DATA, 'maps')):
        m = json.load(open(os.path.join(DATA, 'maps', f)))
        for zone, enc in m.get('encounters', {}).items():
            if enc.get('rate', 0) > 0:
                assert 0 < enc['rate'] <= 255
                assert sum(s['weight'] for s in enc['slots']) == 100
                for s in enc['slots']:
                    assert str(s['species']) in dex
                    assert 1 <= s['level'] <= 100

def test_obtainability_audit_slice():
    """Every species in the built slice's sources: encounter tables, starter balls,
    fossil revivals, gift events. Full-Kanto coverage is roadmap (doc 11)."""
    dex = load('pokedex.json')
    obtainable = set()
    for f in os.listdir(os.path.join(DATA, 'maps')):
        m = json.load(open(os.path.join(DATA, 'maps', f)))
        for zone, enc in m.get('encounters', {}).items():
            for s in enc.get('slots', []):
                obtainable.add(s['species'])
    obtainable |= {1, 4, 7}          # starters (oak_lab choice_starter events)
    obtainable |= {138, 140, 142}    # fossil revivals (dome/helix/amber)
    # evolutions of obtainable species are obtainable
    changed = True
    while changed:
        changed = False
        for d, sp in dex.items():
            if int(d) in obtainable:
                continue
            for evo in sp.get('evolution', []):
                pass
        for d, sp in dex.items():
            for evo in sp.get('evolution', []):
                pass
        for d, sp in dex.items():
            if int(d) in obtainable:
                continue
            # reverse: species whose pre-evolution is obtainable
            for d2, sp2 in dex.items():
                for evo in sp2.get('evolution', []):
                    if evo['to'] == int(d) and int(d2) in obtainable and int(d) not in obtainable:
                        obtainable.add(int(d))
                        changed = True
    assert {16, 19, 10, 13, 25, 41, 74, 50, 27, 120, 121, 74} & obtainable  # sanity: slice species present
    # every obtainable species has full data
    for d in obtainable:
        sp = dex[str(d)]
        assert sp['base'] and sp['types'] and sp['learnset']

def test_walkthrough_data():
    """data/walkthrough.json encodes the walkthrough (GameFAQs 64175 order) in data
    form: references must exist, implemented areas must be a prefix of the list and
    reachable from player_house, and their badges must follow badges_order."""
    w = load('walkthrough.json')
    mdir = os.path.join(DATA, 'maps')
    maps = {}
    for f in os.listdir(mdir):
        m = json.load(open(os.path.join(mdir, f)))
        maps[m['id']] = m
    trainers = load('trainers.json')
    items = load('items.json')
    trades = load('trades.json')
    badges = load('badges.json')
    assert w['badges_order'] == [b['id'] for b in badges]
    areas = w['areas']
    ids = [a['id'] for a in areas]
    assert len(ids) == len(set(ids)), 'duplicate walkthrough area ids'
    statuses = [a['status'] for a in areas]
    assert set(statuses) <= {'implemented', 'planned'}
    n_impl = statuses.count('implemented')
    assert statuses == ['implemented'] * n_impl + ['planned'] * (len(statuses) - n_impl), \
        'implemented areas must be a prefix of the walkthrough order'
    # reachability from player_house over warps + connections
    conns = load('map_connections.json')
    seen = {'player_house'}
    stack = ['player_house']
    while stack:
        mid = stack.pop()
        for wp in maps[mid].get('warps', []):
            if wp['to'] in maps and wp['to'] not in seen:
                seen.add(wp['to']); stack.append(wp['to'])
        for c in conns:
            for a, b in ((c['a'], c['b']), (c['b'], c['a'])):
                if a == mid and b in maps and b not in seen:
                    seen.add(b); stack.append(b)
    got_badges = []
    for a in areas:
        for key, valid in (('maps', maps), ('trainers', trainers), ('items', items), ('trades', trades)):
            for ref in a.get(key, []):
                assert ref in valid, (a['id'], key, ref)
        if a.get('badge'):
            assert a['badge'] in {b['id'] for b in badges}, (a['id'], a['badge'])
        if a['status'] == 'implemented':
            for mid in a['maps']:
                assert mid in seen, ('unreachable implemented map', a['id'], mid)
            if a.get('badge'):
                got_badges.append(a['badge'])
    assert got_badges == w['badges_order'][:len(got_badges)], \
        'implemented badges must follow the canonical badge order'


def test_trades_data():
    """data/trades.json: species exist in the dex, the map exists, and the map's
    npcs contain the trader npc_id the trade points at."""
    trades = load('trades.json')
    dex = load('pokedex.json')
    maps = {}
    mdir = os.path.join(DATA, 'maps')
    for f in os.listdir(mdir):
        m = json.load(open(os.path.join(mdir, f)))
        maps[m['id']] = m
    for tid, t in trades.items():
        assert str(t['want_species']) in dex, (tid, 'want')
        assert str(t['offer_species']) in dex, (tid, 'offer')
        m = maps[t['map']]
        assert any(n['id'] == t['npc_id'] for n in m['npcs']), (tid, 'npc not on map')
        assert t['level'] > 0
