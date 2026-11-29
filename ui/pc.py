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
        self.release = False
        self.move_mode = False
        self.move_src_box = None
        self.move_src_idx = None
        self.idx = 0

    def handle_input(self, inp):
        st = self.game.state
        if self.mode == 'menu':
            opts = ['WITHDRAW FAKEMON', 'DEPOSIT FAKEMON', 'SEE BOX', 'RELEASE FAKEMON', 'LOGOFF']
            if inp.was_pressed('up') or inp.was_pressed('down'):
                self.idx = (self.idx + (1 if inp.was_pressed('down') else -1)) % 5
                self.game.audio.play_sfx('cursor')
            if inp.was_pressed('a'):
                self.release = False
                if self.idx == 0 and any(st.pc):
                    self.mode = 'box'
                elif self.idx == 1 and st.party:
                    self.mode = 'party'
                elif self.idx == 2:
                    self.mode = 'box'
                elif self.idx == 3 and any(st.pc):
                    self.release = True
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
                    if getattr(self, 'release', False):
                        self.game.scenes.push(DialogueScene(self.game, ['%s was released!' % mon.name]))
                    elif st.add_mon(mon) == 'party':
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
            if inp.was_pressed('select') and self.mode == 'box' and n:
                self.move_mode = True
                self.move_src_box = self.box
                self.move_src_idx = self.idx
                self.game.audio.play_sfx('select')
            if self.move_mode:
                if inp.was_pressed('left'):
                    self.box = (self.box - 1) % 12
                    self.game.audio.play_sfx('cursor')
                if inp.was_pressed('right'):
                    self.box = (self.box + 1) % 12
                    self.game.audio.play_sfx('cursor')
                if inp.was_pressed('a'):
                    src_box = self.move_src_box
                    src_idx = self.move_src_idx
                    if src_box is not None and 0 <= src_idx < len(st.pc[src_box]):
                        if self.box != src_box and len(st.pc[self.box]) < 20:
                            mon = st.pc[src_box].pop(src_idx)
                            st.pc[self.box].append(mon)
                            self.game.scenes.push(DialogueScene(self.game, ['%s moved to BOX %d!' % (mon.name, self.box + 1)]))
                        elif self.box == src_box:
                            self.game.scenes.push(DialogueScene(self.game, ['Same box.']))
                        else:
                            self.game.scenes.push(DialogueScene(self.game, ['Destination box is full!']))
                    self.move_mode = False
                    self.move_src_box = None
                    self.move_src_idx = None
                    self.idx = 0
                if inp.was_pressed('b'):
                    self.move_mode = False
                    self.move_src_box = None
                    self.move_src_idx = None
                    self.game.audio.play_sfx('select')
            if inp.was_pressed('b') and not self.move_mode:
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
            ren.draw_text(8, 8, 'FAKEMON STORAGE', 3)
            for i, o in enumerate(['WITHDRAW FAKEMON', 'DEPOSIT FAKEMON', 'SEE BOX', 'RELEASE FAKEMON', 'LOGOFF']):
                y = 44 + i * 14
                if i == self.idx:
                    ren.draw_text(16, y, '▶', 3)
                ren.draw_text(24, y, o, 3)
            return
        ren.draw_text(8, 6, 'BOX %d (%d/20) PARTY %d/6' % (self.box + 1, len(st.pc[self.box]), len(st.party)), 3)
        src = st.pc[self.box] if self.mode == 'box' else st.party
        for i, m in enumerate(src[:12]):
            y = 22 + i * 10
            if i == self.idx:
                ren.draw_text(4, y, '▶', 3)
            ren.draw_text(12, y, '%s Lv%d %d/%d' % (m.name.upper()[:9], m.level, m.hp, m.max_hp()), 3)
        ren.draw_text(8, 136, 'SELECT: MOVE MON  L/R: BOX  A: OK  B: BACK', 2)
