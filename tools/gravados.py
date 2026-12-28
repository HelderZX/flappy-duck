"""Gravações de instrumentos, de objetos e de animais, para tools/sons.py. Nenhum som do jogo é feito por código.

As gravações não estão no repositório: `python tools/instrumentos.py` descarrega-as para a pasta ao lado do projeto
(`../flappy-duck-instrumentos`, ou a que a variável FD_INSTRUMENTOS indicar). Vêm da VS Chamber Orchestra:
Community Edition (github.com/sgossner/VSCO-2-CE) e do Freesound, todas com licença CC0; a lista está em
tools/instrumentos.py.

Os nomes dos ficheiros nem sempre dizem a nota certa (há instrumentos com a oitava trocada), por isso a altura de
cada gravação é medida e fica guardada em alturas.json, na pasta das gravações.
"""
import json
import os
import re
import subprocess
from pathlib import Path

import numpy as np
from scipy import signal

SR = 44100
BASE = Path(os.environ.get('FD_INSTRUMENTOS') or Path(__file__).resolve().parent.parent.parent / 'flappy-duck-instrumentos')
NOTES = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def named(name):
    """'F#3' em número de nota."""
    a, s, o = re.match(r'([A-G])([#b]?)(-?\d)$', name).groups()
    return 12 * (int(o) + 1) + NOTES[a] + {'': 0, '#': 1, 'b': -1}[s]


def read(path):
    """Uma gravação em mono, a 44100 amostras por segundo."""
    path = Path(path)
    if not path.is_absolute():
        path = BASE / path
    assert path.exists(), f'falta {path}: corre tools/instrumentos.py'
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def low(x, cut, order=2):
    return signal.sosfilt(signal.butter(order, cut, 'low', fs=SR, output='sos'), x)


def high(x, cut, order=2):
    return signal.sosfilt(signal.butter(order, cut, 'high', fs=SR, output='sos'), x)


def start(x, floor=0.04, before=0.002):
    """A gravação a partir do instante em que o som começa."""
    e = np.abs(x)
    i = int(np.argmax(e > e.max() * floor))
    return x[max(0, i - int(before * SR)):]


def speed(x, ratio):
    """Toca mais depressa (mais agudo) ou mais devagar. `ratio` pode ser um número ou um por amostra de saída."""
    if np.isscalar(ratio):
        t = np.arange(0, len(x) - 2, ratio)
    else:
        t = np.cumsum(ratio)
        t = t[t < len(x) - 2]
    j = t.astype(int)
    u = t - j
    return x[j] * (1 - u) + x[j + 1] * u


def pitch(x, near):
    """A nota que a gravação dá de facto, procurada à volta da nota do nome em qualquer oitava; devolve nota e certeza."""
    i = int(np.argmax(np.abs(x))) + int(0.03 * SR)
    a = x[i:i + 16384]
    if len(a) < 4096:
        a = x[-8192:]
    a = a - a.mean()
    a = low(a, min(3000, hz(near) * 8))
    spec = np.fft.rfft(a * np.hanning(len(a)), 65536)
    c = np.fft.irfft(np.abs(spec) ** 2)[:6000]
    c = c / (c[0] + 1e-12) / (1 - np.arange(6000) / len(a) * 0.999).clip(0.05)
    found = []
    for octave in (24, 12, 0, -12, -24):
        p = SR / hz(near + octave)
        lo, hi = int(p * 0.955), int(p * 1.047) + 2
        if hi >= 5990 or lo < 12:
            continue
        j = lo + int(np.argmax(c[lo:hi]))
        y0, y1, y2 = c[j - 1], c[j], c[j + 1]
        d = (y0 - y2) / (2 * (y0 - 2 * y1 + y2) - 1e-12)
        found.append((float(c[j]), 69 + 12 * np.log2(SR / (j + np.clip(d, -1, 1)) / 440)))
    best = max(f[0] for f in found)
    # a oitava mais aguda que bate certo é a verdadeira: as mais graves são múltiplos do mesmo período
    for sure, note in found:
        if sure > 0.88 * best:
            return note, sure


class Sampler:
    """Um instrumento feito das suas gravações: toca qualquer nota a partir da gravação mais próxima."""

    def __init__(self, folder, pattern, lasts=2.0, release=0.12, cut=None, skip=None, gain=1.0):
        self.lasts, self.release, self.cut, self.gain = lasts, release, cut, gain
        self.cache = {}
        self.turn = 0
        files = [f for f in sorted((BASE / folder).glob('*.wav')) if re.search(pattern, f.name) and not (skip and re.search(skip, f.name))]
        assert files, f'sem gravações em {BASE / folder}: corre tools/instrumentos.py'
        store = BASE / 'alturas.json'
        known = json.loads(store.read_text()) if store.exists() else {}
        changed = False
        found = []
        for f in files:
            key = f.relative_to(BASE).as_posix()
            if key not in known:
                near = named(re.search(pattern, f.name).group(1))
                known[key] = [*pitch(read(f), near), near]
                changed = True
            found.append((f, *known[key]))
        if changed:
            store.write_text(json.dumps(known, indent=0))
        # A oitava do nome está trocada em quase todos os instrumentos, e por igual em cada um: vale a da maioria.
        # Da medida de cada gravação só se aproveita a desafinação, e só quando a medida é segura.
        octave = 12 * round(float(np.median([real - near for _, real, _, near in found])) / 12)
        self.notes = []
        for f, real, sure, near in found:
            off = real - near - 12 * round((real - near) / 12)
            self.notes.append((near + octave + (off if sure > 0.85 and abs(off) < 0.7 else 0), f))
        self.notes.sort(key=lambda n: n[0])

    def sample(self, note):
        """A gravação mais próxima da nota, a alternar entre as que ficam à mesma distância."""
        nearest = min(abs(n[0] - note) for n in self.notes)
        same = [n for n in self.notes if abs(n[0] - note) < nearest + 0.6]
        self.turn += 1
        return same[self.turn % len(same)]

    def __call__(self, f, dur):
        note = 69 + 12 * np.log2(f / 440)
        real, path = self.sample(note)
        key = (path, round(note, 2))
        if key not in self.cache:
            x = speed(start(read(path)), 2 ** ((note - real) / 12))
            if self.cut:
                x = low(x, self.cut)
            n = int(0.25 * SR)
            self.cache[key] = x / (np.sqrt(np.mean(x[:n] ** 2)) + 1e-9) * 0.1
        x = self.cache[key]
        n = min(len(x), int((min(dur, self.lasts) + self.release) * SR))
        t = np.arange(n) / SR
        return x[:n] * np.clip((n / SR - t) / self.release, 0, 1) ** 1.5 * np.minimum(t / 0.002, 1) * self.gain


def hit(path, gain=1.0, lasts=None, cut=None, fade=0.03):
    """Uma pancada de percussão, do princípio do som e com o nível acertado."""
    x = start(read(path))
    if cut:
        x = low(x, cut)
    if lasts:
        n = int(lasts * SR)
        x = x[:n] * np.clip((len(x[:n]) - np.arange(len(x[:n]))) / (fade * SR), 0, 1)
    return x / (np.abs(x).max() + 1e-9) * gain


def level(x, window=0.1, floor=120):
    """Nível do troço mais forte de `window` segundos, em dB, sem os graves que a coluna de um telemóvel não dá."""
    y = high(x, floor)
    n = int(window * SR)
    if len(y) <= n:
        return 10 * np.log10(np.sum(y ** 2) / n + 1e-12)
    c = np.cumsum(np.r_[0, y ** 2])
    return 10 * np.log10((c[n:] - c[:-n]).max() / n + 1e-12)
