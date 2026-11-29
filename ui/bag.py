"""Bag with pockets: Items / Balls / TMs-HMs / Key Items (doc 7). SELECT reorders (C.1)."""
from engine.scene import Scene
from engine.renderer import VW, VH

POCKETS = ['items', 'balls', 'tms', 'key']

class BagScene(Scene):
    def __init__(self, game, battle=False, on_pick=None):
        super().__init__(game)
        self.battle = battle
        self.on_pick = on_pick
        self.pocket = 0
        self.idx = 0
        self.reorder = False
        self.reorder_from = None

    def _items(self):
        st = self.game.state
        pocket = POCKETS[self.pocket]
        return [(iid, c) for iid, c in st.bag.items() if self.game.data.item(iid)['pocket'] == pocket]

    def handle_input(self, inp):
        st = self.game.state
        items = self._items()
        if inp.was_pressed('left') or inp.was_pressed('right'):
            self.pocket = (self.pocket + (1 if inp.was_pressed('right') else -1)) % 4
            self.idx = 0
            self.game.audio.play_sfx('cursor')
        if inp.was_pressed('select'):
            self.reorder = not self.reorder
            self.reorder_from = self.idx if self.reorder else None
            self.game.audio.play_sfx('select')
        if not items:
            if inp.was_pressed('b'):
                self.game.scenes.pop()
            return
        if inp.was_pressed('up'):
            self.idx = (self.idx - 1) % len(items)
            self.game.audio.play_sfx('cursor')
        if inp.was_pressed('down'):
            self.idx = (self.idx + 1) % len(items)
            self.game.audio.play_sfx('cursor')
        if inp.was_pressed('a'):
            iid = items[self.idx][0]
            self.game.audio.play_sfx('select')
            if self.reorder:
                # swap in bag dict order: rebuild dict
                keys = list(st.bag.keys())
                a, b = self.reorder_from, self.idx
                if a != b:
                    keys[a], keys[b] = keys[b], keys[a]
                    st.bag = {k: st.bag[k] for k in keys}
                self.reorder = False
                return
            if self.on_pick:
                self.game.scenes.pop()
                self.on_pick(iid)
                return
            self._use_field(iid)
        if inp.was_pressed('b') and not self.reorder:
            self.game.scenes.pop()

    def _use_field(self, iid):
        st = self.game.state
        item = self.game.data.item(iid)
        from ui.dialogue import DialogueScene
        from ui.party import PartyScene
        if item.get('heal_hp') or item.get('cure') or item.get('revive') or item.get('stone') or item.get('trade') or item.get('rare_candy') or item.get('vitamin') or item.get('tm'):
            def pick(i):
                mon = st.party[i]
                if item.get('stone'):
                    evo = None
                    for e in mon.species.get('evolution', []):
                        if e.get('method') == 'stone' and e.get('stone') == item['stone']:
                            evo = e['to']
                    if evo:
                        old = mon.name
                        mon.evolve(evo)
                        st.pokedex_seen.add(evo)
                        st.remove_item(iid)
                        self.game.audio.play_sfx('evo')
                        self.game.scenes.push(DialogueScene(self.game, ['%s became %s!' % (old, mon.name)]))
                    else:
                        self.game.scenes.push(DialogueScene(self.game, ['It won\'t have any effect.']))
                    return
                if item.get('trade'):
                    evo = mon.trade_evolution_target()
                    if evo:
                        old = mon.name
                        mon.evolve(evo)
                        st.pokedex_seen.add(evo)
                        st.remove_item(iid)
                        self.game.audio.play_sfx('evo')
                        self.game.scenes.push(DialogueScene(self.game, ['%s became %s!' % (old, mon.name)]))
                    else:
                        self.game.scenes.push(DialogueScene(self.game, ['It won\'t have any effect.']))
                    return
                if item.get('heal_hp'):
                    amt = mon.max_hp() if item['heal_hp'] == 'full' else item['heal_hp']
                    if mon.hp >= mon.max_hp():
                        self.game.scenes.push(DialogueScene(self.game, ['HP is full!']))
                        return
                    mon.heal(amt)
                    st.remove_item(iid)
                    self.game.audio.play_sfx('heal')
                    self.game.scenes.push(DialogueScene(self.game, ['%s recovered %d HP!' % (mon.name, amt if item['heal_hp'] != 'full' else mon.max_hp())]))
                    return
                if item.get('cure'):
                    if mon.status == item['cure'].upper() or (item['cure'] == 'psn' and mon.status == 'TOX'):
                        mon.cure_status()
                        st.remove_item(iid)
                        self.game.scenes.push(DialogueScene(self.game, ['Cured!']))
                    else:
                        self.game.scenes.push(DialogueScene(self.game, ['It won\'t have any effect.']))
                    return
                if item.get('revive'):
                    if mon.fainted:
                        mon.hp = int(mon.max_hp() * item['revive'])
                        mon.cure_status()
                        st.remove_item(iid)
                        self.game.scenes.push(DialogueScene(self.game, ['%s was revived!' % mon.name]))
                    else:
                        self.game.scenes.push(DialogueScene(self.game, ['It won\'t have any effect.']))
                    return
                if item.get('rare_candy'):
                    if mon.level < 100:
                        st.remove_item(iid)
                        events = mon.gain_exp(mon.exp_to_next() or 1)
                        self.game.scenes.push(DialogueScene(self.game, ['%s grew to level %d!' % (mon.name, mon.level)]))
                    return
                if item.get('vitamin'):
                    k = item['vitamin']
                    mon.evs[k] = min(252, mon.evs[k] + 10)
                    st.remove_item(iid)
                    self.game.scenes.push(DialogueScene(self.game, ['%s\'s %s rose!' % (mon.name, k.upper())]))
                    return
                if item.get('tm'):
                    mv = item['move']
                    if item.get('hm') and not st.has_item('hm01') and item.get('hm'):
                        pass
                    compat = st.party[i].species.get('tm', [])
                    tm_id = [k for k, v in self.game.data.items.items() if v.get('move') == mv and v.get('tm')][0].upper()
                    if tm_id in compat or item.get('hm'):
                        md = self.game.data.move(mv)
                        if len(mon.moves) < 4:
                            mon.moves.append({'name': self.game.data.move_name(mv), 'pp': md['pp'], 'max_pp': md['pp']})
                        else:
                            mon.moves[-1] = {'name': self.game.data.move_name(mv), 'pp': md['pp'], 'max_pp': md['pp']}
                        if not (item.get('hm') and st.options.get('reusable_tm', True)):
                            st.remove_item(iid)
                        self.game.scenes.push(DialogueScene(self.game, ['%s learned %s!' % (mon.name, mv.upper())]))
                    else:
                        self.game.scenes.push(DialogueScene(self.game, ['%s can\'t learn %s!' % (mon.name, mv.upper())]))
                    return
            self.game.scenes.push(PartyScene(self.game, on_pick=pick))
            return
        if item.get('repel'):
            st.repel_steps = item['repel']
            st.remove_item(iid)
            self.game.scenes.push(DialogueScene(self.game, ['Repel active for %d steps!' % item['repel']]))
            return
        if item.get('exp_all'):
            st.options['exp_all'] = not st.options.get('exp_all', False)
            state = 'ON' if st.options['exp_all'] else 'OFF'
            self.game.scenes.push(DialogueScene(self.game, ['EXP All %s!' % state]))
            return
        if item.get('held'):
            def pick(i):
                mon = st.party[i]
                mon.held_item = iid
                st.remove_item(iid)
                self.game.scenes.push(DialogueScene(self.game, ['%s is now holding %s!' % (mon.name, item['name'])]))
                return
            from ui.party import PartyScene
            self.game.scenes.push(PartyScene(self.game, on_pick=pick))
            return
        if item.get('escape_rope'):
            mc = st.last_center
            from overworld.scene import OverworldScene
            ow = self.game.scenes.top()
            if isinstance(ow, OverworldScene):
                st.remove_item(iid)
                ow.warp_to(mc[0], mc[1], mc[2], 'S')
            return
        if iid == 'hm02':
            if 'thunder' in st.badges and any('Fly' in [mv['name'] for mv in mon.moves] for mon in st.party):
                from overworld.scene import OverworldScene
                ow = self.game.scenes.top()
                if isinstance(ow, OverworldScene):
                    mc = st.last_center
                    st.flying_ticks = 30
                    ow.warp_to(mc[0], mc[1], mc[2], 'S')
                    self.game.scenes.push(DialogueScene(self.game, ['Flew to %s!' % mc[0].replace('_',' ').upper()]))
                return
            self.game.scenes.push(DialogueScene(self.game, ['Can\'t fly here.']))
            return
        if iid == 'hm05':
            if any('Flash' in [mv['name'] for mv in mon.moves] for mon in st.party):
                st.flags['flash'] = True
                self.game.scenes.push(DialogueScene(self.game, ['The area was lit up!']))
                return
            self.game.scenes.push(DialogueScene(self.game, ['Can\'t use here.']))
            return
        self.game.scenes.push(DialogueScene(self.game, [item.get('desc', '...')]))

    def render(self, ren):
        ren.clear(0)
        st = self.game.state
        ren.draw_text(8, 6, 'BAG', 3, scale=2)
        # pocket tabs
        for i, p in enumerate(['ITEMS', 'BALLS', 'TM/HM', 'KEY']):
            ren.draw_text(8 + i * 38, 30, ('<' + p + '>') if i == self.pocket else p, 3 if i == self.pocket else 2)
        items = self._items()
        if not items:
            ren.draw_text(8, 48, '(empty)', 3)
        for i, (iid, c) in enumerate(items[:9]):
            y = 44 + i * 11
            if i == self.idx:
                ren.draw_text(4, y, '▶', 3)
            name = self.game.data.item(iid)['name'].upper()
            ren.draw_text(12, y, name[:16], 3)
            ren.draw_text(VW - 20, y, 'x%d' % c, 3)
        ren.draw_text(8, 136, 'SELECT: REORDER   B: BACK', 2)
