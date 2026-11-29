"""Audio: 4-channel mixer model like the GB hardware (2 music + 2 SFX), doc 9.
SFX/music are procedurally composed WAVs (tools/gen_audio.py) - newly composed
chiptune, not transcriptions. Falls back to silence if mixer init fails (headless)."""
import os
import pygame

SFX_DIR = None
MUSIC_DIR = None

class Audio:
    def __init__(self, assets_root, enabled=True):
        self.enabled = enabled
        self.sfx = {}
        self.music = {}
        self.music_channel = None
        self.sfx_channels = []
        self._current = None
        if not enabled:
            return
        try:
            pygame.mixer.pre_init(22050, -16, 2, 512)
            pygame.mixer.init()
            pygame.mixer.set_num_channels(8)
            self.music_channel = pygame.mixer.Channel(0)
            self.sfx_channels = [pygame.mixer.Channel(1), pygame.mixer.Channel(2)]
            global SFX_DIR, MUSIC_DIR
            SFX_DIR = os.path.join(assets_root, 'sfx')
            MUSIC_DIR = os.path.join(assets_root, 'music')
            for f in os.listdir(SFX_DIR):
                if f.endswith('.wav'):
                    self.sfx[f[:-4]] = pygame.mixer.Sound(os.path.join(SFX_DIR, f))
            for f in os.listdir(MUSIC_DIR):
                if f.endswith('.wav'):
                    self.music[f[:-4]] = pygame.mixer.Sound(os.path.join(MUSIC_DIR, f))
        except (pygame.error, OSError, FileNotFoundError) as e:
            print('audio disabled:', e)
            self.enabled = False

    def play_sfx(self, name, volume=0.7):
        if not self.enabled or name not in self.sfx:
            return
        ch = self.sfx_channels[0] if not self.sfx_channels[0].get_busy() else self.sfx_channels[1]
        s = self.sfx[name]
        s.set_volume(volume)
        ch.play(s)

    def play_music(self, name, loops=-1, volume=0.6):
        if not self.enabled or name not in self.music:
            return
        if self.music_channel.get_busy() and self._current == name:
            return
        self._current = name
        s = self.music[name]
        s.set_volume(volume)
        self.music_channel.play(s, loops=loops)

    def stop_music(self):
        if self.enabled and self.music_channel:
            self.music_channel.stop()
            self._current = None

    def set_enabled(self, on):
        self.enabled = on
        if not on:
            self.stop_music()
            if pygame.mixer.get_init():
                pygame.mixer.stop()
