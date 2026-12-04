"""Stack-based event script interpreter (doc 4.4). Ops:
text, menu, give_item, take_item, give_mon, set_flag, clear_flag, if_flag,
if_not_flag, set_var, set_state_var, add_state_var, if_var_eq, if_money,
take_money, warp, battle, battle_dynamic, move_npc, heal, sound,
music, give_badge, mart, pc, choice_starter, autosave, trade, end."""
from battle.pokemon import Pokemon

class ScriptRunner:
    def __init__(self, game, scene, script, on_done=None, vars=None):
        self.game = game
        self.scene = scene
        self.queue = list(script)
        self.vars = vars or {}
        self.on_done = on_done
        self.waiting = False
        self.done = False

    def start(self):
        self._advance()

    def resume(self):
        if self.waiting:
            self.waiting = False
            self._advance()

    def _tokens(self):
        st = self.game.state
        t = {'player': st.name, 'rival': st.rival_name, 'mon': self.vars.get('mon', ''),
             'money': st.money}
        return t

    def _advance(self):
        st = self.game.state
        while self.queue:
            op = self.queue.pop(0)
            name = op[0]
            if name == 'end':
                self.queue.clear()
                break
            elif name == 'text':
                self._block_text(op[1])
                return
            elif name == 'menu':
                self._block_menu(op[1], op[2])
                return
            elif name == 'if_flag':
                branch = op[2] if op[1] in st.flags else op[3]
                self.queue = list(branch) + self.queue
            elif name == 'if_not_flag':
                branch = op[2] if op[1] not in st.flags else op[3]
                self.queue = list(branch) + self.queue
            elif name == 'set_flag':
                st.flags[op[1]] = True
            elif name == 'clear_flag':
                st.flags.pop(op[1], None)
            elif name == 'set_var':
                self.vars[op[1]] = op[2]
            elif name == 'set_state_var':
                st.vars[op[1]] = op[2]
            elif name == 'add_state_var':
                st.vars[op[1]] = st.vars.get(op[1], 0) + op[2]
            elif name == 'if_var_eq':
                var = self.vars.get(op[1], st.vars.get(op[1]))
                branch = op[3] if var == op[2] else op[4]
                self.queue = list(branch) + self.queue
            elif name == 'if_money':
                branch = op[2] if st.money >= op[1] else op[3]
                self.queue = list(branch) + self.queue
            elif name == 'take_money':
                st.money = max(0, st.money - op[1])
            elif name == 'give_item':
                ok = st.add_item(op[1], op[2] if len(op) > 2 else 1)
                self.vars['bag_full'] = not ok
                if ok:
                    self.game.audio.play_sfx('item')
            elif name == 'take_item':
                n = op[2] if len(op) > 2 else 1
                st.remove_item(op[1], min(n, st.count_item(op[1])))   # clamp: "take all" works
            elif name == 'give_mon':
                dex, level = op[1], op[2]
                mon = Pokemon(dex, level, ot=st.name, trainer_id=st.flags.get('_pid', 0))
                where = st.add_mon(mon)
                self.vars['mon'] = mon.name
                st.pokedex_seen.add(dex)
                st.pokedex_caught.add(dex)
                self.vars['got_where'] = where
                self.game.audio.play_sfx('caught')
            elif name == 'warp':
                self.scene.warp_to(op[1], op[2], op[3], op[4] if len(op) > 4 else 'S')
                # load_map keeps the same scene object, so the runner is NOT
                # dropped: mark it done or handle_input blocks movement forever
                # (latent bug in the viridian gym door gate, now reachable)
                self.done = True
                return
            elif name == 'battle':
                self._block_battle(op[1], op[2] if len(op) > 2 else None, dynamic=False)
                return
            elif name == 'battle_dynamic':
                self._block_battle(op[1], op[2] if len(op) > 2 else None, dynamic=True)
                return
            elif name == 'move_npc':
                npc = self.scene.npcs.get(op[1])
                if npc:
                    npc.move_to(op[2], op[3], op[4] if len(op) > 4 else None)
            elif name == 'heal':
                st.heal_party()
                # blacking out / ESCAPE ROPE returns here (the last healed spot)
                st.last_center = [self.scene.world.current, self.scene.player.x, self.scene.player.y]
            elif name == 'sound':
                self.game.audio.play_sfx(op[1])
            elif name == 'music':
                self.game.audio.play_music(op[1])
            elif name == 'give_badge':
                if op[1] not in st.badges:
                    st.badges.append(op[1])
            elif name == 'mart':
                self._block_mart(op[1])
                return
            elif name == 'pc':
                self._block_pc()
                return
            elif name == 'trade':
                self._block_trade(op[1])
                return
            elif name == 'choice_starter':
                self._choice_starter(op[1])
                return
            elif name == 'autosave':
                from engine import save as save_mod
                save_mod.save_game(save_mod.AUTOSAVE_FILE, st.serialize())
            else:
                raise ValueError('unknown script op: %r' % (op,))
        if not self.queue:
            self.done = True
            if self.on_done:
                self.on_done()

    # ---- blocking ops ----
    def _block_text(self, text):
        from ui.dialogue import DialogueScene
        self.waiting = True
        self.game.scenes.push(DialogueScene(self.game, [text], tokens=self._tokens(),
                                             on_done=self.resume, speed=self.game.state.options['text_speed']))

    def _block_menu(self, options, var):
        from ui.menu import MenuScene
        self.waiting = True
        def on_choice(i):
            self.vars[var] = i
            self.resume()
        self.game.scenes.push(MenuScene(self.game, options, on_choice=on_choice))

    def _block_trade(self, trade_id):
        """NPC trade (data/trades.json): pick a party mon; if its species matches
        the trade's want_species it is swapped for the offer mon (new OT)."""
        from ui.party import PartyScene
        from ui.dialogue import DialogueScene
        st = self.game.state
        tr = self.game.data.trade(trade_id)
        want = tr['want_species']; offer = tr['offer_species']
        want_name = self.game.data.species(want)['name'].upper()
        offer_name = self.game.data.species(offer)['name'].upper()
        self.waiting = True
        def pick(i):
            # PartyScene pops itself before calling on_pick - do not pop again
            mon = st.party[i] if 0 <= i < len(st.party) else None
            if mon is None or mon.dex != want:
                self.game.scenes.push(DialogueScene(self.game,
                    ['%s: I only trade for a %s!' % (tr['npc'], want_name)],
                    on_done=self.resume, speed=st.options['text_speed']))
                return
            st.party.pop(i)
            new = Pokemon(offer, tr['level'], ot=tr['npc'], trainer_id=st.flags.get('_pid', 0),
                          rng=getattr(self.game, 'rng', None))
            new.traded = True
            where = st.add_mon(new)
            st.pokedex_seen.add(offer)
            st.pokedex_caught.add(offer)
            st.pokedex_seen.add(mon.dex)
            self.game.audio.play_sfx('caught')
            self.vars['mon'] = new.name
            self.vars['got_where'] = where
            self.game.scenes.push(DialogueScene(self.game,
                ['%s: Thanks! Here, take my %s!' % (tr['npc'], offer_name),
                 'Traded %s for %s!' % (want_name, offer_name)],
                on_done=self.resume, speed=st.options['text_speed']))
        if not st.party:
            self.game.scenes.push(DialogueScene(self.game,
                ['%s: Come back when you have a FAKEMON!' % tr['npc']],
                on_done=self.resume, speed=st.options['text_speed']))
            return
        self.game.scenes.push(PartyScene(self.game, on_pick=pick))

    def _block_battle(self, trainer_id, win_flag, dynamic):
        st = self.game.state
        if dynamic and trainer_id == 'rival1':
            starter = self.vars.get('starter_dex', st.rival_starter or 1)
            counter = {1: 'charmander', 4: 'squirtle', 7: 'bulbasaur'}.get(starter, 'charmander')
            trainer_id = 'rival1_' + counter
        self.waiting = True
        def on_end(won):
            if won:
                if win_flag:
                    st.flags[win_flag] = True
                if hasattr(self.scene, 'encounters_after_battle'):
                    self.scene.encounters_after_battle()
                self.resume()
            else:
                self.scene.whiteout()
        self.game.start_battle(trainer_id=trainer_id, on_end=on_end)

    def _block_mart(self, stock):
        from ui.shop import ShopScene
        self.waiting = True
        self.game.scenes.push(ShopScene(self.game, stock, on_done=self.resume))

    def _block_pc(self):
        from ui.pc import PCScene
        self.waiting = True
        self.game.scenes.push(PCScene(self.game, on_done=self.resume))

    def _choice_starter(self, dex):
        st = self.game.state
        mon = Pokemon(dex, 5, ot=st.name, trainer_id=0)
        st.add_mon(mon)
        st.pokedex_seen.add(dex)
        st.pokedex_caught.add(dex)
        st.flags['got_starter'] = True
        st.flags['chose_starter'] = True
        st.rival_starter = {1: 4, 4: 7, 7: 1}[dex]
        self.vars['mon'] = mon.name
        self.vars['starter_dex'] = dex
        self.game.audio.play_sfx('caught')
        expanded = [
            ['text', 'OAK: So! You want the {mon} FAKEMON!'],
            ['text', '{intro:got_mon}'],
            ['move_npc', 'rival', 7, 5, 'W'],
            ['text', '{intro:rival_picks}'],
            ['battle_dynamic', 'rival1', 'rival1_done'],
            ['text', '{intro:after_rival}'],
            ['text', 'OAK: If you want to catch wild FAKEMON, buy FAKE BALLS at the MART! Head to VIRIDIAN CITY, north!'],
        ]
        # rival_picks token needs the counter mon name
        counter = {1: 4, 4: 7, 7: 1}[dex]
        from data import get_data
        self.vars['mon'] = get_data().species(counter)['name']
        expanded[3] = ['text', 'RIVAL: I\'ll take the %s, then! Come on, I\'ll take you on!' % self.vars['mon']]
        self.vars['mon'] = mon.name
        expanded[1] = ['text', 'OAK: {player} got the %s!' % mon.name]
        self.queue = expanded + self.queue
        self._advance()
