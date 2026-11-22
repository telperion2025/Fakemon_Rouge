"""Text engine: letter-by-letter reveal at GB speed, A fast-forwards (doc 3),
inline tokens {player}, {rival}, {mon}, {sign:map:n}, {intro:key}, {battle:key}..."""
import re
from data import get_data

class TextBox:
    """Stateful line-reveal helper used by dialogue overlays."""
    def __init__(self, text, speed=1, tokens=None):
        self.raw = text
        self.speed = speed          # chars per tick; 0 = instant
        self.tokens = tokens or {}
        self.shown = 0
        self.done = False
        self.full = self.substitute(text)

    def substitute(self, text):
        data = get_data()
        def repl(m):
            key = m.group(1)
            if key in self.tokens:
                return str(self.tokens[key])
            if ':' in key:
                ns, rest = key.split(':', 1)
                if ns == 'sign':
                    map_id, idx = rest.split(':')
                    return data.text['signs'].get(map_id, [''])[int(idx)]
                if ns == 'intro':
                    return data.text['intro'].get(rest, key)
                if ns == 'battle':
                    return data.text['battle'].get(rest, key)
                if ns == 'mart':
                    return data.text['mart'].get(rest, key)
                if ns == 'center':
                    return data.text['center'].get(rest, key)
                if ns == 'menus':
                    return data.text['menus'].get(rest, key)
                if ns == 'title':
                    return data.text['title'].get(rest, key)
            return '{' + key + '}'
        return re.sub(r'\{([^}]+)\}', repl, text)

    def update(self):
        if self.speed <= 0:
            self.shown = len(self.full)
        else:
            self.shown = min(len(self.full), self.shown + self.speed)
        self.done = self.shown >= len(self.full)

    def skip(self):
        self.shown = len(self.full)
        self.done = True

    def visible(self):
        return self.full[:self.shown]

def wrap(text, width):
    words = []
    for w in text.split(' '):
        while len(w) > width:          # hard-split words longer than a line
            words.append(w[:width])
            w = w[width:]
        words.append(w)
    lines, cur = [], ''
    for w in words:
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + ' ' + w).strip()
    if cur:
        lines.append(cur)
    return lines
