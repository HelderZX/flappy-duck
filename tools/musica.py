"""A música do menu, escrita nota a nota e tocada por instrumentos gravados (tools/gravados.py).

    python tools/musica.py [pasta das pistas separadas]

Escreve sounds/snd_musica_menu/snd_musica_menu.ogg. Dá a volta sem emenda: a cauda de cada nota e a sala continuam
do fim para o princípio. Com uma pasta, deixa lá também a música em pistas separadas (melodia, acompanhamento,
baixo, percussão), para abrir num editor de som, e a partitura em MIDI, para abrir num programa de música.

Nenhum instrumento é feito por código: marimba, harpa, violas beliscadas, contrabaixo e percussão de mão são
gravações da VSCO 2 Community Edition (CC0), que tools/instrumentos.py descarrega. A melodia nunca passa de TETO.
Os efeitos sonoros do jogo são outra coisa: notas simples feitas pelo próprio jogo (scripts/scr_som).
Precisa de numpy, scipy e ffmpeg.
"""
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from scipy import ndimage

import gravados as g

ROOT = Path(__file__).resolve().parent.parent
SR = g.SR
TETO = 79  # sol 5: a nota mais aguda que a melodia pode dar
MUSICA = -14.0  # nível médio do ficheiro, em dB; o volume no jogo é MUSIC_GAIN, em scripts/scr_som
PICO = -1.0
NOTES = {'c': 0, 'd': 2, 'e': 4, 'f': 5, 'g': 7, 'a': 9, 'b': 11}
KINDS = {'': (0, 4, 7, 12), 'm': (0, 3, 7, 12), 'maj7': (0, 4, 7, 11), 'm7': (0, 3, 7, 10), '6': (0, 4, 7, 9)}
rng = np.random.default_rng(7)


def midi(name):
    """'f#5' ou 'eb4' em número de nota; o lá de 440 é a4 = 69."""
    k = NOTES[name[0]]
    rest = name[1:]
    while rest[0] in '#b':
        k += 1 if rest[0] == '#' else -1
        rest = rest[1:]
    return k + 12 * (int(rest) + 1)


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def chord(name, octave=3):
    """As notas de um acorde, 'Cmaj7' ou 'Ebm', a contar da oitava dada."""
    n = 2 if len(name) > 1 and name[1] in '#b' else 1
    return [midi(name[:n].lower() + str(octave)) + i for i in KINDS[name[n:]]]


# ---------- Instrumentos: cada um recebe a frequência e a duração e devolve a nota gravada, com a sua cauda ----------

def instrument(name, *args, **kwargs):
    made = g.Sampler(*args, **kwargs)
    made.__name__ = name
    return made


marimba = instrument('marimba', 'Percussion/Marimba', r'_([A-G]#?\d)_', lasts=1.8, release=0.3)
harp = instrument('harp', 'Strings/Harp', r'KSHarp_([A-G]#?\d)_', lasts=2.6, release=0.5, skip='A4')  # o lá 4 tem um estalo no ataque
pizz = instrument('pizz', 'Strings/Viola Section/pizz', r'pizz_([A-G]#?\d)_', lasts=0.9, release=0.2)
bass = instrument('bass', 'Strings/Solo Contrabass/Pizz', r'Pizz_([A-G]#?\d)_', lasts=1.4, release=0.15)

PERC = {'shaker': ["VSCO 1 Percussion/varWood/Camo's Shaker/shake%d.wav" % i for i in (1, 4, 5, 8)],
        'conga': ['VSCO 1 Percussion/drums/other/ethnic/congo/open/ethnicLowOpen_hit_mp_%d.wav' % i for i in (1, 2)],
        'bongo': ['VSCO 1 Percussion/drums/other/Bongos/HighBongo%d.wav' % i for i in (1, 2)],
        'click': ['VSCO 1 Percussion/varWood/wood_click_pp_%d.wav' % i for i in (1, 2, 3)],
        'log': ['Percussion/LogDrumHi_MedM_v2_rr%d_Sum.wav' % i for i in (1, 2)]}
LASTS = {'shaker': 0.14, 'conga': 0.45, 'bongo': 0.35, 'click': 0.15, 'log': 0.5}
_hits, _turn = {}, {}


def perc(name):
    """Uma pancada de percussão; cada vez sai uma gravação diferente da mesma peça, como numa mão a sério."""
    _turn[name] = _turn.get(name, 0) + 1
    path = PERC[name][_turn[name] % len(PERC[name])]
    if path not in _hits:
        x = g.hit(path, lasts=LASTS[name], fade=0.05)
        _hits[path] = x / (np.sqrt(np.mean(x[:int(0.1 * SR)] ** 2)) + 1e-9) * 0.1
    return _hits[path]


def clock(seconds):
    return np.arange(int(seconds * SR)) / SR


def low(x, cut, order=2):
    return g.low(x, cut, order)


# ---------- A música: pistas que dão a volta ----------

class Song:
    def __init__(self, bpm, bars):
        self.step = 60 / bpm / 4  # uma semicolcheia, em segundos
        self.n = int(round(bars * 16 * self.step * SR))
        self.tracks = {}
        self.bpm = bpm
        self.notes = []  # (pista, instrumento, semicolcheia, nota, duração, força), para a partitura em MIDI

    def add(self, track, at, x, gain=1.0, pan=0.0, name=None):
        """Põe um som na pista, a começar na semicolcheia `at`; o que passa do fim continua no princípio."""
        if name:
            self.notes.append((track, name, at, DRUMS[name], 1, gain))
        buf = self.tracks.setdefault(track, np.zeros((2, self.n)))
        left, right = gain * np.cos((pan + 1) * np.pi / 4), gain * np.sin((pan + 1) * np.pi / 4)
        i = int(round(at * self.step * SR)) % self.n
        while len(x):
            part = x[:self.n - i]
            buf[0, i:i + len(part)] += part * left
            buf[1, i:i + len(part)] += part * right
            x = x[len(part):]
            i = 0

    def play(self, track, inst, at, note, steps, gain=1.0, pan=0.0):
        assert track != 'melodia' or note <= TETO, f'melodia acima do teto: nota {note} no tempo {at}'
        self.notes.append((track, inst.__name__, at, note, steps, gain))
        # ninguém toca duas notas com a mesma força nem exatamente a tempo
        late = float(np.clip(rng.normal(0, 0.006), -0.012, 0.012)) / self.step
        self.add(track, at + late, inst(hz(note), steps * self.step), gain * (1 + float(np.clip(rng.normal(0, 0.07), -0.15, 0.15))), pan)

    def hit(self, track, at, name, gain=1.0, pan=0.0):
        self.add(track, at, perc(name), gain * (1 + float(np.clip(rng.normal(0, 0.1), -0.2, 0.2))), pan, name=name)

    def line(self, track, inst, bar, text, gain=1.0, pan=0.0, legato=0.92, up=0):
        """Um compasso de melodia: 'e5:4 g5:4 -:8', nota e duração em semicolcheias."""
        at = bar * 16
        for token in text.split():
            name, steps = token.split(':')
            if name != '-':
                self.play(track, inst, at, midi(name) + up, int(steps) * legato, gain, pan)
            at += int(steps)
        assert at == bar * 16 + 16, f'compasso {bar + 1} com {at - bar * 16} tempos: {text}'

    def echo(self, track, steps, back=0.4, mix=0.35):
        """Repete a pista mais baixo, a saltar de um lado para o outro."""
        dry = self.tracks[track]
        wet = np.zeros_like(dry)
        for k in range(1, 6):
            turn = np.roll(dry, int(round(k * steps * self.step * SR)), axis=1)
            wet += back ** (k - 1) * (turn[::-1] if k % 2 else turn)
        self.tracks[track] = dry + mix * wet

    def room(self, track, seconds=1.4, mix=0.2):
        """Uma sala à volta da pista; dá a volta com a música."""
        dry = self.tracks[track]
        t = clock(seconds)
        wet = np.zeros_like(dry)
        for c in range(2):
            ir = np.zeros(self.n)
            ir[:len(t)] = low(rng.standard_normal(len(t)), 5000) * np.exp(-t / (seconds / 5))
            ir /= np.sqrt(np.sum(ir ** 2))
            wet[c] = np.fft.irfft(np.fft.rfft(dry[c]) * np.fft.rfft(ir), self.n)
        self.tracks[track] = dry + mix * wet

    def mixdown(self, balance):
        """Junta as pistas. `balance` diz quantos dB abaixo da melodia fica cada uma; o total sai com o nível médio
        MUSICA e nenhum pico acima de PICO (os picos são baixados por um instante, sem achatar o resto)."""
        ref = np.sqrt(np.mean(self.tracks['melodia'] ** 2))
        stems = {name: self.tracks[name] * ref / np.sqrt(np.mean(self.tracks[name] ** 2)) * 10 ** (db / 20) for name, db in balance.items()}
        total = sum(stems.values())
        top = 10 ** (PICO / 20)
        for _ in range(4):
            total *= 10 ** (MUSICA / 20) / np.sqrt(np.mean(g.high(total.mean(0), 120) ** 2))
            peak = ndimage.maximum_filter1d(np.abs(total).max(0), 441, mode='wrap')
            hold = ndimage.uniform_filter1d(ndimage.minimum_filter1d(np.minimum(1, top / peak), 441, mode='wrap'), 441, mode='wrap')
            total *= hold
        self.held = 20 * np.log10(hold.min()), 100 * np.mean(hold < 0.99)
        k = np.sqrt(np.mean(total ** 2) / np.mean(sum(stems.values()) ** 2))
        return total, {name: x * k for name, x in stems.items()}, self


def halves(bars):
    """'Dm7/G' são dois acordes no mesmo compasso."""
    return [(b.split('/') * 2)[:2] for b in bars]


# ---------- Menu ----------

BALANCE = {'melodia': 0, 'acompanhamento': -5, 'baixo': -4, 'percussao': -11}


def backing(s, b, pair, calm=False, walk=False):
    """O que acompanha um compasso: harpa em arpejo, violas beliscadas no contratempo e contrabaixo."""
    for h, name in enumerate(pair):
        at = b * 16 + h * 8
        c = chord(name, 3)
        for i, k in enumerate((0, 2, 1, 2) if h == 0 else (3, 2, 1, 2)):
            s.play('acompanhamento', harp, at + i * 2, c[k], 6, 0.3 if i else 0.4, -0.35 if i % 2 else 0.35)
        if not calm:
            for k in c[1:3]:
                s.play('acompanhamento', pizz, at + 4, k + 12, 2, 0.2, 0.15)
        root = chord(name, 2)[0]
        root += 12 if root < 40 else 0  # o contrabaixo não desce abaixo do mi
        if calm:
            s.play('baixo', bass, at, root, 7.5, 0.42)
        elif walk:
            s.play('baixo', bass, at, root if h == 0 else root + 7, 3, 0.5)
            s.play('baixo', bass, at + 4, root, 1.8, 0.36)
            s.play('baixo', bass, at + 6, root + 12, 1.8, 0.34)
        else:
            s.play('baixo', bass, at, root + 7 if h and pair[0] == pair[1] else root, 5.5, 0.5 if h == 0 else 0.42)
            s.play('baixo', bass, at + 6, root, 2, 0.33)


def menu():
    """O lago ao fim da tarde: marimba a cantar devagar, harpa e contrabaixo por baixo, um abanar de sementes."""
    s = Song(92, 16)
    bars = halves(['F', 'Dm7', 'Bbmaj7', 'C', 'F', 'Dm7', 'Gm7', 'C',
                   'Bbmaj7', 'Am7', 'Gm7', 'C', 'Bbmaj7', 'Am7', 'Gm7/C', 'F'])
    tune = ['a4:2 c5:2 f5:4 e5:2 d5:2 c5:4', 'd5:6 c5:2 a4:8', 'bb4:2 d5:2 f5:4 d5:4 bb4:4', 'c5:8 g4:4 -:4',
            'a4:2 c5:2 f5:4 g5:4 f5:4', 'f5:6 e5:2 d5:8', 'd5:4 bb4:4 g4:4 bb4:4', 'c5:12 -:4',
            'd5:2 f5:2 d5:4 bb4:4 d5:4', 'c5:2 e5:2 c5:4 a4:8', 'bb4:2 d5:2 bb4:4 g4:4 bb4:4', 'c5:6 d5:2 e5:8',
            'f5:4 d5:4 f5:4 g5:4', 'e5:6 d5:2 c5:8', 'd5:4 bb4:4 c5:4 e5:4', 'f5:12 -:4']
    for b, pair in enumerate(bars):
        s.line('melodia', marimba, b, tune[b], 0.55)
        if b >= 8:
            s.line('melodia', pizz, b, tune[b], 0.2, 0.3)
        backing(s, b, pair)
        for i in range(0, 16, 2):
            s.hit('percussao', b * 16 + i, 'shaker', 0.22 if i % 4 else 0.12, 0.2)
        for i, k in ((0, 0.6), (10, 0.4)):
            s.hit('percussao', b * 16 + i, 'conga', k)
        for i in (4, 12):
            s.hit('percussao', b * 16 + i, 'click', 0.3, -0.2)
    s.room('melodia', 1.6, 0.18)
    s.room('acompanhamento', 1.4, 0.15)
    return s.mixdown(BALANCE)


SONGS = {'menu': menu}


# ---------- A partitura: as mesmas notas em MIDI, para abrir e mexer num programa de música ----------

# Os instrumentos daqui nos nomes e números do padrão General MIDI, que qualquer programa conhece
VOICES = {'marimba': ('marimba', 12), 'harp': ('harpa', 46), 'pizz': ('violas beliscadas', 45), 'bass': ('contrabaixo', 32)}
DRUMS = {'shaker': 70, 'conga': 64, 'bongo': 60, 'click': 76, 'log': 77}


def number(v):
    """Um número no formato de tamanho variável do MIDI."""
    out = [v & 127]
    while v > 127:
        v >>= 7
        out.insert(0, v & 127 | 128)
    return bytes(out)


def score(song):
    tick = 120  # uma semicolcheia; a semínima são 480
    chunk = lambda kind, data: kind + len(data).to_bytes(4, 'big') + data
    text = lambda kind, s: b'\x00\xff' + bytes([kind]) + number(len(s.encode())) + s.encode()
    tempo = b'\x00\xff\x51\x03' + round(60000000 / song.bpm).to_bytes(3, 'big') + b'\x00\xff\x58\x04\x04\x02\x18\x08'
    tracks = [chunk(b'MTrk', tempo + b'\x00\xff\x2f\x00')]
    groups = {}
    for track, inst, at, note, steps, gain in song.notes:
        groups.setdefault((track, 'percussão' if inst in DRUMS else inst), []).append((at, note, steps, gain))
    channel = 0
    for (track, inst), notes in groups.items():
        drums = inst == 'percussão'
        if drums:
            ch, head = 9, text(3, 'percussão')
        else:
            ch = channel
            channel += 2 if channel == 8 else 1  # o canal 10 é o da percussão
            head = text(3, f'{track}: {VOICES[inst][0]}') + bytes([0, 0xc0 | ch, VOICES[inst][1]])
        events = []
        for at, note, steps, gain in notes:
            start = round(at * tick)
            events.append((start + max(30, round(steps * tick)), 0, bytes([0x80 | ch, note, 0])))
            events.append((start, 1, bytes([0x90 | ch, note, int(min(127, 40 + gain * 110))])))
        body, now = head, 0
        for when, _, data in sorted(events):
            body += number(when - now) + data
            now = when
        tracks.append(chunk(b'MTrk', body + b'\x00\xff\x2f\x00'))
    return chunk(b'MThd', (1).to_bytes(2, 'big') + len(tracks).to_bytes(2, 'big') + (480).to_bytes(2, 'big')) + b''.join(tracks)


def save(path, stereo):
    data = (np.clip(stereo.T, -1, 1) * 32767).astype('<i2')
    with wave.open(str(path), 'wb') as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes(data.tobytes())


def build(stems_folder=None):
    for name, make in SONGS.items():
        total, stems, song = make()
        folder = ROOT / 'sounds' / f'snd_musica_{name}'
        folder.mkdir(parents=True, exist_ok=True)
        raw = folder / 'tmp.wav'
        save(raw, total)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(raw), '-c:a', 'libvorbis', '-q:a', '6',
                        str(folder / f'snd_musica_{name}.ogg')], check=True)
        raw.unlink()
        if stems_folder:
            out = Path(stems_folder) / name
            out.mkdir(parents=True, exist_ok=True)
            save(out / f'{name}.wav', total)
            (out / f'{name}.mid').write_bytes(score(song))
            for part, x in stems.items():
                save(out / f'{name}-{part}.wav', x)
        rms = np.sqrt(np.mean(g.high(total.mean(0), 120) ** 2))
        top = max(n[3] for n in song.notes if n[0] == 'melodia')
        print(f'{name}: {total.shape[1] / SR:.1f} s, pico {20 * np.log10(np.max(np.abs(total))):.1f} dB, média {20 * np.log10(rms):.1f} dB, '
              f'picos baixados até {song.held[0]:.1f} dB em {song.held[1]:.1f}% do tempo, nota mais aguda da melodia {top}')


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else None)
