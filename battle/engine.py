"""Battle engine + scene (doc 6): turn order, action resolution, modernised
formulas with strategy injection for Nostalgia mode, capture, EXP/EV/level,
trainer AI tiers, items, switching, run. Renders the classic GB battle layout."""
import math
import random
import pygame
from engine.scene import Scene
from engine.renderer import VW, VH
from engine.spritesheet import battle_sprite, trainer_sprite, load_image
from engine.text import TextBox, wrap
from battle.pokemon import Pokemon
from battle.damage import get_strategy
from battle.status import StatusLogic
from battle.capture import CaptureLogic
from battle.exp import exp_gain
from battle.ai import TrainerAI

DIRS = {'N': (0, -1), 'S': (0, 1), 'W': (-1, 0), 'E': (1, 0)}

HP_COLORS = {'green': 1, 'yellow': 2, 'red': 3}  # palette indices (light->dark: 0..3)

class BattleSide:
    def __init__(self, mons, trainer_name=None, trainer_data=None, is_player=False):
        self.mons = mons
        self.active = 0
        self.trainer_name = trainer_name
        self.trainer_data = trainer_data
        self.is_player = is_player
        self.participants = set()

    @property
    def current(self):
        if 0 <= self.active < len(self.mons):
            return self.mons[self.active]
        return self.mons[0] if self.mons else None

class BattleScene(Scene):
    def __init__(self, game, trainer_id=None, wild=None, on_end=None):
        super().__init__(game)
        self.data = game.data
        self.nostalgia = game.nostalgia
        self.chart = self.data.typechart['gen1' if self.nostalgia else 'modern']
        self.strategy = get_strategy(self.nostalgia)
        self.status_logic = StatusLogic(self.nostalgia)
        self.capture_logic = CaptureLogic(self.nostalgia)
        self.rng = getattr(game, 'rng', None) or random.Random()
        self.on_end = on_end
        self.over = False
        self.result = None
        self.tick = 0
        self.anim = 0
        self.shake = 0
        # sides
        self.player_side = BattleSide(list(game.state.party), is_player=True)
        if wild is not None:
            self.wild = wild
            self.enemy_side = BattleSide([wild], trainer_name='Wild', is_player=False)
            self.is_trainer = False
            self.intro_text = 'Wild %s appeared!' % wild.name
            self.enemy_sprite_name = None
        else:
            t = self.data.trainer(trainer_id)
            self.trainer = t
            mons = []
            for m in t['party']:
                p = Pokemon(m['species'], m['level'], moves=m['moves'], ot=t['name'], trainer_id=1, rng=self.rng)
                mons.append(p)
            self.enemy_side = BattleSide(mons, trainer_name=t['name'], trainer_data=t, is_player=False)
            self.is_trainer = True
            self.intro_text = '%s %s wants to battle!' % (t['cls'], t['name']) if t['cls'] != 'Rival' else '%s wants to battle!' % t['name']
            self.enemy_sprite_name = t.get('sprite')
        self.ai = TrainerAI(self.enemy_side.trainer_data['ai'] if self.is_trainer else 'basic', self.rng)
        # Safari Zone battle rules: only SAFARI BALLs, no running
        self.in_safari = bool(game.state.flags.get('safari_active')) and game.state.map_id == 'safari_zone'
        # ui state
        self.msg = []          # queue of (text, sfx)
        self.cur_text = None
        self.menu_idx = 0
        self.move_idx = 0
        self.bag_items = []
        self.bag_idx = 0
        self.party_idx = 0
        self.actions = {}      # 'player'/'enemy' -> action tuple
        self.run_attempts = 0
        self.turn_no = 0
        self.exp_queue = []
        self._shake_target = None
        # battle animations (doc 7 BATTLE ANIM option; run concurrently with
        # text, they never block message advance so scripted tests are unaffected)
        self.anim_on = bool(getattr(game.state, 'options', {}).get('battle_anim', True))
        self.slide = 20 if self.anim_on else 0        # entry slide-in
        self._slide_sides = {'player', 'enemy'}
        self.lunge = 0                                 # attacker lunge
        self._lunge_side = None
        self.flash = 0                                 # white hit-flash on target
        self._flash_target = None
        self.faint_anim = None                         # {'t','dex','back','side'} sinking sprite
        self.catch_anim = 0                            # pokeball throw + wobble
        self._catch_total = 1
        self._catch_wobbles = 0
        self._hp_disp = {'player': 1.0, 'enemy': 1.0}  # displayed HP fractions (tick down)
        self._white = {}                               # id(surf) -> white silhouette surface
        self.forced_switch = False
        self._end_pending = False
        self.phase = 'msg'
        self.cur_text = None
        self._enqueue([self.intro_text, 'exclaim' if self.is_trainer else None])
        if self.is_trainer:
            self._enqueue(['%s sent out %s!' % (self.enemy_side.trainer_name, self.enemy_side.current.name), None])

    # ---- helpers ----
    def _enqueue(self, items):
        if items and isinstance(items[0], str):
            items = [items]
        for it in items:
            if it:
                self.msg.append(tuple(it))

    def cur_mon(self, side):
        return side.current

    def _fainted(self, side):
        return side.current.fainted

    def _alive_mons(self, side):
        return [i for i, m in enumerate(side.mons) if not m.fainted]

    # ---- input ----
    def handle_input(self, inp):
        if self.over and self.phase != 'msg':
            return
        if self.phase == 'msg':
            if inp.was_pressed('a') or inp.was_pressed('b'):
                if self.cur_text and not self.cur_text.done:
                    self.cur_text.skip()
                else:
                    self._next_msg()
            return
        if self.phase == 'menu':
            opts = ['FIGHT', 'BAG', 'FAKEMON', 'RUN']
            if inp.was_pressed('up') or inp.was_pressed('down'):
                self.menu_idx = (self.menu_idx + (1 if inp.was_pressed('down') else -1)) % 4
                self.game.audio.play_sfx('cursor')
            if inp.was_pressed('left') or inp.was_pressed('right'):
                self.menu_idx = (self.menu_idx + (2 if inp.was_pressed('right') else -2)) % 4
                self.game.audio.play_sfx('cursor')
            if inp.was_pressed('a'):
                self.game.audio.play_sfx('select')
                c = self.menu_idx
                if c == 0:
                    self.phase = 'fight'
                    self.move_idx = 0
                elif c == 1:
                    self.phase = 'bag'
                    self._build_bag()
                    self.bag_idx = 0
                elif c == 2:
                    self.phase = 'pokemon'
                    self.party_idx = 0
                elif c == 3:
                    self._try_run()
            return
        if self.phase == 'fight':
            mon = self.player_side.current
            n = len(mon.moves)
            if inp.was_pressed('up') or inp.was_pressed('down'):
                self.move_idx = (self.move_idx + (1 if inp.was_pressed('down') else -1)) % n
                self.game.audio.play_sfx('cursor')
            if inp.was_pressed('left') or inp.was_pressed('right'):
                self.move_idx = (self.move_idx + (2 if inp.was_pressed('right') else -2)) % n
                self.game.audio.play_sfx('cursor')
            if inp.was_pressed('b'):
                self.phase = 'menu'
            if inp.was_pressed('a'):
                mv = mon.moves[self.move_idx]
                if mv['pp'] <= 0:
                    if all(m['pp'] <= 0 for m in mon.moves):
                        self._enqueue(['%s has no PP left!' % mon.name, 'bump'])
                        self.game.audio.play_sfx('select')
                        self.actions['player'] = ('struggle',)
                        self._enemy_action()
                    else:
                        self._enqueue(['%s has no PP left!' % mon.name, 'bump'])
                        self.phase = 'msg'
                    return
                self.game.audio.play_sfx('select')
                self.actions['player'] = ('move', self.move_idx)
                self._enemy_action()
            return
        if self.phase == 'bag':
            if inp.was_pressed('b'):
                self.phase = 'menu'
                return
            if not self.bag_items:
                self.phase = 'menu'
                return
            if inp.was_pressed('up') or inp.was_pressed('down'):
                self.bag_idx = (self.bag_idx + (1 if inp.was_pressed('down') else -1)) % len(self.bag_items)
                self.game.audio.play_sfx('cursor')
            if inp.was_pressed('a'):
                item_id = self.bag_items[self.bag_idx]
                self._use_bag_item(item_id)
            return
        if self.phase == 'pokemon':
            n = len(self.player_side.mons)
            if inp.was_pressed('b') and not self.forced_switch:
                self.phase = 'menu'
                return
            if inp.was_pressed('up') or inp.was_pressed('down'):
                self.party_idx = (self.party_idx + (1 if inp.was_pressed('down') else -1)) % n
                self.game.audio.play_sfx('cursor')
            if inp.was_pressed('a'):
                idx = self.party_idx
                if idx == self.player_side.active:
                    self._enqueue(['%s is already in battle!' % self.player_side.mons[idx].name, 'bump'])
                    self.phase = 'msg'
                    return
                if self.player_side.mons[idx].fainted:
                    self._enqueue(['%s has no energy left!' % self.player_side.mons[idx].name, 'bump'])
                    self.phase = 'msg'
                    return
                self.game.audio.play_sfx('select')
                self.actions['player'] = ('switch', idx)
                self._enemy_action()
            return

    def _build_bag(self):
        st = self.game.state
        if self.in_safari:
            self.bag_items = ['safari_ball'] if st.count_item('safari_ball') > 0 else []
            return
        self.bag_items = [iid for iid, c in st.bag.items() if self.data.item(iid).get('usable_battle')]

    def _use_bag_item(self, item_id):
        st = self.game.state
        item = self.data.item(item_id)
        if self.in_safari and item_id != 'safari_ball':
            self._enqueue(["Can't use that in the Safari Zone!", 'bump'])
            self.phase = 'msg'
            return
        if item.get('bait') or item.get('rock'):
            foe = self.enemy_side.current
            if self.is_trainer or foe is None:
                self._enqueue(["It won't have any effect.", 'bump'])
                self.phase = 'msg'
                return
            if item.get('bait'):
                foe._baited = True
                self._enqueue(['%s threw some BAIT!' % st.name, None])
            else:
                foe._rocked = True
                self._enqueue(['%s threw a ROCK!' % st.name, None])
            st.remove_item(item_id)
            self.game.audio.play_sfx('throw')
            self.actions['player'] = ('item', item_id)
            self._enemy_action()
            return
        if item.get('ball'):
            st.remove_item(item_id)
            self.actions['player'] = ('ball', item_id)
            self._enemy_action()
            return
        # potions / x items apply to active mon immediately as the player's action
        mon = self.player_side.current
        if 'heal_hp' in item:
            amt = mon.max_hp() if item['heal_hp'] == 'full' else item['heal_hp']
            mon.heal(amt)
            if item.get('heal_status'):
                mon.cure_status()
            st.remove_item(item_id)
            self.game.audio.play_sfx('heal')
            self._enqueue(['%s recovered HP!' % mon.name, 'heal'])
            self.actions['player'] = ('item', item_id)
            self._enemy_action()
            return
        if 'battle_stat' in item:
            for k, v in item['battle_stat'].items():
                self._apply_stat_stage(mon, k, v, self.player_side)
            st.remove_item(item_id)
            self._enqueue(['%s used %s!' % (mon.name, item['name']), 'select'])
            self.actions['player'] = ('item', item_id)
            self._enemy_action()
            return
        if item.get('flee'):
            st.remove_item(item_id)
            self._enqueue(['Got away safely!', None])
            self._finish(won=True, fled=True)
            return
        self._enqueue(['It won\'t have any effect.', 'bump'])
        self.phase = 'msg'

    def _try_run(self):
        if self.in_safari:
            self._enqueue(["No! There's no running from a Safari battle!", 'bump'])
            self.phase = 'msg'
            return
        if self.is_trainer:
            self._enqueue(['No! There\'s no running from a trainer battle!', 'bump'])
            self.phase = 'msg'
            return
        self.run_attempts += 1
        s = self.player_side.current.stat('spe')
        t = self.enemy_side.current.stat('spe')
        if self.nostalgia:
            import math as _m
            denom = max(1, (t // 4) % 256)
            chance = (32 * s // denom + 30 * self.run_attempts) / 256.0
        else:
            chance = min(0.95, 0.5 + 0.25 * self.run_attempts + (s - t) / 200.0)
        if self.rng.random() < chance:
            self._enqueue(['Got away safely!', None])
            self._finish(won=True, fled=True)
        else:
            self._enqueue(['Can\'t escape!', 'bump'])
            self.actions['player'] = ('run',)
            self._enemy_action()

    def _enemy_action(self):
        if self.is_trainer:
            item = self.ai.should_use_item(self.enemy_side.mons, self.enemy_side.current, self)
            if item and self.game.state.count_item(item) > 0:
                pass  # enemy items: skip consumption, just act
            sw = self.ai.choose_switch(self.enemy_side.mons, self.enemy_side.current, self)
            if sw is not None and self.rng.random() < 0.3:
                self.actions['enemy'] = ('switch', sw)
                self._begin_turn()
                return
            idx = self.ai.choose_move(self.enemy_side.current, self.player_side.current, self)
            self.actions['enemy'] = ('struggle',) if idx >= len(self.enemy_side.current.moves) else ('move', idx)
        else:
            usable = [i for i, m in enumerate(self.enemy_side.current.moves) if m['pp'] > 0]
            if usable:
                self.actions['enemy'] = ('move', self.rng.choice(usable))
            else:
                self.actions['enemy'] = ('struggle',)
        self._begin_turn()

    # ---- turn resolution ----
    def _begin_turn(self):
        self.turn_no += 1
        self.phase = 'turn'
        self.turn_log = []
        player_act = self.actions.pop('player', None)
        enemy_act = self.actions.pop('enemy', None)
        acts = []
        for side, act in ((self.player_side, player_act), (self.enemy_side, enemy_act)):
            if act is None:
                continue
            pri = 0
            spd = side.current.stat('spe') * self.status_logic.speed_multiplier(side.current)
            if act[0] == 'move':
                mv = self.data.move(side.current.moves[act[1]]['name'])
                pri = mv.get('priority', 0)
            elif act[0] == 'switch':
                pri = 6
            elif act[0] == 'ball':
                pri = 6
            acts.append((pri, -spd, side, act))
        # Gen-1 turn order: switch/ball (pri 6) resolve BEFORE moves (pri 0);
        # within a tier the faster side goes first. Sorting ascending by pri
        # let an enemy move OHKO the thrower first, which skipped the queued
        # ball action even though the ball item had already been consumed.
        acts.sort(key=lambda a: (-a[0], a[1]))
        for pri, nspd, side, act in acts:
            if self.over:
                return
            if side.current.fainted:
                continue
            self._do_action(side, act)
        self._end_turn()

    def _do_action(self, side, act):
        foe = self.enemy_side if side is self.player_side else self.player_side
        me = side.current
        if act[0] == 'move':
            self._do_move(side, foe, act[1])
        elif act[0] == 'struggle':
            self._do_struggle(side, foe)
        elif act[0] == 'switch':
            self._do_switch(side, act[1])
        elif act[0] == 'ball':
            self._do_ball(side, act[1])
        elif act[0] == 'run':
            pass
        elif act[0] == 'item':
            pass

    def _do_switch(self, side, idx):
        old = side.current
        if not side.is_player:
            self._enqueue(['Enemy %s withdrew %s!' % (side.trainer_name, old.name), None])
        else:
            self._enqueue(['Come back, %s!' % old.name, None])
        self.status_logic.on_switch_out(old)
        side.active = idx
        new = side.current
        side.participants.add(idx)
        if side.is_player:
            self._enqueue(['Go! %s!' % new.name, None])
        else:
            self._enqueue(['%s sent out %s!' % (side.trainer_name, new.name), None])
        self.slide = self._anim(12)
        self._slide_sides = {self._side_key(side)}
        if not new.fainted:
            self._hp_disp[self._side_key(side)] = new.hp / new.max_hp()

    def _do_ball(self, side, item_id):
        if not side.is_player:
            return
        target = self.enemy_side.current
        item = self.data.item(item_id)
        self._enqueue(['%s threw a %s!' % (self.game.state.name, item['name'].upper()), 'throw'])
        caught, wobbles, msg = self.capture_logic.attempt(target, item_id, self.rng)
        if self.in_safari and not caught and st.count_item('safari_ball') == 0:
            self._enqueue(['Out of SAFARI BALLS!', None])
        total = self._anim(10 + wobbles * 8)     # ball flight + wobbles
        self.catch_anim = total
        self._catch_total = max(1, total)
        self._catch_wobbles = wobbles
        for _ in range(wobbles):
            self.game.audio.play_sfx('wobble')
        if caught:
            st = self.game.state
            st.pokedex_caught.add(target.dex)
            st.pokedex_seen.add(target.dex)
            where = st.add_mon(target)
            self._enqueue(['Gotcha! %s was caught!' % target.name, 'caught'])
            if where == 'pc':
                self._enqueue(['%s was transferred to the PC!' % target.name, None])
            self._finish(won=True, caught=True)
        else:
            text = {'missed': 'Oh no! It broke free!', 'broke': 'Aww! It appeared to be caught!',
                    'appeared': 'Aww! It was so close!', 'so_close': 'Aww! It was so close!'}[msg]
            self._enqueue([text, 'bump'])

    def _do_move(self, side, foe, move_idx):
        me = side.current
        foe_mon = foe.current
        if move_idx >= len(me.moves):      # out-of-range (e.g. AI struggle slot)
            self._do_struggle(side, foe)
            return
        mv_slot = me.moves[move_idx]
        mv = dict(self.data.move(mv_slot['name']))
        mv['name'] = mv_slot['name']
        mv_slot['pp'] = max(0, mv_slot['pp'] - 1)
        side.participants.add(side.active)
        self._enqueue(['%s used %s!' % (me.name, mv_slot['name'].upper()), None])
        self._lunge_at(side)
        # semi-invulnerable target
        if getattr(foe_mon, '_semi', False) and mv.get('effect', {}).get('two_turn') is None and mv['name'] not in ('Swift',):
            self._enqueue(['But it missed!', 'bump'])
            return
        # accuracy (1/256 bug fixed in modern mode, doc A.2/6.1)
        acc = mv['accuracy']
        if mv.get('never_miss') or getattr(me, '_lock', False):
            hit = True
        else:
            if self.nostalgia:
                hit = self.rng.randrange(256) < min(255, acc * 255 // 100)
            else:
                hit = self.rng.random() * 100 < acc
        if not hit:
            self._enqueue(['But it missed!', 'bump'])
            return
        eff = mv.get('effect', {})
        # two-turn moves
        if getattr(me, '_charging', None) == mv_slot['name'] and mv.get('power', 0) > 0:
            me._charging = None
            me._semi = False
        elif eff.get('two_turn') == 'semi':
            me._semi = True
            me._charging = mv_slot['name']
            self._enqueue(['%s flew up high!' % me.name if mv_slot['name'] == 'Fly' else '%s is glowing!' % me.name, None])
            return
        elif eff.get('two_turn') == 'charge':
            me._charging = mv_slot['name']
            self._enqueue(['%s is charging power!' % me.name, None])
            return
        # status moves
        if mv['category'] == 'status':
            self._lunge_at(side)
            self._do_status_move(side, foe, me, foe_mon, mv, eff)
            return
        # damage
        dmg, eff_mult, crit = self.strategy.damage(me, foe_mon, mv, self.chart, self.rng)
        if eff_mult == 0:
            self._enqueue(['It doesn\'t affect %s...' % foe_mon.name, 'bump'])
            return
        # fixed damage moves
        if eff.get('fixed') == 'level':
            dmg = me.level
        elif eff.get('fixed') == 'half':
            dmg = max(1, foe_mon.hp // 2)
        elif isinstance(eff.get('fixed'), int):
            dmg = eff['fixed']
        elif eff.get('fixed') == 'level_random':
            dmg = self.rng.randint(1, me.level * 3 // 2 + 1)
        dmg = max(1, dmg)
        if eff.get('no_faint') and dmg >= foe_mon.hp:
            dmg = foe_mon.hp - 1
        foe_mon.take_damage(dmg)
        self._flash_hit('enemy' if side is self.player_side else 'player')
        self.game.audio.play_sfx('hit' if eff_mult < 2 else 'superhit')
        if crit:
            self._enqueue(['A critical hit!', None])
        if eff_mult >= 2:
            self._enqueue(['It\'s super effective!', None])
        elif eff_mult < 1:
            self._enqueue(['It\'s not very effective...', None])
        # thaw
        if mv['type'] == 'Fire' and foe_mon.status == 'FRZ':
            if self.status_logic.thaw_on_fire_hit(foe_mon):
                self._enqueue(['%s thawed out!' % foe_mon.name, None])
        # secondary effects
        self._apply_effects(side, foe, me, foe_mon, mv, eff, dmg)
        if foe_mon.fainted:
            self._enqueue(['%s fainted!' % foe_mon.name, 'faint'])
            self._handle_faint(foe)

    def _do_struggle(self, side, foe):
        me = side.current
        foe_mon = foe.current
        mv = dict(self.data.move('Struggle'))
        mv['name'] = 'Struggle'
        side.participants.add(side.active)
        self._enqueue(['%s used STRUGGLE!' % me.name, None])
        self._lunge_at(side)
        dmg, eff_mult, crit = self.strategy.damage(me, foe_mon, mv, self.chart, self.rng)
        dmg = max(1, dmg)
        foe_mon.take_damage(dmg)
        self._flash_hit('enemy' if side is self.player_side else 'player')
        self.game.audio.play_sfx('hit' if eff_mult < 2 else 'superhit')
        if crit:
            self._enqueue(['A critical hit!', None])
        if eff_mult >= 2:
            self._enqueue(['It\'s super effective!', None])
        elif eff_mult < 1:
            self._enqueue(['It\'s not very effective...', None])
        r = max(1, int(dmg * (0.5 if self.nostalgia else mv['effect'].get('recoil', 0.25))))
        me.take_damage(r)
        self._enqueue(['%s is hurt by recoil!' % me.name, None])
        if foe_mon.fainted:
            self._enqueue(['%s fainted!' % foe_mon.name, 'faint'])
            self._handle_faint(foe)
        if me.fainted:
            self._enqueue(['%s fainted!' % me.name, 'faint'])
            self._handle_faint(side)

    def _apply_effects(self, side, foe, me, foe_mon, mv, eff, dmg):
        if eff.get('drain') and dmg > 0:
            me.heal(max(1, int(dmg * eff['drain'])))
            self._enqueue(['Health was drained from %s!' % foe_mon.name, None])
        if eff.get('recoil') and dmg > 0:
            r = max(1, int(dmg * eff['recoil']))
            me.take_damage(r)
            self._enqueue(['%s is hit with recoil!' % me.name, None])
        if eff.get('status') and dmg >= 0:
            for st, chance in eff['status'].items():
                if self.rng.random() < chance:
                    self._try_status(foe_mon, st, mv)
        if eff.get('stat'):
            chance = eff.get('chance', 1.0)
            if self.rng.random() < chance:
                for who, changes in eff['stat'].items():
                    target = me if who == 'self' else foe_mon
                    for k, v in changes.items():
                        self._apply_stat_stage(target, k, v, side if who == 'self' else foe)
        if eff.get('confuse') and self.rng.random() < (eff['confuse'] if isinstance(eff['confuse'], float) else 1.0):
            if not getattr(foe_mon, '_confused', False):
                foe_mon._confused = True
                self._enqueue(['%s became confused!' % foe_mon.name, None])
        if eff.get('flinch') and self.rng.random() < eff['flinch']:
            foe_mon._flinch = True

    def _apply_stat_stage(self, mon, key, delta, side):
        stages = getattr(mon, '_stages', None)
        if stages is None:
            stages = mon._stages = {k: 0 for k in ('atk', 'def', 'spa', 'spd', 'spe', 'acc', 'eva')}
        stages[key] = max(-6, min(6, stages[key] + delta))

    def _try_status(self, mon, status, mv):
        key = {'brn': 'BRN', 'psn': 'PSN', 'par': 'PAR', 'slp': 'SLP', 'frz': 'FRZ', 'tox': 'TOX'}[status]
        if self.status_logic.can_receive(mon, key, mv['type']):
            mon.status = key
            if key == 'SLP':
                mon.sleep_turns = self.rng.randint(1, 4)
            if key == 'TOX':
                mon.toxic_counter = 0
            name = {'BRN': 'burned', 'PSN': 'poisoned', 'PAR': 'paralyzed', 'SLP': 'fell asleep', 'FRZ': 'frozen solid', 'TOX': 'badly poisoned'}[key]
            self._enqueue(['%s was %s!' % (mon.name, name), None])

    def _do_status_move(self, side, foe, me, foe_mon, mv, eff):
        name = mv['name']
        if eff.get('heal'):
            amt = me.max_hp() if eff.get('rest') else int(me.max_hp() * eff['heal'])
            me.heal(amt)
            self._flash_hit(self._side_key(side))
            self._enqueue(['%s regained health!' % me.name, 'heal'])
            if eff.get('rest'):
                me.cure_status()
                me.status = 'SLP'
                me.sleep_turns = 2
                self._enqueue(['%s slept and became healthy!' % me.name, None])
        elif eff.get('stat'):
            for who, changes in eff['stat'].items():
                target = me if who == 'self' else foe_mon
                for k, v in changes.items():
                    self._apply_stat_stage(target, k, v, side if who == 'self' else foe)
            tk = 'player' if any(target is m for m in self.player_side.mons) else 'enemy'
            self._flash_hit(tk)
            self._enqueue(['%s\'s %s rose!' % (target_name(eff, me, foe_mon), 'stat'), None])
        elif eff.get('status_direct'):
            for st in eff['status_direct']:
                if self.status_logic.can_receive(foe_mon, st, mv['type']):
                    foe_mon.status = st
                    if st == 'SLP':
                        foe_mon.sleep_turns = self.rng.randint(1, 4)
                    if st == 'TOX':
                        foe_mon.toxic_counter = 0
                    self._enqueue(['%s fell asleep!' % foe_mon.name if st == 'SLP' else '%s was %s!' % (foe_mon.name, st), None])
        elif eff.get('seed'):
            foe_mon._seeded = True
            self._enqueue(['%s was seeded!' % foe_mon.name, None])
        elif eff.get('screen'):
            setattr(me, '_screen', eff['screen'])
            self._enqueue(['%s\'s %s rose!' % (me.name, eff['screen']), None])
        elif name in ('Teleport',):
            if side.is_player and not self.is_trainer:
                self._enqueue(['Got away safely!', None])
                self._finish(won=True, fled=True)
                return
            self._enqueue(['But it failed!', 'bump'])
        elif name in ('Roar', 'Whirlwind'):
            if self.is_trainer and side is self.enemy_side:
                self._force_player_switch()
            else:
                self._enqueue(['But it failed!', 'bump'])
        else:
            self._enqueue(['But it failed!', 'bump'])

    def _force_player_switch(self):
        alive = self._alive_mons(self.player_side)
        if not alive:
            return
        idx = self.rng.choice(alive)
        self._do_switch(self.player_side, idx)

    def _handle_faint(self, side):
        if self.anim_on and side.current is not None:
            self.faint_anim = {'t': 24, 'dex': side.current.dex, 'back': side.is_player,
                               'side': self._side_key(side)}
        if side is self.enemy_side:
            mon = side.current
            if self.is_trainer:
                money = side.trainer_data.get('prize', 0)
                self.game.state.money += money
                self._enqueue(['%s got ¥%d for winning!' % (self.game.state.name, money), None])
                exp = exp_gain(mon.species['base_exp'], mon.level, 1.5)
            else:
                exp = exp_gain(mon.species['base_exp'], mon.level, 1.0)
            # award to participants (single-winner full, doc 6.6)
            for i in self.player_side.participants:
                m = self.player_side.mons[i]
                if not m.fainted:
                    self._award_exp(m, exp)
            # EXP. ALL item: non-participants get half share too
            if self.game.state.count_item('exp_all') > 0:
                for i, m in enumerate(self.player_side.mons):
                    if not m.fainted and i not in self.player_side.participants:
                        self._award_exp(m, max(1, exp // 2))
            if self._alive_mons(self.enemy_side):
                self._enemy_send_next()
            else:
                self._finish(won=True)
        else:
            if self._alive_mons(self.player_side):
                self.forced_switch = True
                self._enqueue(['%s fainted!' % side.current.name, 'faint'])
            else:
                self._finish(won=False)

    def _enemy_send_next(self):
        alive = self._alive_mons(self.enemy_side)
        if alive:
            self._do_switch(self.enemy_side, alive[0])

    def _award_exp(self, mon, amount):
        self._enqueue(['%s got %d EXP. Points!' % (mon.name, amount), 'exp'])
        events = mon.gain_exp(amount, self.rng)
        mon.gain_evs(self.enemy_side.current.species)
        for ev in events:
            if ev[0] == 'level':
                self._enqueue(['%s grew to level %d!' % (mon.name, ev[1]), 'levelup'])
            elif ev[0] == 'learn':
                if len(mon.moves) < 4:
                    md = self.data.move(ev[1])
                    mon.moves.append({'name': self.data.move_name(ev[1]), 'pp': md['pp'], 'max_pp': md['pp']})
                    self._enqueue(['%s learned %s!' % (mon.name, ev[1].upper()), 'levelup'])
                else:
                    old = mon.moves.pop(0)
                    md = self.data.move(ev[1])
                    mon.moves.append({'name': self.data.move_name(ev[1]), 'pp': md['pp'], 'max_pp': md['pp']})
                    self._enqueue(['%s forgot %s and learned %s!' % (mon.name, old['name'].upper(), ev[1].upper()), 'levelup'])
            elif ev[0] == 'evo':
                old_name = mon.name
                mon.evolve(ev[1])
                self._enqueue(['What? %s is evolving!' % old_name, 'evo'], )
                self._enqueue(['%s became %s!' % (old_name, mon.name), 'evo'])
                self.game.state.pokedex_seen.add(mon.dex)

    def _end_turn(self):
        if self.over:
            return
        for side in (self.player_side, self.enemy_side):
            mon = side.current
            if mon.fainted:
                continue
            # confusion self-hit
            if getattr(mon, '_confused', False):
                if self.rng.random() < 0.5:
                    dmg = max(1, int(mon.stat('atk') * 0.2))
                    mon.take_damage(dmg)
                    self._flash_hit(self._side_key(side))
                    self._enqueue(['%s is confused!' % mon.name, None])
                    self._enqueue(['It hurt itself in its confusion!', 'hit'])
                    if mon.fainted:
                        self._enqueue(['%s fainted!' % mon.name, 'faint'])
                        self._handle_faint(side)
                        if self.over:
                            return
            # flinch
            if getattr(mon, '_flinch', False):
                mon._flinch = False
            # leech seed
            if getattr(mon, '_seeded', False):
                d = max(1, mon.max_hp() // 16)
                mon.take_damage(d)
                other = self.enemy_side.current if side is self.player_side else self.player_side.current
                other.heal(d)
                self._enqueue(['LEECH SEED saps %s!' % mon.name, None])
                if mon.fainted:
                    self._enqueue(['%s fainted!' % mon.name, 'faint'])
                    self._handle_faint(side)
                    if self.over:
                        return
            # end-of-turn status
            d, _ = self.status_logic.end_of_turn(mon, self.rng)
            if d:
                mon.take_damage(d)
                if mon.fainted:
                    self._enqueue(['%s fainted!' % mon.name, 'faint'])
                    self._handle_faint(side)
                    if self.over:
                        return
        self.phase = 'msg'

    # ---- messages ----
    def _next_msg(self):
        if not self.msg:
            self.cur_text = None
            if getattr(self, '_end_pending', False):
                self._end_pending = False
                cb = self.on_end
                self.game.scenes.pop()
                if cb:
                    cb(self.result)
            elif getattr(self, 'forced_switch', False):
                self.forced_switch = False
                self.phase = 'pokemon'
                self.party_idx = 0
            elif not self.over:
                self.phase = 'menu'
                self.menu_idx = 0
            return
        text, sfx = self.msg.pop(0)
        if sfx:
            self.game.audio.play_sfx(sfx)
        self.cur_text = TextBox(text, speed=[0, 1, 2, 4][min(3, self.game.state.options['text_speed'])],
                                tokens={'player': self.game.state.name, 'mon': ''})
        self.phase = 'msg'

    # ---- finish ----
    def _finish(self, won, fled=False, caught=False):
        self.over = True
        self.result = won
        if won and not fled and not caught and self.is_trainer:
            self._enqueue(['%s defeated %s!' % (self.game.state.name, self.enemy_side.trainer_name), None])
        self.phase = 'msg'
        self._end_pending = True

    # ---- animation helpers ----
    def _anim(self, n):
        return n if self.anim_on else 0

    def _lunge_at(self, side):
        self.lunge = self._anim(6)
        self._lunge_side = side

    def _flash_hit(self, target_key):
        """Gen-1 style: target flashes white a few times + shakes."""
        self.flash = self._anim(8)
        self._flash_target = target_key
        self.shake = max(self.shake, self._anim(8))
        self._shake_target = target_key

    def _side_key(self, side):
        return 'player' if side is self.player_side else 'enemy'

    def _white_surf(self, surf):
        """White silhouette of a sprite (for hit flashes), cached per surface."""
        key = id(surf)
        ws = self._white.get(key)
        if ws is None:
            s = surf.convert_alpha() if pygame.display.get_surface() else surf
            mask = pygame.mask.from_surface(s)
            if mask.count() == 0 and not (s.get_flags() & pygame.SRCALPHA):
                ck = s.get_colorkey() or (0, 0, 0)
                mask = pygame.mask.from_threshold(s, ck, (2, 2, 2, 2))
            ws = mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0))
            self._white[key] = ws
        return ws

    def update(self, dt):
        self.tick += 1
        if self.shake > 0:
            self.shake -= 1
        if self.anim_on:
            if self.slide > 0:
                self.slide -= 1
            if self.lunge > 0:
                self.lunge -= 1
            if self.flash > 0:
                self.flash -= 1
            if self.catch_anim > 0:
                self.catch_anim -= 1
            if self.faint_anim is not None:
                self.faint_anim['t'] -= 1
                if self.faint_anim['t'] <= 0:
                    self.faint_anim = None
            # HP bars tick down toward the real value
            for key, side in (('player', self.player_side), ('enemy', self.enemy_side)):
                mon = side.current
                if mon is None:
                    continue
                actual = mon.hp / mon.max_hp()
                disp = self._hp_disp[key]
                if disp > actual:
                    self._hp_disp[key] = max(actual, disp - max(1 / 96.0, (disp - actual) / 6.0))
        if self.phase == 'msg':
            if self.cur_text is None:
                self._next_msg()
            elif not self.cur_text.done:
                self.cur_text.update()

    # ---- render ----
    def _draw_ball(self, ren, ex, ey):
        """Pokeball throw: arcs from the player sprite to the enemy, then wobbles."""
        total = self._catch_total
        t = self.catch_anim
        bx, by = ex + 28, ey + 28
        if t > total - 10:
            p = 1 - (t - (total - 10)) / 10.0     # flight progress 0..1
            sx, sy = 24 + 28, 72 + 28
            bx = int(sx + (bx - sx) * p)
            by = int(sy + (by - sy) * p - 24 * math.sin(math.pi * p))
        else:
            rem = t
            if rem < self._catch_wobbles * 8:
                bx += 3 if (rem // 2) % 2 else -3
        for dy in range(-8, 9):
            w = int((64 - dy * dy) ** 0.5)
            for dx in range(-w, w + 1):
                edge = abs(dx) >= w - 1 or dy in (-8, 8)
                col = 3 if edge else (8 if dy < 0 else (10 if dy > 0 else 3))
                ren.px(bx + dx, by + dy, col)
        ren.px(bx, by, 10); ren.px(bx - 1, by, 10); ren.px(bx + 1, by, 10)

    def render(self, ren):
        ren.clear(0)
        pmon = self.player_side.current
        emon = self.enemy_side.current
        if pmon is None or emon is None:
            return
        # base positions
        ex, ey = 96, 24
        px, py = 24, 72
        # entry slide-in (enemy from the right, player from the left)
        if self.slide > 0:
            if 'enemy' in self._slide_sides:
                ex += self.slide * 6
            if 'player' in self._slide_sides:
                px -= self.slide * 6
        # attacker lunge toward the foe
        if self.lunge > 0 and self._lunge_side is not None:
            k = self.lunge / 6.0
            if self._lunge_side is self.player_side:
                px += int(10 * k)
            else:
                ex -= int(10 * k)
        # hit shake jitter
        if self.shake and self._shake_target == 'enemy':
            ex += (self.shake // 2 if self.shake % 2 else 0)
        if self.shake and self._shake_target == 'player':
            px -= (self.shake // 2 if self.shake % 2 else 0)
        # fainting sprite sinks out of the arena
        faint = self.faint_anim
        if faint is not None and faint['side'] == 'enemy':
            fs = battle_sprite(self.data, faint['dex'], back=False)
            ren.blit(fs, ex, ey + int((24 - faint['t']) / 24.0 * 30))
        elif self.catch_anim <= 0:
            es = battle_sprite(self.data, emon.dex, back=False)
            if self.is_trainer and self.enemy_sprite_name:
                es = trainer_sprite(self.data, self.enemy_sprite_name)
            if self.flash > 0 and self._flash_target == 'enemy' and self.flash % 2 == 0:
                es = self._white_surf(es)
            ren.blit(es, ex, ey)
        if faint is not None and faint['side'] == 'player':
            fs = battle_sprite(self.data, faint['dex'], back=True)
            ren.blit(fs, px, py + int((24 - faint['t']) / 24.0 * 30))
        else:
            ps = battle_sprite(self.data, pmon.dex, back=True)
            if self.flash > 0 and self._flash_target == 'player' and self.flash % 2 == 0:
                ps = self._white_surf(ps)
            ren.blit(ps, px, py)
        if self.catch_anim > 0:
            self._draw_ball(ren, ex, ey)
        # enemy HP box
        self._hp_box(ren, 8, 8, emon, enemy=True, frac=self._hp_disp['enemy'])
        # player HP box
        self._hp_box(ren, 88, 88, pmon, enemy=False, frac=self._hp_disp['player'])
        # text box / menu
        if self.phase in ('msg', 'intro', 'turn', 'end') or self.msg:
            self._text_box(ren)
        elif self.phase == 'menu':
            self._text_box(ren)
            self._menu_box(ren, ['FIGHT', 'BAG', 'FAKEMON', 'RUN'], self.menu_idx)
        elif self.phase == 'fight':
            self._text_box(ren)
            self._move_box(ren)
        elif self.phase == 'bag':
            self._text_box(ren)
            self._list_box(ren, [(self.data.item(i)['name'].upper(), self.game.state.count_item(i)) for i in self.bag_items], self.bag_idx, title='BAG')
        elif self.phase == 'pokemon':
            self._text_box(ren)
            self._list_box(ren, [(m.name, 'HP %d/%d' % (m.hp, m.max_hp())) for m in self.player_side.mons], self.party_idx, title='FAKEMON')

    def _hp_box(self, ren, x, y, mon, enemy, frac=None):
        ren.box(x, y, 64, 24)
        ren.draw_text(x + 4, y + 3, mon.name.upper(), 3)
        lvl = 'Lv%d' % mon.level
        ren.draw_text(x + 64 - 6 - ren.text_width(lvl), y + 3, lvl, 3)
        # hp bar (slots 6/7/8 = green/yellow/red); frac animates the tick-down
        bw = 48
        if frac is None:
            frac = mon.hp / mon.max_hp()
        ren.draw_text(x + 4, y + 11, 'HP', 3)
        ren.rect(x + 16, y + 12, bw, 4, 3)
        col = 6 if frac > 0.5625 else (7 if frac > 0.207 else 8)  # A.11 thresholds
        ren.rect(x + 16, y + 12, int(bw * frac), 4, col)
        if not enemy:
            ren.draw_text(x + 40, y + 16, '%d/%d' % (mon.hp, mon.max_hp()), 3)
        if mon.status:
            ren.draw_text(x + 4, y + 16 if enemy else y + 16, mon.status, 3)

    def _text_box(self, ren):
        ren.box(0, 96, VW, 48)
        if self.cur_text:
            lines = wrap(self.cur_text.visible(), 24)
            start = max(0, len(lines) - 3)
            for i, line in enumerate(lines[start:start + 3]):
                ren.draw_text(8, 104 + i * 9, line, 3)
            if self.cur_text.done and (self.tick // 30) % 2 == 0:
                ren.draw_text(VW - 12, 136, '▼', 3)

    def _menu_box(self, ren, opts, idx):
        w = 72
        ren.box(VW - w - 8, 96, w, 48)
        for i, o in enumerate(opts):
            col, row = i % 2, i // 2
            ren.draw_text(VW - w - 2 + col * 32, 102 + row * 14, o, 3)
        ren.draw_text(VW - w - 6 + (idx % 2) * 32, 102 + (idx // 2) * 14, '▶', 3)

    def _move_box(self, ren):
        mon = self.player_side.current
        w = 84
        ren.box(VW - w - 8, 96, w, 48)
        for i, mv in enumerate(mon.moves):
            col, row = i % 2, i // 2
            ren.draw_text(VW - w - 2 + col * 38, 102 + row * 14, mv['name'].upper()[:8], 3)
        ren.draw_text(VW - w - 6 + (self.move_idx % 2) * 38, 102 + (self.move_idx // 2) * 14, '▶', 3)
        mv = mon.moves[self.move_idx]
        ren.draw_text(8, 100, 'PP %d/%d' % (mv['pp'], mv['max_pp']), 3)

    def _list_box(self, ren, entries, idx, title=''):
        w = 88
        h = min(48, 12 + 9 * len(entries))
        ren.box(VW - w - 8, 96, w, 48)
        for i, (name, sub) in enumerate(entries[:4]):
            y = 100 + i * 11
            if i == idx:
                ren.draw_text(VW - w - 4, y, '▶', 3)
            ren.draw_text(VW - w + 4, y, name[:12], 3)
            sub = str(sub)
            ren.draw_text(VW - 12 - ren.text_width(sub), y, sub, 3)

    def exit(self):
        pass

def target_name(eff, me, foe):
    for who in eff.get('stat', {}):
        return me.name if who == 'self' else foe.name
    return me.name
