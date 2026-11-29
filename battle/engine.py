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
from battle.pokemon import Pokemon, BattleVolatile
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
        Pokemon._nostalgia = self.nostalgia
        Pokemon._badges = set(game.state.badges)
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
        self.flash_ticks = 0
        self.flash_side = None   # 'player' or 'enemy'
        self.faint_ticks = 0
        self.faint_side = None
        self.ball_ticks = 0
        self.sparkle_ticks = 0
        self.sparkle_side = None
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
                p = Pokemon(m['species'], m['level'], moves=m['moves'], ot=t['name'], trainer_id=1)
                mons.append(p)
            self.enemy_side = BattleSide(mons, trainer_name=t['name'], trainer_data=t, is_player=False)
            self.is_trainer = True
            self.intro_text = '%s %s wants to battle!' % (t['cls'], t['name']) if t['cls'] != 'Rival' else '%s wants to battle!' % t['name']
            self.enemy_sprite_name = t.get('sprite')
        self.ai = TrainerAI(self.enemy_side.trainer_data['ai'] if self.is_trainer else 'basic', self.rng)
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
        self.forced_switch = False
        self._end_pending = False
        self._pending_evo = None
        self._awaiting_evo = False
        self._finish_after_evo = False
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
    def handle_input(self, inp) -> None:
        if self.over and self.phase != 'msg':
            return
        if self.phase == 'msg':
            if self._awaiting_evo and self._pending_evo is not None:
                if inp.was_pressed('a') or inp.was_pressed('b'):
                    mon, target, old_name = self._pending_evo
                    self._pending_evo = None
                    self._awaiting_evo = False
                    if inp.was_pressed('b'):
                        self._enqueue(['%s stopped evolving.' % old_name, 'bump'])
                    else:
                        mon.evolve(target)
                        self.game.state.pokedex_seen.add(mon.dex)
                        self._enqueue(['%s became %s!' % (old_name, mon.name), 'evo'])
                    if self._finish_after_evo:
                        self._finish_after_evo = False
                        self._finish(won=True)
                    self._next_msg()
                return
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
                cur = self.player_side.current
                if cur.volatile.bound or cur.volatile.trapped:
                    self._enqueue(['Can\'t escape!', 'bump'])
                    self.phase = 'msg'
                    return
                self.game.audio.play_sfx('select')
                self.actions['player'] = ('switch', idx)
                self._enemy_action()
            return

    def _build_bag(self):
        st = self.game.state
        self.bag_items = [iid for iid, c in st.bag.items() if self.data.item(iid).get('usable_battle')]

    def _use_bag_item(self, item_id):
        st = self.game.state
        item = self.data.item(item_id)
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
        if item.get('stone'):
            target = self.player_side.current.item_evolution_target(item_id)
            if target is not None:
                mon = self.player_side.current
                old_name = mon.name
                mon.evolve(target)
                st.remove_item(item_id)
                self.game.state.pokedex_seen.add(mon.dex)
                self._enqueue(['%s evolved into %s!' % (old_name, mon.name), 'evo'])
                self.actions['player'] = ('item', item_id)
                self._enemy_action()
                return
            self._enqueue(['It won\'t have any effect.', 'bump'])
            self.phase = 'msg'
            return
        if item.get('flee'):
            st.remove_item(item_id)
            self._enqueue(['Got away safely!', None])
            self._finish(won=True, fled=True)
            return
        self._enqueue(['It won\'t have any effect.', 'bump'])
        self.phase = 'msg'

    def _try_run(self):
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
        acts.sort(key=lambda a: (a[0], a[1]))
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
        old.volatile = BattleVolatile()
        side.active = idx
        new = side.current
        side.participants.add(idx)
        if side.is_player:
            self._enqueue(['Go! %s!' % new.name, None])
        else:
            self._enqueue(['%s sent out %s!' % (side.trainer_name, new.name), None])

    def _do_ball(self, side, item_id):
        if not side.is_player:
            return
        target = self.enemy_side.current
        item = self.data.item(item_id)
        self._enqueue(['%s threw a %s!' % (self.game.state.name, item['name'].upper()), 'throw'])
        self.ball_ticks = 16
        caught, wobbles, msg = self.capture_logic.attempt(target, item_id, self.rng)
        for _ in range(wobbles):
            self.game.audio.play_sfx('wobble')
        if self.game.state.safari_mode:
            self.game.state.safari_balls = max(0, self.game.state.safari_balls - 1)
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
        # semi-invulnerable target
        if foe_mon.volatile.semi and mv.get('effect', {}).get('two_turn') is None and mv['name'] not in ('Swift',):
            self._enqueue(['But it missed!', 'bump'])
            return
        # accuracy (1/256 bug fixed in modern mode, doc A.2/6.1)
        acc = mv['accuracy']
        # accuracy/evasion stage modifiers (doc 6.1)
        def _acc_mult(stage):
            if stage >= 0:
                return (3 + stage) / 3.0
            return 3.0 / (3 - stage)
        me_acc = me.volatile.stages.get('acc', 0)
        foe_eva = foe_mon.volatile.stages.get('eva', 0)
        acc_mod = _acc_mult(me_acc) / _acc_mult(foe_eva)
        if mv.get('never_miss') or me.volatile.lock:
            hit = True
        else:
            if self.nostalgia:
                adj = min(255, int(acc * acc_mod * 255 // 100))
                hit = self.rng.randrange(256) < adj
            else:
                hit = self.rng.random() * 100 < (acc * acc_mod)
        if not hit:
            self._enqueue(['But it missed!', 'bump'])
            return
        eff = mv.get('effect', {})
        # two-turn moves
        if me.volatile.charging == mv_slot['name'] and mv.get('power', 0) > 0:
            me.volatile.charging = None
            me.volatile.semi = False
        elif eff.get('two_turn') == 'semi':
            me.volatile.semi = True
            me.volatile.charging = mv_slot['name']
            self._enqueue(['%s flew up high!' % me.name if mv_slot['name'] == 'Fly' else '%s is glowing!' % me.name, None])
            return
        elif eff.get('two_turn') == 'charge':
            me.volatile.charging = mv_slot['name']
            self._enqueue(['%s is charging power!' % me.name, None])
            return
        # status moves
        if mv['category'] == 'status':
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
        self.shake = 8
        self.flash_ticks = 6
        self.flash_side = 'enemy' if side is self.player_side else 'player'
        self._shake_target = 'enemy' if side is self.player_side else 'player'
        self.game.audio.play_sfx('hit' if eff_mult < 2 else 'superhit')
        if crit:
            self.shake = 12
            self._shake_target = 'enemy' if side is self.player_side else 'player'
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
        # partial trap (Bind/Wrap/Clamp): lock target in for N turns
        if eff.get('bind') and dmg > 0 and not foe_mon.fainted:
            lo, hi = eff['bind']
            turns = self.rng.randint(lo, hi)
            foe_mon.volatile.bound = turns
            foe_mon.volatile.bound_by = me
            self._enqueue(['%s was trapped!' % foe_mon.name, None])
        # Mean Look / Spider Web: prevent switching
        if eff.get('trap') and not foe_mon.fainted:
            foe_mon.volatile.trapped = True
            self._enqueue(['%s can no longer escape!' % foe_mon.name, None])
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
        dmg, eff_mult, crit = self.strategy.damage(me, foe_mon, mv, self.chart, self.rng)
        dmg = max(1, dmg)
        foe_mon.take_damage(dmg)
        self.shake = 8
        self.flash_ticks = 6
        self.flash_side = 'enemy' if side is self.player_side else 'player'
        self._shake_target = 'enemy' if side is self.player_side else 'player'
        self.game.audio.play_sfx('hit' if eff_mult < 2 else 'superhit')
        if crit:
            self.shake = 12
            self._shake_target = 'enemy' if side is self.player_side else 'player'
            self._enqueue(['A critical hit!', None])
        if eff_mult >= 2:
            self._enqueue(['It\'s super effective!', None])
        elif eff_mult < 1:
            self._enqueue(['It\'s not very effective...', None])
        r = max(1, int(dmg * (0.5 if self.nostalgia else mv['effect'].get('recoil', 0.25))))
        me.take_damage(r)
        self.flash_ticks = 4
        self.flash_side = 'player' if side is self.player_side else 'enemy'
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
            if not foe_mon.volatile.confused:
                foe_mon.volatile.confused = True
                self._enqueue(['%s became confused!' % foe_mon.name, None])
        if eff.get('flinch') and self.rng.random() < eff['flinch']:
            foe_mon.volatile.flinch = True

    def _apply_stat_stage(self, mon, key, delta, side):
        stages = mon.volatile.stages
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
            self._enqueue(['%s regained health!' % me.name, 'heal'])
            if eff.get('rest'):
                me.cure_status()
                me.status = 'SLP'
                me.sleep_turns = 2
                self._enqueue(['%s slept and became healthy!' % me.name, None])
        elif eff.get('stat'):
            target = me
            for who, changes in eff['stat'].items():
                target = me if who == 'self' else foe_mon
                for k, v in changes.items():
                    self._apply_stat_stage(target, k, v, side if who == 'self' else foe)
            self._enqueue(['%s\'s %s rose!' % (target.name, 'stat'), None])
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
            foe_mon.volatile.seeded = True
            self._enqueue(['%s was seeded!' % foe_mon.name, None])
        elif eff.get('screen'):
            me.volatile.screen = eff['screen']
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
        self.faint_ticks = 18
        self.faint_side = 'enemy' if side is self.enemy_side else 'player'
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
            # EXP All: spread a reduced share to non-participants (doc 6.6)
            if self.game.state.options.get('exp_all'):
                share = max(1, exp // 2)
                for i, m in enumerate(self.player_side.mons):
                    if i in self.player_side.participants:
                        continue
                    if m.fainted:
                        continue
                    self._award_exp(m, share)
            # EXP Share held item: holder gets a share even if not a participant
            share = max(1, exp // 2)
            for i, m in enumerate(self.player_side.mons):
                if i in self.player_side.participants:
                    continue
                if m.fainted:
                    continue
                if getattr(m, 'held_item', None) == 'exp_share':
                    self._award_exp(m, share)
            if self._alive_mons(self.enemy_side):
                self._enemy_send_next()
            else:
                if self._pending_evo is not None:
                    self._finish_after_evo = True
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
                self.sparkle_ticks = 20
                self.sparkle_side = 'player' if mon in self.player_side.mons else 'enemy'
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
                self._pending_evo = (mon, ev[1], old_name)
                self._enqueue(['What? %s is evolving!' % old_name, 'evo'], )

    def _end_turn(self):
        if self.over:
            return
        for side in (self.player_side, self.enemy_side):
            mon = side.current
            if mon.fainted:
                continue
            # confusion self-hit
            if mon.volatile.confused:
                if self.rng.random() < 0.5:
                    dmg = max(1, int(mon.stat('atk') * 0.2))
                    mon.take_damage(dmg)
                    self._enqueue(['%s is confused!' % mon.name, None])
                    self._enqueue(['It hurt itself in its confusion!', 'hit'])
                    if mon.fainted:
                        self._enqueue(['%s fainted!' % mon.name, 'faint'])
                        self._handle_faint(side)
                        if self.over:
                            return
            # flinch
            if mon.volatile.flinch:
                mon.volatile.flinch = False
            # leech seed
            if mon.volatile.seeded:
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
            # bound / partial trap damage
            if getattr(mon, 'volatile', None) and mon.volatile.bound:
                mon.volatile.bound -= 1
                d = max(1, mon.max_hp() // 16)
                mon.take_damage(d)
                self._enqueue(['%s is hurt by the bind!' % mon.name, 'hit'])
                if mon.fainted:
                    self._enqueue(['%s fainted!' % mon.name, 'faint'])
                    self._handle_faint(side)
                    if self.over:
                        return
                if mon.volatile.bound <= 0:
                    mon.volatile.bound = 0
                    mon.volatile['bound_by'] = None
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
            if self._pending_evo is not None:
                self._awaiting_evo = True
                self.phase = 'msg'
                return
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

    def update(self, dt) -> None:
        self.tick += 1
        if self.shake > 0:
            self.shake -= 1
        if self.flash_ticks > 0:
            self.flash_ticks -= 1
        if self.faint_ticks > 0:
            self.faint_ticks -= 1
        if self.ball_ticks > 0:
            self.ball_ticks -= 1
        if self.sparkle_ticks > 0:
            self.sparkle_ticks -= 1
        if self.phase == 'msg':
            if self.cur_text is None:
                self._next_msg()
            elif not self.cur_text.done:
                self.cur_text.update()

    # ---- render ----
    def render(self, ren) -> None:
        ren.clear(0)
        pmon = self.player_side.current
        emon = self.enemy_side.current
        if pmon is None or emon is None:
            return
        # enemy sprite
        es = battle_sprite(self.data, emon.dex, back=False)
        if self.is_trainer and self.enemy_sprite_name:
            es = trainer_sprite(self.data, self.enemy_sprite_name)
        ex = 96 + (self.shake // 2 if self.shake % 2 else 0) if (self.shake and self._shake_target == 'enemy') else 96
        ey = 24
        if self.faint_side == 'enemy' and self.faint_ticks > 0:
            ey = 24 + (18 - self.faint_ticks) * 2
        # hit flash: blink sprite
        draw_enemy = not (self.flash_side == 'enemy' and self.flash_ticks > 0 and (self.flash_ticks % 2 == 0))
        if draw_enemy:
            ren.blit(es, ex, ey)
        # ball throw animation
        if self.ball_ticks > 0:
            prog = 1.0 - (self.ball_ticks / 16.0)
            bx = int(24 + (96 - 24) * prog)
            by = int(72 + (24 - 72) * prog - 12 * (prog * (1 - prog)) * 4)
            ren.rect(bx, by, 4, 4, 3)
        # player back sprite
        ps = battle_sprite(self.data, pmon.dex, back=True)
        px = 24 - (self.shake // 2 if self.shake % 2 else 0) if (self.shake and self._shake_target == 'player') else 24
        py = 72
        if self.faint_side == 'player' and self.faint_ticks > 0:
            py = 72 + (18 - self.faint_ticks) * 2
        draw_player = not (self.flash_side == 'player' and self.flash_ticks > 0 and (self.flash_ticks % 2 == 0))
        if draw_player:
            ren.blit(ps, px, py)
        # level-up sparkle
        if self.sparkle_ticks > 0:
            side = self.sparkle_side
            base_x = 96 if side == 'enemy' else 24
            base_y = 24 if side == 'enemy' else 72
            for i in range(6):
                ang = (self.sparkle_ticks * 3 + i * 60) % 360
                import math
                rx = base_x + int(20 * math.cos(math.radians(ang)))
                ry = base_y + int(20 * math.sin(math.radians(ang)))
                if 0 <= rx < VW and 0 <= ry < VH:
                    ren.rect(rx, ry, 2, 2, 1)
        # enemy HP box
        self._hp_box(ren, 8, 8, emon, enemy=True)
        # player HP box
        self._hp_box(ren, 88, 88, pmon, enemy=False)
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

    def _hp_box(self, ren, x, y, mon, enemy):
        ren.rect(x, y, 64, 24, 0)
        ren.rect(x + 1, y + 1, 62, 22, 3, fill=False)
        ren.draw_text(x + 4, y + 3, mon.name.upper(), 3)
        lvl = 'Lv%d' % mon.level
        ren.draw_text(x + 64 - 6 - ren.text_width(lvl), y + 3, lvl, 3)
        # hp bar
        bw = 48
        frac = mon.hp / mon.max_hp()
        ren.draw_text(x + 4, y + 11, 'HP', 3)
        ren.rect(x + 16, y + 12, bw, 4, 3)
        col = 1 if frac > 0.5625 else (2 if frac > 0.207 else 3)  # A.11 thresholds
        ren.rect(x + 16, y + 12, int(bw * frac), 4, col)
        if not enemy:
            ren.draw_text(x + 40, y + 16, '%d/%d' % (mon.hp, mon.max_hp()), 3)
        if mon.status:
            # status icon: small colored square
            col = {'BRN': 2, 'PSN': 3, 'PAR': 2, 'SLP': 1, 'FRZ': 1, 'TOX': 3}.get(mon.status, 3)
            ren.rect(x + 4, y + 16, 6, 6, col)
            ren.draw_text(x + 12, y + 16 if enemy else y + 16, mon.status, 3)

    def _text_box(self, ren):
        ren.rect(0, 96, VW, 48, 0)
        ren.rect(0, 96, VW, 48, 3, fill=False)
        if self.cur_text:
            lines = wrap(self.cur_text.visible(), 24)
            start = max(0, len(lines) - 3)
            for i, line in enumerate(lines[start:start + 3]):
                ren.draw_text(8, 104 + i * 9, line, 3)
            if self.cur_text.done and (self.tick // 30) % 2 == 0:
                ren.draw_text(VW - 12, 136, '▼', 3)

    def _menu_box(self, ren, opts, idx):
        w = 72
        ren.rect(VW - w - 8, 96, w, 48, 0)
        ren.rect(VW - w - 8, 96, w, 48, 3, fill=False)
        for i, o in enumerate(opts):
            col, row = i % 2, i // 2
            ren.draw_text(VW - w - 2 + col * 32, 102 + row * 14, o, 3)
        ren.draw_text(VW - w - 6 + (idx % 2) * 32, 102 + (idx // 2) * 14, '▶', 3)

    def _move_box(self, ren):
        mon = self.player_side.current
        w = 84
        ren.rect(VW - w - 8, 96, w, 48, 0)
        ren.rect(VW - w - 8, 96, w, 48, 3, fill=False)
        for i, mv in enumerate(mon.moves):
            col, row = i % 2, i // 2
            ren.draw_text(VW - w - 2 + col * 38, 102 + row * 14, mv['name'].upper()[:8], 3)
        ren.draw_text(VW - w - 6 + (self.move_idx % 2) * 38, 102 + (self.move_idx // 2) * 14, '▶', 3)
        mv = mon.moves[self.move_idx]
        ren.draw_text(8, 100, 'PP %d/%d' % (mv['pp'], mv['max_pp']), 3)

    def _list_box(self, ren, entries, idx, title=''):
        w = 88
        h = min(48, 12 + 9 * len(entries))
        ren.rect(VW - w - 8, 96 - 0, w, 48, 0)
        ren.rect(VW - w - 8, 96, w, 48, 3, fill=False)
        for i, (name, sub) in enumerate(entries[:4]):
            y = 100 + i * 11
            if i == idx:
                ren.draw_text(VW - w - 4, y, '▶', 3)
            ren.draw_text(VW - w + 4, y, name[:12], 3)
            sub = str(sub)
            ren.draw_text(VW - 12 - ren.text_width(sub), y, sub, 3)

    def exit(self) -> None:
        pass
