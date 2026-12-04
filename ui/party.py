"""Party screen: HP bars with Gen 1 colour thresholds (A.11), status icons (doc 7)."""
from engine.scene import Scene
from engine.renderer import VW, VH

def hp_color(mon):
    """Palette slots 6/7/8 = green / yellow / red (Amiga-grade UI palette)."""
    frac = mon.hp / mon.max_hp()
    return 6 if frac > 0.5625 else (7 if frac > 0.207 else 8)

class PartyScene(Scene):
    def __init__(self, game, battle=False, on_pick=None):
        super().__init__(game)
        self.idx = 0
        self.battle = battle
        self.on_pick = on_pick
        self.mode = 'list'   # list | actions

    def handle_input(self, inp):
        st = self.game.state
        if self.mode == 'list':
            if not st.party:
                if inp.was_pressed('b'):
                    self.game.audio.play_sfx('select')
                    self.game.scenes.pop()
                return
            if inp.was_pressed('up'):
                self.idx = (self.idx - 1) % len(st.party)
                self.game.audio.play_sfx('cursor')
            if inp.was_pressed('down'):
                self.idx = (self.idx + 1) % len(st.party)
                self.game.audio.play_sfx('cursor')
            if inp.was_pressed('a'):
                self.game.audio.play_sfx('select')
                if self.on_pick:
                    self.game.scenes.pop()
                    self.on_pick(self.idx)
                else:
                    self.mode = 'actions'
            if inp.was_pressed('b'):
                self.game.audio.play_sfx('select')
                self.game.scenes.pop()
        else:
            opts = ['SUMMARY', 'SWITCH', 'CANCEL']
            if inp.was_pressed('up') or inp.was_pressed('down'):
                self.act_idx = getattr(self, 'act_idx', 0)
                self.act_idx = (self.act_idx + (1 if inp.was_pressed('down') else -1)) % 3
                self.game.audio.play_sfx('cursor')
            if inp.was_pressed('a'):
                a = getattr(self, 'act_idx', 0)
                if a == 0:
                    self.mode = 'summary'
                elif a == 1 and len(st.party) > 1:
                    # swap with next
                    i = self.idx
                    j = (i + 1) % len(st.party)
                    st.party[i], st.party[j] = st.party[j], st.party[i]
                    self.idx = j
                    self.mode = 'list'
                else:
                    self.mode = 'list'
            if inp.was_pressed('b'):
                self.mode = 'list'
        if getattr(self, 'mode', 'list') == 'summary' and inp.was_pressed('b'):
            self.mode = 'actions'

    def render(self, ren):
        st = self.game.state
        ren.clear(0)
        if self.mode == 'summary':
            m = st.party[self.idx]
            ren.draw_text(8, 8, m.name.upper(), 3, scale=2)
            ren.draw_text(8, 32, 'Lv%d' % m.level, 3)
            ren.draw_text(8, 44, 'HP %d/%d' % (m.hp, m.max_hp()), 3)
            stats = m.stats()
            ren.draw_text(8, 60, 'ATK %d DEF %d' % (stats['atk'], stats['def']), 3)
            ren.draw_text(8, 72, 'SPA %d SPD %d SPE %d' % (stats['spa'], stats['spd'], stats['spe']), 3)
            ren.draw_text(8, 88, '/'.join(m.types), 3)
            for i, mv in enumerate(m.moves):
                ren.draw_text(8, 104 + i * 9, '%s PP %d/%d' % (mv['name'], mv['pp'], mv['max_pp']), 3)
            ren.draw_text(8, 136, 'B: BACK', 2)
            return
        for i, m in enumerate(st.party):
            y = 8 + i * 22
            if i == self.idx and self.mode in ('list', 'actions'):
                ren.draw_text(4, y + 4, '▶', 3)
            ren.draw_text(12, y, m.name.upper(), 3)
            ren.draw_text(96, y, 'Lv%d' % m.level, 3)
            # hp bar
            ren.rect(48, y + 9, 72, 5, 3)
            ren.rect(48, y + 9, int(72 * m.hp / m.max_hp()), 5, hp_color(m))
            hp_s = '%d/%d' % (m.hp, m.max_hp())
            ren.draw_text(VW - 6 - ren.text_width(hp_s), y + 9, hp_s, 3)
            if m.status:
                ren.draw_text(12, y + 10, m.status, 3)
        if self.mode == 'actions':
            ren.box(VW - 70, 96, 62, 40)
            for i, o in enumerate(['SUMMARY', 'SWITCH', 'CANCEL']):
                ren.draw_text(VW - 62, 102 + i * 11, o, 3)
            ren.draw_text(VW - 66, 102 + getattr(self, 'act_idx', 0) * 11, '▶', 3)
