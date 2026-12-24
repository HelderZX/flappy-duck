"""Os desenhos do menu inicial: a moldura das placas, o botão de sair, o lago e os patos a nadar.

Não há ficheiros guardados: `tools/gamemaker.py` chama `drawings()` e faz os sprites a partir daqui. Os patos
a nadar saem dos patos do jogo, por isso um pato novo aparece no lago sem se desenhar mais nada.

    python tools/menu.py <pasta>      guarda uma imagem de cada desenho, para ver
"""
import math
import random
import sys
from pathlib import Path

from PIL import Image

import fundo
from end_screen import label

INK = '#131313'
CLEAR = (0, 0, 0, 0)


def rgb(c, a=255):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (a,)


class Canvas:
    def __init__(self, w, h):
        self.im = Image.new('RGBA', (w, h))
        self.w, self.h = w, h

    def put(self, x, y, c, a=255):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.im.putpixel((x, y), rgb(c, a))

    def stamp(self, rows, x, y, colors):
        for j, row in enumerate(rows):
            for i, c in enumerate(row):
                if c in colors:
                    self.put(x + i, y + j, colors[c])


# ---------- Placas ----------

def frame():
    """A moldura prateada de todas as placas: o jogo estica-a a partir dos cantos (fd_frame)."""
    n = 17
    cv = Canvas(n, n)
    for y in range(n):
        for x in range(n):
            ring = min(x, y, n - 1 - x, n - 1 - y)
            corner = min(x, n - 1 - x) + min(y, n - 1 - y)
            if corner < 2:
                continue
            shade = y > n - 4 or x > n - 4
            c = [INK, '#92a1b9' if shade else '#c7cfdd', '#657392' if shade else '#92a1b9', INK, '#0c2e44', '#134c4c'][min(ring, 5)]
            cv.put(x, y, INK if corner == 2 else c)
    return cv.im


def exit_button(art):
    """O botão de sair no formato dos outros botões pequenos: o da pausa, com a cruz no lugar das barras."""
    cross = ['XX....XX', 'XXX..XXX', '.XXXXXX.', '..XXXX..', '..XXXX..', '.XXXXXX.', 'XXX..XXX', 'XX....XX']
    out = []
    for i, blank in enumerate(art('button_pause')):
        im = blank.copy()
        face = im.getpixel((8, 10 + i * 3))
        for y in range(7 + i * 3, 21 + i * 2):
            for x in range(8, 22):
                im.putpixel((x, y), face)
        cv = Canvas(*im.size)
        cv.im = im
        y0 = 10 + i * 3
        cv.stamp(cross, 11, y0 + 1, {'X': '#657392'})
        cv.stamp(cross, 11, y0, {'X': '#272727'})
        out.append(cv.im)
    return out


# ---------- Lago ----------

VIEW = (60, 36)       # o canto do fundo que o menu mostra: o mesmo que MENU_X e MENU_Y no jogo
SHORE = 262           # linha da margem
EDGE = 20             # folga para a ondulação
LAKE = (312, 196)     # chega ao fundo do ecrã mais comprido, com 6 pixels a mais de cada lado para ondular e largura para deslizar no arranque da partida
SKIES = [('#0a4a72', '#5fb4d9'), ('#3a2a58', '#f0a070'), ('#0a1a40', '#6f86c8'), ('#4a5c8c', '#f2c8c4')]


def mix(a, b, k):
    return tuple(round(x + (y - x) * k) for x, y in zip(a[:3], b[:3])) + (255,)


def mirrored(sky):
    """O fundo tal como o menu o mostra, sem as nuvens, que andam sozinhas. Começa EDGE pixels à esquerda do ecrã."""
    out = Image.new('RGBA', (LAKE[0] + 2 * EDGE, SHORE + VIEW[1] + 60))
    for la in fundo.layers(sky):
        if la.get('drift'):
            continue
        im = la['im']
        for x in range(-EDGE - round(VIEW[0] * la['speed']) % im.width - im.width, LAKE[0] + EDGE, im.width):
            if x + im.width > -EDGE:
                whole = Image.new('RGBA', out.size)
                whole.paste(im, (x + EDGE, la['y']))
                out.alpha_composite(whole)
    return out


def lake(sky, deep, light):
    """O fundo virado ao contrário, a ondular mais quanto mais perto de quem olha."""
    w, h = LAKE
    rnd = random.Random(7)
    src = mirrored(sky)
    out = Image.new('RGBA', (w, h))
    px = out.load()
    band = 0
    edges = []
    while band < h:
        thick = 1 + band // 50
        edges.append((band, thick, rnd.randint(-1, 1) * (1 + band // 45)))
        band += thick
    for top, thick, shift in edges:
        row = max(0, SHORE + VIEW[1] - 1 - round(top * 1.15) - 8)
        for x in range(w):
            c = src.getpixel((x - 6 + EDGE + shift, row))
            c = mix(c, rgb(deep), .38)
            for j in range(thick):
                if top + j < h:
                    px[x, top + j] = c
    # Riscos de luz: curtos e juntos ao fundo, compridos e soltos à frente
    for _ in range(45):
        y = int(rnd.random() ** 1.3 * h)
        size = 3 + rnd.randint(0, 5) + y // 14
        x = rnd.randint(-size, w)
        for i in range(size):
            if 0 <= x + i < w:
                px[x + i, y] = mix(px[x + i, y], rgb(light), .16 if i in (0, size - 1) else .30)
    # Margem: erva escura com a linha de água clara
    earth = src.getpixel((EDGE, SHORE + VIEW[1] + 40))
    for x in range(w):
        tall = 1 + round(1.2 + math.sin(x / 9) + math.sin(x / 4.1 + 2) * .8)
        for j in range(max(1, tall)):
            px[x, j] = mix(earth, (0, 0, 0), .15)
        if (x // 5) % 4:
            px[x, max(1, tall)] = mix(px[x, max(1, tall)], rgb(light), .45)
    return out


# ---------- Quem anda no lago ----------

def ripples(cv, left, right, y, step):
    """A água à volta de quem nada: um risco claro que abre e fecha."""
    for x in range(left - 2 - step, right + 3 + step):
        cv.put(x, y, '#bfe3f2' if left - step < x < right + step else '#7db7d3', 255 if left - step < x < right + step else 150)
    for x in list(range(left - 1 + step, left + 6)) + list(range(right - 7, right - step + 1)):
        cv.put(x, y + 2, '#bfe3f2', 120)


def afloat(body, line, pad=6):
    """Um bicho cortado na linha de água, com o reflexo: dois quadros virados à direita e dois à esquerda."""
    w, below = body.width + pad * 2, 12
    top = body.crop((0, 0, body.width, line))
    box = top.crop((0, line - 3, body.width, line)).getbbox()
    out = []
    for flip in (False, True):
        for step in (0, 1):
            cv = Canvas(w, line + below)
            for j in range(2, below - 1):
                sway = [0, 1, 0, -1][(j // 2 + step * 2) % 4]
                fade = 95 - j * 6
                for x in range(body.width):
                    c = top.getpixel((x, line - j))
                    if c[3] and (j + step) % 4:
                        cv.im.putpixel((x + pad + sway, line + j), c[:3] + (fade,))
            cv.im.alpha_composite(top, (pad, 0))
            ripples(cv, box[0] + pad, box[2] + pad - 1, line, step)
            out.append(cv.im.transpose(Image.FLIP_LEFT_RIGHT) if flip else cv.im)
    return out


DUCKLING = ['....kkkk...',
            '...kYYYYk..',
            '...kLYYkYk.',
            '...kLYYYoo.',
            'kk.kYYYYok.',
            'kYkkYYYYk..',
            'kYYYLYYYYk.',
            '.kYLLYYYSk.',
            '.kYYYYYSSk.',
            '..kSSSSSk..']

REEDS = ['......b........',
         '......b........',
         '.....kBk.......',
         '.....kBk...b...',
         '.....kBk...b...',
         '.g...kBk..kBk..',
         '.g...kBk..kBk.g',
         '.gg...G...kBk.g',
         '..g...G...kBk.g',
         '..gg..G.g..G.gg',
         '...g..G.g..G.g.',
         '...gg.G.g..Ggg.',
         '....g.Ggg..Gg..',
         '....ggGg..gGg..',
         '.....gGg..gGg..',
         '.....gGgg.gG...',
         '......GGg.GG...',
         '......GGg.GG...',
         '......GGggGG...',
         '......GGgGGG...',
         '......GGgGG....']

CHECK = ['.......kk.',
         '......kGGk',
         '.kk..kGGk.',
         'kGGkkGGk..',
         '.kGGGGk...',
         '..kGGk....',
         '...kk.....']

LILY = ['....lllllll....',
        '..llLLLLLgggl..',
        '.lLLLLLd..gggg.',
        'lLLLLLLLdggggGl',
        '.gGGGGGGGGGGGg.',
        '...gggggggggg..']


def reeds():
    cv = Canvas(15, 23)
    cv.stamp(REEDS, 0, 0, {'b': '#8a4836', 'B': '#8a4836', 'k': '#391f21', 'g': '#33984b', 'G': '#1e6f50'})
    for x in range(2, 14):
        cv.put(x, 21, '#bfe3f2', 170 if 4 < x < 12 else 90)
    return cv.im


def lily(flower):
    cv = Canvas(15, 11)
    cv.stamp(LILY, 0, 5, {'l': '#134c4c', 'L': '#5ac54f', 'g': '#33984b', 'G': '#1e6f50', 'd': '#134c4c'})
    if flower:
        cv.stamp(['...w...', '.wpwpw.', 'wpwywpw', '.pwywp.', '..ppp..'], 5, 2, {'w': '#ffffff', 'p': '#f68187', 'y': '#ffc825'})
    return cv.im


def drawings(art, ducks):
    """Todos os desenhos do menu. `art(nome)` devolve os quadros de um desenho do jogo."""
    out = {
        'frame': [frame()], 'button_exit': exit_button(art),
        'lake': [lake(sky, deep, light) for sky, (deep, light) in enumerate(SKIES)],
        'reeds': [reeds()], 'lily': [lily(False), lily(True)],
    }
    cv = Canvas(11, 10)
    cv.stamp(DUCKLING, 0, 0, {'k': INK, 'Y': '#ffc825', 'L': '#ffeb57', 'S': '#ffa214', 'o': '#ed7614'})
    out['swim_duckling'] = afloat(cv.im, 9, 4)
    # O que falta, no quadro do fim
    for name, words in (('missing', 'Faltam'), ('missing_one', 'Falta'), ('points', 'pontos'), ('point', 'ponto'),
                        ('coins', 'moedas'), ('coin', 'moeda'), ('buy', 'Já podes comprar'), ('all', 'Já tens tudo')):
        out['goal_' + name] = [label(words)]
    cv = Canvas(10, 7)
    cv.stamp(CHECK, 0, 0, {'k': INK, 'G': '#5ac54f'})
    out['check'] = [cv.im]
    for name in ducks:
        body = art(name)[0]
        out['swim_' + name] = afloat(body, body.height - 7)
    return out


if __name__ == '__main__':
    import json
    import re
    ROOT = Path(__file__).resolve().parent.parent
    atlas = json.loads(re.search(r'ATLAS = (.*)', (ROOT / 'referencia/sprites.js').read_text(encoding='utf-8')).group(1).rstrip(';'))
    sheet = Image.open(ROOT / 'referencia/sprites.png').convert('RGBA')
    cut = lambda name: [sheet.crop((x, y, x + atlas[name]['w'], y + atlas[name]['h'])) for x, y in atlas[name]['f']]
    to = Path(sys.argv[1])
    to.mkdir(parents=True, exist_ok=True)
    for name, frames in drawings(cut, [n for n in atlas if n.startswith('duck')]).items():
        for i, frame in enumerate(frames):
            frame.save(to / f'{name}_{i}.png')
