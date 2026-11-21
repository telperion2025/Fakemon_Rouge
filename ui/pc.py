"""Bill's PC: 12 boxes x 20 Fakemon (doc C.3), deposit/withdraw."""
from engine.scene import Scene
from engine.renderer import VW, VH
from ui.dialogue import DialogueScene

class PCScene(Scene):
    def __init__(self, game, on_done=None):
        super().__init__(game)
        self.on_done = on_done
        self.box = 0
        self.mode = 'menu'   # menu | box | party
        self.idx = 0

    def handle_input(self, inp):
        st = self.game.state
        if self.mode == 'menu':
            opts = ['WITHDRAW FAKEMON', 'DEPOSIT FAKEMON', 'SEE BOX', 'LOGOFF']
            if inp.was_pressed('up') or inp.was_pressed('down'):
                self.idx = (self.idx + (1 if inp.was_pressed('down') else -1)) % 4
                self.game.audio.play_sfx('cursor')
            if inp.was_pressed('a'):
                if self.idx == 0 and any(st.pc):
                    self.mode = 'box'
                elif self.idx == 1 and st.party:
                    self.mode = 'party'
                elif self.idx == 2:
                    self.mode = 'box'
                else:
                    self._close()
            if inp.was_pressed('b'):
                self._close()
        elif self.mode in ('box', 'party'):
            src = st.pc[self.box] if self.mode == 'box' else st.party
            n = len(src)
            if inp.was_pressed('left'):
                self.box = (self.box - 1) % 12
                self.idx = 0
            if inp.was_pressed('right'):
                self.box = (self.box + 1) % 12
                self.idx = 0
            if n and (inp.was_pressed('up') or inp.was_pressed('down')):
                self.idx = (self.idx + (1 if inp.was_pressed('down') else -1)) % n
                self.game.audio.play_sfx('cursor')
            if inp.was_pressed('a') and n:
                i = self.idx
                if self.mode == 'box':
                    mon = src.pop(i)
                    if st.add_mon(mon) == 'party':
                        self.game.scenes.push(DialogueScene(self.game, ['%s was transferred!' % mon.name]))
                    else:
                        src.insert(i, mon)
                        self.game.scenes.push(DialogueScene(self.game, ['Party and PC are full!']))
                    self.idx = min(self.idx, max(0, len(src) - 1))
                else:
                    mon = st.party[i]
                    box = st.pc[self.box]
                    if len(box) < 20:
                        st.party.pop(i)
                        box.append(mon)
                        self.game.scenes.push(DialogueScene(self.game, ['%s was deposited!' % mon.name]))
                    else:
                        self.game.scenes.push(DialogueScene(self.game, ['Box is full!']))
                    self.idx = min(self.idx, max(0, len(st.party) - 1))
            if inp.was_pressed('b'):
                self.mode = 'menu'

    def _close(self):
        cb = self.on_done
        self.game.scenes.pop()
        if cb:
            cb()

    def render(self, ren):
        st = self.game.state
        ren.clear(0)
        if self.mode == 'menu':
            ren.draw_text(8, 8, 'FAKEMON STORAGE', 3, scale=2)
            for i, o in enumerate(['WITHDRAW FAKEMON', 'DEPOSIT FAKEMON', 'SEE BOX', 'LOGOFF']):
                y = 44 + i * 14
                if i == self.idx:
                    ren.draw_text(16, y, '▶', 0)
                ren.draw_text(24, y, o, 0)
            return
        ren.draw_text(8, 6, 'BOX %d  (%d/20)   PARTY %d/6' % (self.box + 1, len(st.pc[self.box]), len(st.party)), 3)
        src = st.pc[self.box] if self.mode == 'box' else st.party
        for i, m in enumerate(src[:12]):
            y = 22 + i * 10
            if i == self.idx:
                ren.draw_text(4, y, '▶', 0)
            ren.draw_text(12, y, '%s Lv%d HP %d/%d' % (m.name.upper(), m.level, m.hp, m.max_hp()), 0)
        ren.draw_text(8, 136, 'L/R: BOX  A: MOVE  B: BACK', 2)
