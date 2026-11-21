"""Procedural chiptune SFX + music (doc 9): square/noise waves rendered to 8-bit
mono WAVs with the stdlib only. Music is newly composed in GB style (not a
transcription of any ROM audio). Output: assets/sfx/*.wav, assets/music/*.wav."""
import os, math, struct, wave, random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 22050

def write_wav(path, samples):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(1)
        w.setframerate(SR)
        w.writeframes(bytes((max(0, min(255, int(s * 127 + 128))) for s in samples)))

def square(freq, t):
    return 1.0 if (t * freq) % 1.0 < 0.5 else -1.0

def noise(t, seed=0):
    return random.Random(int(t * 100000) + seed).uniform(-1, 1)

def env(t, dur, a=0.005, d=0.08):
    if t < a:
        return t / a
    if t > dur - d:
        return max(0.0, (dur - t) / d)
    return 1.0

def tone(freq, dur, vol=0.5, wave_fn=square, slide=None, seed=0):
    n = int(SR * dur)
    out = []
    for i in range(n):
        t = i / SR
        f = freq * (1 + slide * t / dur) if slide else freq
        w = wave_fn(f, t) if wave_fn != 'noise' else noise(t, seed)
        out.append(w * vol * env(t, dur))
    return out

def seq(notes, note_dur, vol=0.4, wave_fn=square, slide=None):
    """notes: list of (freq, dur_mult) or None (rest)."""
    out = []
    for f, m in notes:
        if f:
            out += tone(f, note_dur * m, vol, wave_fn, slide)
        else:
            out += [0.0] * int(SR * note_dur * m)
    return out

def mix(*tracks):
    n = max(len(t) for t in tracks)
    return [sum(t[i] if i < len(t) else 0.0 for t in tracks) / max(1, len(tracks)) * 0.9 for i in range(n)]

def N(name):  # note freq helper
    NOTES = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}
    n, octv = name[:-1], int(name[-1])
    return 440.0 * 2 ** ((NOTES[n] - 9) / 12 + (octv - 4))

def build_sfx():
    d = os.path.join(ROOT, 'assets', 'sfx')
    os.makedirs(d, exist_ok=True)
    def w(name, samples):
        write_wav(os.path.join(d, name + '.wav'), samples)
    w('select', tone(880, 0.06, 0.5) + tone(1320, 0.08, 0.5))
    w('cursor', tone(660, 0.04, 0.4))
    w('bump', tone(140, 0.08, 0.5, slide=-0.5))
    w('hit', mix(tone(220, 0.12, 0.6, slide=-0.7), tone(0, 0.12, 0.4, wave_fn='noise', seed=3)))
    w('superhit', mix(tone(330, 0.18, 0.6, slide=-0.8), tone(0, 0.18, 0.5, wave_fn='noise', seed=7)))
    w('faint', tone(400, 0.5, 0.5, slide=-0.9))
    w('heal', seq([(N('E5'), 1), (N('G5'), 1), (N('C6'), 2)], 0.07, 0.5))
    w('throw', tone(500, 0.1, 0.5, slide=0.8))
    w('wobble', tone(700, 0.12, 0.5, slide=-0.4) + tone(500, 0.12, 0.5, slide=-0.4))
    w('caught', seq([(N('G4'), 1), (N('B4'), 1), (N('D5'), 1), (N('G5'), 3)], 0.09, 0.55))
    w('item', seq([(N('C6'), 1), (N('E6'), 1), (N('G6'), 2)], 0.06, 0.5))
    w('badge', seq([(N('C5'), 1), (N('E5'), 1), (N('G5'), 1), (N('C6'), 1), (N('E6'), 1), (N('G6'), 4)], 0.08, 0.55))
    w('levelup', seq([(N('C5'), 1), (N('D5'), 1), (N('E5'), 1), (N('F5'), 1), (N('G5'), 3)], 0.06, 0.5))
    w('exp', seq([(N('A5'), 0.5), (N('A5'), 0.5)], 0.05, 0.35))
    w('door', tone(300, 0.15, 0.5, slide=0.5) + tone(200, 0.1, 0.4, slide=-0.3))
    w('exclaim', tone(1200, 0.15, 0.6) + tone(1200, 0.05, 0.0))
    w('save', seq([(N('C5'), 1), (N('G5'), 1), (N('C6'), 2)], 0.08, 0.5))
    w('evo', seq([(N('C4'), 0.5), (N('D4'), 0.5), (N('E4'), 0.5), (N('F4'), 0.5), (N('G4'), 0.5), (N('A4'), 0.5), (N('B4'), 0.5), (N('C5'), 2)], 0.06, 0.45, slide=0.05))
    print('sfx written:', len(os.listdir(d)))

def build_music():
    d = os.path.join(ROOT, 'assets', 'music')
    os.makedirs(d, exist_ok=True)
    def w(name, samples):
        write_wav(os.path.join(d, name + '.wav'), samples)
    nd = 0.22  # beat
    # title: original calm chiptune loop
    mel = [(N('E5'), 1), (N('G5'), 1), (N('A5'), 2), (N('G5'), 1), (N('E5'), 1), (N('C5'), 2),
           (N('D5'), 1), (N('E5'), 1), (N('G5'), 2), (None, 1), (N('A5'), 1), (N('G5'), 2)]
    bass = [(N('C3'), 2), (N('A2'), 2), (N('F2'), 2), (N('G2'), 2)] * 2
    w('title', mix(seq(mel, nd), seq(bass, nd * 2, 0.3)))
    # pallet/town: gentle original loop
    mel = [(N('C5'), 1), (N('E5'), 1), (N('G5'), 1), (N('E5'), 1), (N('A4'), 2), (None, 1),
           (N('F5'), 1), (N('A5'), 1), (N('G5'), 2), (N('E5'), 1), (N('C5'), 3)]
    bass = [(N('C3'), 2), (N('F3'), 2), (N('G3'), 2), (N('C3'), 2)]
    w('pallet', mix(seq(mel, nd), seq(bass, nd * 2, 0.3)))
    # route: bright original loop
    mel = [(N('E5'), 0.5), (N('F5'), 0.5), (N('G5'), 1), (N('A5'), 0.5), (N('G5'), 0.5), (N('E5'), 1),
           (N('D5'), 0.5), (N('E5'), 0.5), (N('C5'), 1), (N('D5'), 1), (None, 1)]
    bass = [(N('C3'), 1), (N('G3'), 1), (N('A3'), 1), (N('E3'), 1), (N('F3'), 1), (N('C3'), 1), (N('G3'), 1), (N('G3'), 1)]
    w('route', mix(seq(mel, nd * 0.8), seq(bass, nd * 0.8, 0.3)))
    # battle: driving original loop
    mel = [(N('A4'), 0.5), (N('A4'), 0.5), (N('C5'), 0.5), (N('A4'), 0.5), (N('D5'), 0.5), (N('D5'), 0.5), (N('E5'), 0.5), (N('D5'), 0.5),
           (N('C5'), 0.5), (N('C5'), 0.5), (N('E5'), 0.5), (N('C5'), 0.5), (N('A4'), 1), (None, 0.5)]
    bass = [(N('A2'), 0.5)] * 16
    w('battle', mix(seq(mel, nd * 0.7, 0.45), seq(bass, nd * 0.7, 0.35)))
    # gym: tense original loop
    mel = [(N('E4'), 1), (N('G4'), 1), (N('E4'), 1), (N('A#4'), 1), (N('G4'), 2),
           (N('D#4'), 1), (N('F4'), 1), (N('D#4'), 1), (N('C5'), 1), (N('A#4'), 2)]
    bass = [(N('E2'), 2), (N('A#2'), 2), (N('B2'), 2), (N('C3'), 2)]
    w('gym', mix(seq(mel, nd), seq(bass, nd * 2, 0.35)))
    # center: soft original loop
    mel = [(N('G5'), 1), (N('E5'), 1), (N('C5'), 2), (N('D5'), 1), (N('E5'), 1), (N('G5'), 2)]
    bass = [(N('C3'), 2), (N('G3'), 2), (N('C3'), 2)]
    w('center', mix(seq(mel, nd * 1.2, 0.4), seq(bass, nd * 2.4, 0.25)))
    # lab
    w('lab', mix(seq([(N('C5'), 1), (N('D5'), 1), (N('E5'), 1), (N('G5'), 1), (N('A5'), 2)], nd, 0.4),
                 seq([(N('C3'), 2), (N('G3'), 2), (N('C3'), 2)], nd * 2, 0.3)))
    print('music written:', len(os.listdir(d)))

if __name__ == '__main__':
    build_sfx()
    build_music()
