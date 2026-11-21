"""Poké Mart shop scene (doc 7 / C.8)."""
from engine.scene import Scene
from engine.renderer import VW, VH
from ui.menu import MenuScene
from ui.dialogue import DialogueScene

class ShopScene(Scene):
    def __init__(self, game, stock, on_done=None):
        super().__init__(game)
        self.stock = stock
        self.on_done = on_done
        self.mode = 'root'   # root | buy | sell
        self.idx = 0
        self.root_opts = ['BUY', 'SELL', 'QUIT']

    def handle_input(self, inp):
        st = self.game.state
        if self.mode == 'root':
            if inp.was_pressed('up') or inp.was_pressed('down'):
                self.idx = (self.idx + (1 if inp.was_pressed('down') else -1)) % 3
                self.game.audio.play_sfx('cursor')
            if inp.was_pressed('a'):
                c = self.idx
                if c == 0:
                    self.mode = 'buy'
                    self.idx = 0
                elif c == 1:
                    self.mode = 'sell'
                    self.idx = 0
                else:
                    self._close()
            if inp.was_pressed('b'):
                self._close()
        elif self.mode == 'buy':
            n = len(self.stock) + 1
            if inp.was_pressed('up') or inp.was_pressed('down'):
                self.idx = (self.idx + (1 if inp.was_pressed('down') else -1)) % n
                self.game.audio.play_sfx('cursor')
            if inp.was_pressed('a'):
                if self.idx == len(self.stock):
                    self.mode = 'root'
                    return
                iid = self.stock[self.idx]
                price = self.game.data.item(iid)['price']
                if price <= 0:
                    self._say('That one\'s not for sale!')
                    return
                if st.money < price:
                    self._say('You don\'t have enough money!')
                    return
                if not st.add_item(iid):
                    self._say('Your BAG is full!')
                    return
                st.money -= price
                st.remove_item  # noop
                self.game.audio.play_sfx('buy')
                self._say('Here you go! %s!' % self.game.data.item(iid)['name'].upper())
            if inp.was_pressed('b'):
                self.mode = 'root'
        elif self.mode == 'sell':
            sellables = [(iid, c) for iid, c in st.bag.items() if self.game.data.item(iid).get('sell', 0) > 0]
            n = len(sellables) + 1
            if inp.was_pressed('up') or inp.was_pressed('down'):
                self.idx = (self.idx + (1 if inp.was_pressed('down') else -1)) % max(1, n)
                self.game.audio.play_sfx('cursor')
            if inp.was_pressed('a'):
                if not sellables or self.idx == len(sellables):
                    self.mode = 'root'
                    return
                iid, c = sellables[self.idx]
                price = self.game.data.item(iid)['sell']
                st.remove_item(iid)
                st.money += price
                self.game.audio.play_sfx('buy')
                self._say('Sold %s for ¥%d!' % (self.game.data.item(iid)['name'].upper(), price))
            if inp.was_pressed('b'):
                self.mode = 'root'

    def _say(self, text):
        self.game.scenes.push(DialogueScene(self.game, [text]))

    def _close(self):
        cb = self.on_done
        self.game.scenes.pop()
        if cb:
            cb()

    def render(self, ren):
        st = self.game.state
        ren.clear(0)
        ren.draw_text(8, 6, 'FAKEMON MART', 3, scale=2)
        ren.draw_text(8, 30, 'Money: ¥%d' % st.money, 3)
        if self.mode == 'root':
            for i, o in enumerate(self.root_opts):
                y = 52 + i * 14
                if i == self.idx:
                    ren.draw_text(16, y, '▶', 3)
                ren.draw_text(24, y, o, 3)
        elif self.mode == 'buy':
            ren.draw_text(8, 44, 'BUY WHAT?', 3)
            for i, iid in enumerate(self.stock):
                y = 58 + i * 11
                if i > 6:
                    break
                if i == self.idx:
                    ren.draw_text(12, y, '▶', 3)
                ren.draw_text(20, y, self.game.data.item(iid)['name'].upper(), 3)
                ren.draw_text(VW - 40, y, '¥%d' % self.game.data.item(iid)['price'], 3)
            if len(self.stock) > 6:
                ren.draw_text(12, 58 + 7 * 11, '...', 3)
            y = 58 + min(7, len(self.stock)) * 11
            if self.idx == len(self.stock):
                ren.draw_text(12, y, '▶', 3)
            ren.draw_text(20, y, 'QUIT', 3)
        else:
            sellables = [(iid, c) for iid, c in st.bag.items() if self.game.data.item(iid).get('sell', 0) > 0]
            ren.draw_text(8, 44, 'SELL WHAT?', 3)
            for i, (iid, c) in enumerate(sellables[:7]):
                y = 58 + i * 11
                if i == self.idx:
                    ren.draw_text(12, y, '▶', 3)
                ren.draw_text(20, y, self.game.data.item(iid)['name'].upper(), 3)
                ren.draw_text(VW - 40, y, '¥%d' % self.game.data.item(iid)['sell'], 3)
            y = 58 + min(7, len(sellables)) * 11
            if self.idx == len(sellables):
                ren.draw_text(12, y, '▶', 3)
            ren.draw_text(20, y, 'QUIT', 3)
