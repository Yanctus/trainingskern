#!/usr/bin/env python3
"""Erzeugt einen lizenzfreien Beat als Musikbett (assets/music.mp3).
100 BPM, g-Moll, 16 Takte. Wer eigene Musik hat, legt sie einfach als assets/music.mp3 ab."""
import pathlib, subprocess
import numpy as np

SR, BPM, BARS = 44100, 100, 16
BEAT = 60 / BPM
STEP = BEAT / 4
SWING = 0.14                      # ungerade Sechzehntel etwas später
rng = np.random.default_rng(7)
root = pathlib.Path(__file__).parent

def tt(sec): return np.arange(int(sec * SR)) / SR

def bandpass(x, lo, hi, edge=0.25):
    """Weicher FFT-Filter für kurze Einzelklänge."""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    g = np.ones_like(f)
    if lo: g *= 1 / (1 + (lo / np.maximum(f, 1e-6)) ** 6)
    if hi: g *= 1 / (1 + (f / hi) ** 6)
    return np.fft.irfft(X * g, len(x))

def kick():
    t = tt(0.42)
    f = 56 + 120 * np.exp(-t / 0.03)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.13)
    y += bandpass(rng.standard_normal(len(t)), 1500, 6000) * np.exp(-t / 0.004) * 0.25
    return np.tanh(1.6 * y)

def clap():
    t = tt(0.32)
    env = sum(np.where(t >= d, np.exp(-(t - d) / 0.007), 0) for d in (0, 0.011, 0.022)) * 0.6
    env += np.where(t >= 0.03, np.exp(-(t - 0.03) / 0.085), 0)
    y = bandpass(rng.standard_normal(len(t)), 900, 5200) * env
    y += np.sin(2 * np.pi * 185 * t) * np.exp(-t / 0.05) * 0.35
    return y

def hat(open_=False):
    t = tt(0.3 if open_ else 0.08)
    return bandpass(rng.standard_normal(len(t)), 7500, 0) * np.exp(-t / (0.09 if open_ else 0.016))

def bass(freq, sec):
    t = tt(sec)
    ph = 2 * np.pi * freq * t
    y = np.tanh(2.4 * (np.sin(ph + 0.35 * np.sin(ph)) + 0.25 * np.sin(2 * ph)))
    env = np.minimum(t / 0.006, 1) * np.exp(-t / 0.45) * np.minimum((sec - t) / 0.03, 1)
    return bandpass(y, 0, 900) * env

def stab(freqs, pan):
    t = tt(0.5)
    y = np.zeros(len(t))
    for f in freqs:
        for det in (-0.004, 0.004):
            ph = (f * (1 + det) * t) % 1.0
            y += 2 * ph - 1
    y = bandpass(y, 220, 2600) * np.exp(-t / 0.14) * np.minimum(t / 0.004, 1)
    return np.stack([y * (1 - pan), y * (1 + pan)], 1) / len(freqs)

def pluck(freq, pan):
    t = tt(0.4)
    y = (np.sin(2 * np.pi * freq * t) + 0.4 * np.sin(4 * np.pi * freq * t) + 0.15 * np.sin(6 * np.pi * freq * t)) * np.exp(-t / 0.11) * np.minimum(t / 0.003, 1)
    return np.stack([y * (1 - pan), y * (1 + pan)], 1)

NOTE = lambda n: 440 * 2 ** ((n - 69) / 12)        # MIDI -> Hz
CHORDS = {                                           # Bass-Grundton, Akkordtöne
    'Gm': (43, (55, 58, 62)), 'Eb': (39, (55, 58, 63)), 'F': (41, (53, 57, 60)), 'Dm': (38, (53, 57, 62)),
}
PROG = ['Gm', 'Gm', 'Eb', 'F', 'Gm', 'Gm', 'Eb', 'Dm']

total = int((BARS * 4 * BEAT + 1.0) * SR)
mix = np.zeros((total, 2))

def put(x, bar, step, gain=1.0):
    pos = (bar * 16 + step) * STEP + (STEP * SWING if step % 2 else 0)
    i = int(pos * SR)
    if x.ndim == 1: x = np.stack([x, x], 1)
    n = min(len(x), total - i)
    mix[i:i + n] += x[:n] * gain

K, C, H, HO = kick(), clap(), hat(), hat(True)
for bar in range(BARS):
    name = PROG[bar % len(PROG)]
    root_note, chord = CHORDS[name]
    kicks = [0, 7, 10] if bar % 2 == 0 else [0, 6, 10, 13]
    for i, s in enumerate(kicks):
        put(K, bar, s, 0.42)
        nxt = kicks[i + 1] if i + 1 < len(kicks) else 16
        put(bass(NOTE(root_note), min((nxt - s) * STEP * 0.95, 0.75)), bar, s, 0.2)
    for s in (4, 12):
        put(C, bar, s, 0.6)
    if bar % 8 == 7:                                  # kleiner Wirbel vor der Wiederholung
        for s, g in ((13, 0.25), (14, 0.32), (15, 0.4)):
            put(C, bar, s, g)
    for s in range(16):
        if s % 2 == 0:
            put(H, bar, s, 0.36 if s % 4 == 2 else 0.24)
        elif s in (7, 15):
            put(H, bar, s, 0.13)
    if bar % 2 == 1:
        put(HO, bar, 14, 0.2)
    for s, g, pan in ((3, 0.9, -0.25), (6, 0.7, 0.25), (11, 0.85, -0.15), (14, 0.55, 0.2)):
        put(stab([NOTE(n) for n in chord], pan), bar, s, 0.75 * g)
    for k, s in enumerate((0, 3, 6, 8, 11, 14)):      # leises Arpeggio eine Oktave höher
        put(pluck(NOTE(chord[(k + bar) % 3] + 12), 0.3 if k % 2 else -0.3), bar, s, 0.16)

mix = np.tanh(mix * 1.1)
mix /= np.abs(mix).max() / 0.7
wav = root / 'assets' / 'music.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-',
                '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '44100', '-b:a', '192k', str(root / 'assets' / 'music.mp3')],
               input=mix.astype(np.float32).tobytes(), check=True)
print('assets/music.mp3', round(total / SR, 1), 's')
