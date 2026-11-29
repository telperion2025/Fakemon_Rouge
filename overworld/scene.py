"""Overworld scene: movement, warps, connections, NPCs, sightlines, encounters,
event triggers, camera (doc 4)."""
import pygame
from engine.scene import Scene
from engine.renderer import VW, VH, TILE
from engine.spritesheet import OverworldChar, load_image
from overworld.map import World
from overworld.npc import NPC
from overworld.player import Player, DIRS
from overworld.encounter import EncounterLogic
from overworld.events import ScriptRunner
from battle.pokemon import Pokemon
import random

class OverworldScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.world = World(game.data)
        self.rng = getattr(game, 'rng', None) or random.Random()
        self.encounters = EncounterLogic(self.rng)
        self.tick = 0
        self.runner = None
        self._player_char = None
        self.pending_sight = None   # (npc, timer)
        self.exclaim = None         # (npc, timer)
        self.load_map(game.state.map_id, game.state.x, game.state.y, game.state.direction, autosave=False)

    # ---- map handling ----
    def load_map(self, map_id: str, x: int, y: int, direction: str = 'S', autosave: bool = True) -> None:
        st = self.game.state
        self.world.set_current(map_id)
        st.map_id = map_id
        if map_id == 'safari_zone' and not st.safari_mode:
            st.safari_mode = True
            st.safari_steps = 500
            st.safari_balls = 30
        st.x, st.y, st.direction = x, y, direction
        cx, cy = self.world.to_composed(map_id, x, y)
        self.player = Player(cx, cy, direction)
        self.player.x, self.player.y = x, y
        m = self.world.get_map(map_id)
        self.npcs = {}
        for spec in m.npcs_def:
            self.npcs[spec['id']] = NPC(self.game.data, spec)
        self.map = m
        self.cam_x = self.cam_y = 0
        if autosave:
            from engine import save as save_mod
            save_mod.save_game(save_mod.AUTOSAVE_FILE, st.serialize())

    def warp_to(self, map_id: str, x: int, y: int, direction: str = 'S') -> None:
        self.game.audio.play_sfx('door')
        self.load_map(map_id, x, y, direction)

    # ---- movement ----
    def try_step(self, dx: int, dy: int) -> bool:
        st = self.game.state
        p = self.player
        cx, cy = p.cx + dx, p.cy + dy
        comp = self.world.composed()
        if not (0 <= cx < comp['w'] and 0 <= cy < comp['h']):
            self.game.audio.play_sfx('bump')
            return False
        mid, lx, ly = self.world.to_local(cx, cy)
        if mid is None:
            self.game.audio.play_sfx('bump')
            return False
        m = self.world.get_map(mid)
        props = m.props_at(lx, ly)
        # ledges: one-way hop down (doc 4.1)
        if props.get('ledge'):
            if dy != 1:
                self.game.audio.play_sfx('bump')
                return False
        elif props.get('solid') and not props.get('pushable'):
            self.game.audio.play_sfx('bump')
            return False
        # Strength: push a boulder one tile (doc field move)
        if props.get('pushable'):
            if not self._can_strength():
                self.game.audio.play_sfx('bump')
                return False
            nx, ny = lx + dx, ly + dy
            m2 = m
            if not (0 <= nx < m2.w and 0 <= ny < m2.h):
                self.game.audio.play_sfx('bump')
                return False
            if m2.solid(nx, ny) or m2.props_at(nx, ny).get('pushable'):
                self.game.audio.play_sfx('bump')
                return False
            m2.set_tile('ground', lx, ly, 'grass')
            m2.set_tile('ground', nx, ny, 'boulder')
            self.world._composed = None
            self.game.audio.play_sfx('select')
        # water: needs surf (HM03 + Soul badge per doc C.2)
        if props.get('water'):
            if not (st.has_item('hm03') and 'soul' in st.badges and self._knows_surf()):
                self.game.audio.play_sfx('bump')
                return False
        # npcs block (live positions in the current map, static defs in a neighbour)
        if mid == self.world.current:
            blockers = [(n.x, n.y) for n in self.npcs.values() if n.visible(st.flags)]
        else:
            blockers = [(s['x'], s['y']) for s in m.npcs_def
                         if s.get('cond_flag') is None or s['cond_flag'] in st.flags]
        if (lx, ly) in blockers:
            self.game.audio.play_sfx('bump')
            return False
        # crossing into a connected neighbour is seamless (doc 4.2): composed
        # coords above already landed in the right cell; the map switch and
        # local x/y sync happen in on_arrive()
        return True

    def _refresh_npcs(self):
        m = self.world.get_map(self.world.current)
        self.map = m
        new = {}
        for spec in m.npcs_def:
            if spec['id'] in self.npcs:
                new[spec['id']] = self.npcs[spec['id']]
            else:
                new[spec['id']] = NPC(self.game.data, spec)
        self.npcs = new

    def _knows_surf(self):
        for mon in self.game.state.party:
            for mv in mon.moves:
                if mv['name'] == 'Surf':
                    return True
        return False

    def on_arrive(self) -> None:
        st = self.game.state
        p = self.player
        mid, lx, ly = self.world.to_local(p.cx, p.cy)
        if mid is None:
            return
        if mid != self.world.current:
            self.world.set_current(mid)
            st.map_id = mid
            self._refresh_npcs()
            from engine import save as save_mod
            save_mod.save_game(save_mod.AUTOSAVE_FILE, st.serialize())
        # re-anchor into the (possibly rebuilt) composed frame, then sync local
        p.cx, p.cy = self.world.to_composed(mid, lx, ly)
        p.px, p.py = p.cx * 16, p.cy * 16
        p.x, p.y = lx, ly
        st.x, st.y = lx, ly
        # repel
        if st.repel_steps > 0:
            st.repel_steps -= 1
        # safari zone step counter
        if st.safari_steps > 0:
            st.safari_steps -= 1
            if st.safari_steps <= 0:
                # time's up: warp to entrance
                self.run_script([['text', 'Time is up!'], ['warp', 'safari_zone', 6, 6, 'S']])
                return
        # warp tiles (doors/stairs/holes)
        m = self.world.get_map(self.world.current)
        wp = m.warp_at(p.x, p.y)
        if wp:
            if wp.get('event'):
                self.run_script(m.scripts[wp['event']])
            else:
                self.warp_to(wp['to'], wp['x2'], wp['y2'], wp.get('dir', 'S'))
            return
        # step-triggered events
        ev = m.event_at(p.x, p.y, 'step')
        if ev and self._event_available(ev):
            self.run_event(ev)
            return
        # sightline trainers
        for npc in self.npcs.values():
            if npc.type == 'sight' and npc.battle and npc.flag not in st.flags and npc.visible(st.flags):
                if (p.x, p.y) in npc.sight_cone():
                    self.exclaim = (npc, 40)
                    return
        # encounters
        zone = m.encounter_zone(p.x, p.y)
        if zone:
            slot = self.encounters.on_step(zone)
            if slot and self._repel_ok(slot):
                mon = self.encounters.make_mon(slot, st.name, 0)
                st.pokedex_seen.add(mon.dex)
                self.game.start_battle(wild=mon, on_end=self._after_wild)
                return
        # ledge hop: keep sliding down
        props = m.props_at(p.x, p.y)
        if props.get('ledge') and p.dir == 'S' and self.try_step(0, 1):
            p.moving = True
            p.progress = 0.0
            p.start_px, p.start_py = p.px, p.py

    def _repel_ok(self, slot):
        st = self.game.state
        if st.repel_steps > 0 and st.party:
            lead = st.party[0].level
            if slot['level'] < lead:
                return False
        return True

    def _after_wild(self, won):
        self.encounters.after_battle()

    def encounters_after_battle(self):
        self.encounters.after_battle()

    # ---- interaction ----
    def interact(self) -> None:
        st = self.game.state
        if self.runner and self.runner.waiting:
            return
        p = self.player
        dx, dy = {'N': (0, -1), 'S': (0, 1), 'W': (-1, 0), 'E': (1, 0)}[p.dir]
        cx, cy = p.cx + dx, p.cy + dy
        mid, lx, ly = self.world.to_local(cx, cy)
        if mid is None:
            return
        m = self.world.get_map(mid)
        # tile event (signs, fossils, ...)
        ev = m.event_at(lx, ly, 'interact')
        if ev and self._event_available(ev):
            self.run_event(ev)
            return
        # npc (talk across counters, like the original mart)
        check_tiles = [(lx, ly)]
        props_f = m.props_at(lx, ly)
        if props_f.get('counter'):
            check_tiles.append((lx + dx, ly + dy))
        for npc in self.npcs.values():
            if npc.visible(st.flags) and self.world.current == mid and (npc.x, npc.y) in check_tiles:
                script = npc.script
                if isinstance(script, str):
                    script = m.scripts.get(script, [])
                if script:
                    self.run_script(script)
                elif npc.battle and npc.flag and npc.flag not in st.flags:
                    self.exclaim = (npc, 40)
                elif npc.dialog:
                    self.run_script([['text', npc.dialog]])
                return
        # cuttable tree (HM01 Cut)
        props_f2 = m.props_at(lx, ly)
        if props_f2.get('cuttable'):
            if self._can_cut():
                m.set_tile('ground', lx, ly, 'stump')
                self.world._composed = None
                self.run_script([['text', 'The tree was cut down!']])
            else:
                self.run_script([['text', 'This tree can be cut down.']])
            return
        # visible item ball
        it = m.item_at(lx, ly)
        if it and self._item_available(it):
            self.run_script([['text', 'Found %s!' % self.game.data.item(it['item'])['name'].upper() + (' x%d' % it.get('count', 1) if it.get('count', 1) > 1 else '')],
                             ['give_item', it['item'], it.get('count', 1)],
                             ['set_flag', it['flag']], ['sound', 'item']])
            return
        # hidden item
        hid = m.hidden_at(lx, ly)
        if hid and hid.get('flag') not in st.flags:
            self.run_script([['text', 'Found a hidden %s!' % self.game.data.item(hid['item'])['name'].upper()],
                             ['give_item', hid['item'], hid.get('count', 1)],
                             ['set_flag', hid['flag']], ['sound', 'item']])
            return
        # pc tile
        if m.props_at(lx, ly).get('pc'):
            self.run_script([['pc']])
            return

    def _can_cut(self):
        st = self.game.state
        if 'cascade' not in st.badges:
            return False
        if not st.has_item('hm01'):
            return False
        return any('Cut' in [mv['name'] for mv in mon.moves] for mon in st.party)

    def _can_strength(self):
        st = self.game.state
        if 'soul' not in st.badges:
            return False
        if not st.has_item('hm04'):
            return False
        return any('Strength' in [mv['name'] for mv in mon.moves] for mon in st.party)

    def _event_available(self, ev):
        st = self.game.state
        if ev.get('flag') and ev['flag'] in st.flags:
            return False
        if ev.get('cond_flag') and ev['cond_flag'] not in st.flags:
            return False
        return True

    def _item_available(self, it):
        st = self.game.state
        if it.get('flag') and it['flag'] in st.flags:
            return False
        if it.get('cond_flag') and it['cond_flag'] not in st.flags:
            return False
        return True

    def run_event(self, ev):
        script = ev['script']
        if ev.get('flag'):
            self.game.state.flags[ev['flag'] + '_done'] = True
        self.run_script(script, on_done=(lambda e=ev: self._mark_event(e)))

    def _mark_event(self, ev):
        if ev.get('flag'):
            self.game.state.flags[ev['flag']] = True

    def run_script(self, script, on_done=None):
        if self.runner and not self.runner.done and not self.runner.waiting:
            return
        self.runner = ScriptRunner(self.game, self, script, on_done=on_done)
        self.runner.start()

    def whiteout(self) -> None:
        st = self.game.state
        st.heal_party()
        st.money = max(0, st.money // 2)
        mc = st.last_center
        self.load_map(mc[0], mc[1], mc[2], 'S')
        self.run_script([['text', '... ... ...'], ['text', '%s blacked out!' % st.name]])

    # ---- update/render ----
    def update(self, dt) -> None:
        self.tick += 1
        st = self.game.state
        for npc in self.npcs.values():
            if npc.visible(st.flags):
                npc.update(dt, self.game)
        # exclamation -> battle
        if self.exclaim:
            npc, t = self.exclaim
            t -= 1
            self.exclaim = (npc, t)
            if t <= 0:
                self.exclaim = None
                if npc.battle and npc.flag not in st.flags:
                    self.game.audio.play_sfx('exclaim')
                    def on_end(won, n=npc):
                        if won and n.flag:
                            st.flags[n.flag] = True
                        self.encounters.after_battle()
                    self.game.start_battle(trainer_id=npc.battle, on_end=on_end)
        # camera
        comp = self.world.composed()
        px, py = self.player.px, self.player.py
        self.cam_x = int(max(0, min(px + 8 - VW // 2, comp['w'] * TILE - VW)))
        self.cam_y = int(max(0, min(py + 8 - VH // 2, comp['h'] * TILE - VH)))
        if comp['w'] * TILE < VW:
            self.cam_x = (comp['w'] * TILE - VW) // 2
        if comp['h'] * TILE < VH:
            self.cam_y = (comp['h'] * TILE - VH) // 2

    def handle_input(self, inp) -> None:
        if inp.was_pressed('start') and not (self.runner and not self.runner.done):
            from ui.startmenu import StartMenuScene
            self.game.scenes.push(StartMenuScene(self.game))
            return
        if not (self.runner and not self.runner.done):
            self.player.update(inp, self.world, self)

    def render(self, ren) -> None:
        comp = self.world.composed()
        ren.cam_x, ren.cam_y = self.cam_x, self.cam_y   # renderer blit/text use ren.cam
        ren.blit(comp['surface'], 0, 0)
        # void cells (outside every stitched map, e.g. beside a narrower
        # neighbour): paint them with the darkest palette shade - Gen 1 shows
        # black outside map bounds, and it keeps light paths/obstacles at the
        # map border clearly visible against it
        x0 = max(0, self.cam_x // TILE)
        y0 = max(0, self.cam_y // TILE)
        x1 = min(comp['w'], (self.cam_x + VW) // TILE + 1)
        y1 = min(comp['h'], (self.cam_y + VH) // TILE + 1)
        for cy in range(y0, y1):
            for cx in range(x0, x1):
                if comp['owner'][cy][cx] is None:
                    ren.rect(cx * TILE, cy * TILE, TILE, TILE, 3)   # ren.rect applies ren.cam
        # animated tiles for each visible map
        for mid, (ox, oy) in comp['origin'].items():
            m = self.world.get_map(mid)
            m.draw_anim(ren.buffer, self.tick, self.cam_x, self.cam_y, ox * TILE, oy * TILE)
        st = self.game.state
        # item balls
        m = self.world.get_map(self.world.current)
        ts = m.tileset('overworld') if 'overworld' in m._ts_cache or True else None
        ball = None
        try:
            ball = m.tileset('overworld').surface('pokeball')
        except (KeyError, AttributeError, pygame.error):
            ball = None
        for it in m.items:
            if self._item_available(it):
                ox, oy = self.world.to_composed(self.world.current, it['x'], it['y'])
                if ball:
                    ren.buffer.blit(ball, (ox * TILE - self.cam_x, oy * TILE - self.cam_y + 4))
        # npcs + player sorted by y
        actors = []
        for npc in self.npcs.values():
            if npc.visible(st.flags):
                actors.append((npc.y, 1, npc))
        actors.append((self.player.y, 0, self.player))
        actors.sort(key=lambda a: a[0])
        if self._player_char is None:
            self._player_char = OverworldChar(self.game.data, 'player')
        player_char = self._player_char
        for (y, _, obj) in actors:
            if obj is self.player:
                step = self.player.step if self.player.moving else 0
                frame = player_char.frame(self.player.dir, step)
                ren.buffer.blit(frame, (int(self.player.px) - self.cam_x, int(self.player.py) - self.cam_y))
                # Surf visual: blue tint under player on water tiles
                if self.map.props_at(self.player.x, self.player.y).get('water'):
                    ren.rect(int(self.player.px), int(self.player.py) + 12, 16, 4, 1)
            else:
                ox, oy = self.world.to_composed(self.world.current, obj.x, obj.y)
                obj.render(ren, ox * 16 - self.cam_x, oy * 16 - self.cam_y, self.tick)
        # exclamation mark
        if self.exclaim:
            npc = self.exclaim[0]
            ox, oy = self.world.to_composed(self.world.current, npc.x, npc.y)
            ren.draw_text(ox * TILE + 4, oy * TILE - 10, '!', 3)   # draw_text applies ren.cam
        # Flash: darken caves unless the player has used Flash (doc field move)
        if getattr(self.map, 'tileset_name', '') == 'cave' and not self.game.state.flags.get('flash'):
            dark = pygame.Surface((VW, VH), pygame.SRCALPHA)
            dark.fill((0, 0, 0, 180))
            self.game.renderer.buffer.blit(dark, (0, 0))
        # Fly visual: brief overlay when flying
        if getattr(self.game.state, 'flying_ticks', 0) > 0:
            fly = pygame.Surface((VW, VH), pygame.SRCALPHA)
            fly.fill((100, 150, 255, 80))
            self.game.renderer.buffer.blit(fly, (0, 0))
        # map name toast on entry
        if self.tick < 120:
            ren.rect(24, 8, ren.text_width(self.map.name) + 8, 12, 0)
            ren.draw_text(28, 10, self.map.name, 3)
