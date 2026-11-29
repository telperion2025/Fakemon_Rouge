"""Tilemap loading, collision layers, warps, encounter tables (doc 4.2).
One map = one JSON. Tiles are 16x16; tile behaviour comes from
data/tilesets/{tileset}.json props. Pre-rendered to a surface once per map
load (doc 4.3); only animated tiles are redrawn per frame."""
import os
import pygame
from engine.spritesheet import load_image
from engine.renderer import TILE

ANIM = {'water1': 'water2'}   # Gen 1 only animates water; grass/path stay static
SKIP_TILES = {'pokeball'}  # drawn dynamically from the items list
# ground tiles that auto-join with edge tiles at group boundaries (path edges)
JOIN_GROUPS = {'path': 'path', 'path2': 'path', 'sand': 'sand'}
EDGE_SIDES = ('N', 'S', 'W', 'E')

class Tileset:
    def __init__(self, data, name):
        self.name = name
        self.tsdef = data.tilesets[name]
        self.img = load_image(data.gfx('tilesets', name + '.png'))
        self.tiles = self.tsdef["tiles"]
        self.props = self.tsdef.get("props", {})

    def surface(self, tile_name):
        i = self.tiles[tile_name]
        return self.img.subsurface(pygame.Rect(i * TILE, 0, TILE, TILE)).copy()

class GameMap:
    def __init__(self, data, map_id):
        self.data = data
        self.mdef = data.maps[map_id]
        self.id = map_id
        self.name = self.mdef['name']
        self.w, self.h = self.mdef['width'], self.mdef['height']
        self.legend = self.mdef['legend']
        self.tileset_name = self.mdef['tileset']
        self._ts_cache = {}
        self.layers = {ln: self._parse(layer, ln) for ln, layer in self.mdef['layers'].items()}
        self.warps = self.mdef.get('warps', [])
        self.events = self.mdef.get('events', [])
        self.items = self.mdef.get('items', [])
        self.hidden = self.mdef.get('hidden', [])
        self.encounters = self.mdef.get('encounters', {})
        self.scripts = self.mdef.get('scripts', {})
        self.npcs_def = self.mdef.get('npcs', [])
        self._surface = None
        self._anim_tiles = []  # (x, y, ts_name, tile_a, tile_b)

    def _parse(self, rows, layer='ground'):
        grid = []
        for y, row in enumerate(rows):
            line = []
            for x, ch in enumerate(row):
                if ch == '.' and layer != 'ground':
                    line.append(None)
                    continue
                v = self.legend.get(ch)
                assert v, (self.id, ch)
                if ':' in v:
                    ts, tile = v.split(':', 1)
                else:
                    ts, tile = self.tileset_name, v
                line.append((ts, tile))
            grid.append(line)
        return grid

    def tileset(self, name):
        if name not in self._ts_cache:
            self._ts_cache[name] = Tileset(self.data, name)
        return self._ts_cache[name]

    def tile_at(self, layer, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.layers[layer][y][x]
        return None

    def props_at(self, x, y):
        """Merged tile props over all layers at (x,y)."""
        merged = {}
        for ln in self.layers:
            t = self.tile_at(ln, x, y)
            if t:
                merged.update(self.tileset(t[0]).props.get(t[1], {}))
        return merged

    def set_tile(self, layer, x, y, tile_name):
        if not (0 <= x < self.w and 0 <= y < self.h):
            return False
        if layer not in self.layers:
            return False
        ts_name = self.tileset_name
        cur = self.layers[layer][y][x]
        if cur is not None:
            ts_name = cur[0]
        self.layers[layer][y][x] = (ts_name, tile_name)
        self._surface = None
        return True

    def solid(self, x, y):
        p = self.props_at(x, y)
        return bool(p.get('solid'))

    def encounter_zone(self, x, y):
        p = self.props_at(x, y)
        z = p.get('encounter')
        if z:
            enc = self.encounters.get(z)
            if enc and enc.get('rate', 0) > 0:
                return enc
        return None

    def warp_at(self, x, y):
        for wp in self.warps:
            if wp['x'] == x and wp['y'] == y:
                return wp
        p = self.props_at(x, y)
        if p.get('door') or p.get('stairs') or p.get('warp_hole'):
            for wp in self.warps:
                if wp['x'] == x and wp['y'] == y:
                    return wp
        return None

    def event_at(self, x, y, trigger='interact'):
        for e in self.events:
            if e['x'] == x and e['y'] == y and e.get('trigger', 'interact') == trigger:
                return e
        return None

    def item_at(self, x, y):
        for it in self.items:
            if it['x'] == x and it['y'] == y:
                return it
        return None

    def hidden_at(self, x, y):
        for it in self.hidden:
            if it['x'] == x and it['y'] == y:
                return it
        return None

    def _connected_edges(self):
        """Sides of this map that have a seamless connection (no edge fringe)."""
        out = set()
        for c in self.data.connections:
            if c['a'] == self.id:
                out.add(c['edge_a'])
            if c['b'] == self.id:
                out.add(c['edge_b'])
        return out

    def _edge_tile(self, x, y, ts_name, tile):
        """Auto edge-join: ground cells at a group boundary get the matching
        edge tile from the tileset (path_edge_N, _NE, _NS, ...). Cells on a
        connected map edge keep the plain tile so paths continue seamlessly."""
        grp = JOIN_GROUPS.get(tile)
        if grp != 'path':
            return tile
        conn = self._connected_edges()
        sides = ''
        for d, (dx, dy) in (('N', (0, -1)), ('S', (0, 1)), ('W', (-1, 0)), ('E', (1, 0))):
            if d in conn:
                continue
            nt = self.tile_at('ground', x + dx, y + dy)
            if not (nt and JOIN_GROUPS.get(nt[1]) == grp):
                sides += d
        if not sides:
            return tile
        key = 'path_edge_' + sides
        ts = self.tileset(ts_name)
        if key in ts.tiles:
            return key
        return tile

    def render_surface(self):
        """Pre-render ground+objects+overlay to one surface (doc 4.3)."""
        if self._surface:
            return self._surface
        surf = pygame.Surface((self.w * TILE, self.h * TILE), pygame.SRCALPHA)
        self._anim_tiles = []
        for ln in ('ground', 'objects', 'overlay'):
            if ln not in self.layers:
                continue
            for y in range(self.h):
                for x in range(self.w):
                    t = self.layers[ln][y][x]
                    if not t:
                        continue
                    ts_name, tile = t
                    if ln == 'ground' and tile in JOIN_GROUPS:
                        tile = self._edge_tile(x, y, ts_name, tile)
                    if tile in SKIP_TILES and self.item_at(x, y):
                        continue   # item balls draw dynamically and vanish once taken;
                        # cells without an item entry (lab/gym balls) draw statically
                    ts = self.tileset(ts_name)
                    s = ts.surface(tile)
                    surf.blit(s, (x * TILE, y * TILE))
                    if tile in ANIM and ts.tiles.get(ANIM[tile]) is not None:
                        self._anim_tiles.append((x, y, ts_name, tile, ANIM[tile]))
        self._surface = surf
        return surf

    def draw_anim(self, surf_target, tick, cam_x=0, cam_y=0, off_x=0, off_y=0):
        """Redraw only the animated tiles (period 16 frames, doc 4.3)."""
        frame = (tick // 16) % 2
        for (x, y, ts_name, a, b) in self._anim_tiles:
            tile = b if frame else a
            ts = self.tileset(ts_name)
            surf_target.blit(ts.surface(tile), (off_x + x * TILE - cam_x, off_y + y * TILE - cam_y))

class World:
    """Composed view of the current map + edge-stitched neighbours (doc 4.2,
    map_connections.json): seamless rendering and walking across map edges."""
    def __init__(self, data):
        self.data = data
        self.maps = {}
        self.current = None
        self._composed = None

    def get_map(self, map_id):
        if map_id not in self.maps:
            self.maps[map_id] = GameMap(self.data, map_id)
        return self.maps[map_id]

    def set_current(self, map_id):
        self.current = map_id
        # keep the composed frame (and its coordinate system) when moving into
        # an already-stitched neighbour; only re-anchor when warping somewhere new
        c = self._composed
        if c is None or map_id not in c['origin']:
            self._composed = None

    def connections_for(self, map_id):
        out = []
        for c in self.data.connections:
            if c['a'] == map_id:
                out.append(('S' if False else c['edge_a'], c['b'], c['edge_b'], c['offset'], 'ab'))
            if c['b'] == map_id:
                out.append((c['edge_b'], c['a'], c['edge_a'], c['offset'], 'ba'))
        return out

    def composed(self):
        """Returns dict: surface, w, h (tiles), origin {map_id:(ox,oy)}, tile_owner 2D list."""
        if self._composed:
            return self._composed
        m = self.get_map(self.current)
        placed = {self.current: (0, 0)}
        order = [self.current]
        # place neighbours (depth 1)
        for (my_edge, other, other_edge, offset, direction) in self.connections_for(self.current):
            om = self.get_map(other)
            ox, oy = placed[self.current]
            mw, mh = m.w, m.h
            # connection offset: b_coord = a_coord + offset along the shared edge
            if direction == 'ab':   # current map is a; attach b at a_coord + offset
                if my_edge == 'S':   p = (ox - offset, oy + mh)
                elif my_edge == 'N': p = (ox - offset, oy - om.h)
                elif my_edge == 'E': p = (ox + mw, oy - offset)
                else:                p = (ox - om.w, oy - offset)
            else:                   # current map is b; attach a at b_coord - offset
                if my_edge == 'S':   p = (ox + offset, oy + mh)
                elif my_edge == 'N': p = (ox + offset, oy - om.h)
                elif my_edge == 'E': p = (ox + mw, oy + offset)
                else:                p = (ox - om.w, oy + offset)
            placed[other] = p
            order.append(other)
        minx = min(p[0] for p in placed.values())
        miny = min(p[1] for p in placed.values())
        maxx = max(p[0] + self.get_map(k).w for k, p in placed.items())
        maxy = max(p[1] + self.get_map(k).h for k, p in placed.items())
        W, H = maxx - minx, maxy - miny
        surf = pygame.Surface((W * TILE, H * TILE), pygame.SRCALPHA)
        owner = [[None] * W for _ in range(H)]
        origin = {}
        for mid, (ox, oy) in placed.items():
            ox -= minx; oy -= miny
            origin[mid] = (ox, oy)
            mm = self.get_map(mid)
            surf.blit(mm.render_surface(), (ox * TILE, oy * TILE))
            for ly in range(mm.h):
                for lx in range(mm.w):
                    owner[oy + ly][ox + lx] = mid
        self._composed = {'surface': surf, 'w': W, 'h': H, 'origin': origin, 'owner': owner,
                          'minx': minx, 'miny': miny}
        return self._composed

    def to_composed(self, map_id, lx, ly):
        c = self.composed()
        ox, oy = c['origin'][map_id]
        return ox + lx, oy + ly

    def to_local(self, cx, cy):
        c = self.composed()
        mid = c['owner'][cy][cx] if 0 <= cy < c['h'] and 0 <= cx < c['w'] else None
        if mid is None:
            return None, None, None
        ox, oy = c['origin'][mid]
        return mid, cx - ox, cy - oy

    def map_at(self, cx, cy):
        c = self.composed()
        if 0 <= cy < c['h'] and 0 <= cx < c['w']:
            return c['owner'][cy][cx]
        return None

    def solid_composed(self, cx, cy, ignore_npc=None):
        mid, lx, ly = self.to_local(cx, cy)
        if mid is None:
            return True
        m = self.get_map(mid)
        return m.solid(lx, ly)
