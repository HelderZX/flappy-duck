"""Os desenhos do menu inicial: as placas do recorde e das moedas, o botão Jogar, o lago e os patos a nadar.

Não há ficheiros guardados: `tools/gamemaker.py` chama `drawings()` e faz os sprites a partir daqui. Os patos
a nadar saem dos patos do jogo, por isso um pato novo aparece no lago sem se desenhar mais nada.

    python tools/menu.py <pasta>      guarda uma imagem de cada desenho, para ver
"""
import math
import random
import sys
from pathlib import Path

from PIL import Image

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


# ---------- Placas e botão ----------

def signs(icon):
    """Uma placa com a moldura prateada inteira e o desenho à esquerda; um quadro por número de algarismos."""
    icon = icon.crop(icon.getbbox())
    h = 25
    out = []
    for digits in range(1, 5):
        w = 4 + 4 + icon.width + 3 + digits * 8 - 1 + 4 + 4
        cv = Canvas(w, h)
        for y in range(h):
            for x in range(w):
                ring = min(x, y, w - 1 - x, h - 1 - y)
                corner = min(x, w - 1 - x) + min(y, h - 1 - y)
                if corner < 2:
                    continue
                shade = y > h - 4 or x > w - 4
                c = [INK, '#92a1b9' if shade else '#c7cfdd', '#657392' if shade else '#92a1b9', INK, '#0c2e44'][min(ring, 4)]
                if ring > 4:
                    c = '#134c4c'
                cv.put(x, y, INK if corner == 2 else c)
        cv.im.alpha_composite(icon, (8, (h - icon.height) // 2))
        full = Image.new('RGBA', (w + (4 - digits) * 8, h))
        full.paste(cv.im, (0, 0))
        out.append(full)
    return out


def play_button(art):
    """O botão Jogar com a face dourada."""
    gold = {'#92a1b9': '#ffc825', '#c7cfdd': '#ffeb57', '#657392': '#ed7614', '#7986a4': '#ffa214', '#7886a4': '#ffa214'}
    out = []
    for i, frame in enumerate(art('button_again')):
        im = frame.copy()
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                if a and b > r + 12 and b > 90:
                    c = '#%02x%02x%02x' % (r, g, b)
                    if c not in gold:
                        gold[c] = '#ffa214'
                    px[x, y] = rgb('#ffa214' if i and c == '#92a1b9' else gold[c])
        out.append(im)
    return out


# ---------- Lago ----------

VIEW = (60, 36)       # o canto do fundo que o menu mostra: o mesmo que MENU_X e MENU_Y no jogo
SHORE = 262           # linha da margem
LAKE = (216, 196)     # chega ao fundo do ecrã mais comprido
SKIES = [('wallpaper01', '#0a4a72', '#5fb4d9'), ('sky_dusk', '#3a2a58', '#f0a070'),
         ('sky_night', '#0a1a40', '#6f86c8'), ('sky_dawn', '#4a5c8c', '#f2c8c4')]


def mix(a, b, k):
    return tuple(round(x + (y - x) * k) for x, y in zip(a[:3], b[:3])) + (255,)


def lake(wall, deep, light):
    """O fundo virado ao contrário, a ondular mais quanto mais perto de quem olha."""
    w, h = LAKE
    rnd = random.Random(7)
    src = wall.convert('RGBA')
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
            c = src.getpixel(((x + VIEW[0] + shift) % src.width, row))
            c = mix(c, rgb(deep), .38)
            for j in range(thick):
                if top + j < h:
                    px[x, top + j] = c
    # Riscos de luz: curtos e juntos ao fundo, compridos e soltos à frente
    for _ in range(86):
        y = int(rnd.random() ** 1.3 * h)
        size = 3 + rnd.randint(0, 5) + y // 14
        x = rnd.randint(-size, w)
        for i in range(size):
            if 0 <= x + i < w:
                px[x + i, y] = mix(px[x + i, y], rgb(light), .16 if i in (0, size - 1) else .30)
    # Margem: erva escura com a linha de água clara
    earth = src.getpixel((VIEW[0], SHORE + VIEW[1] + 40))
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
        'board_home_record': signs(art('new_record')[0]), 'board_home_coins': signs(art('coin')[0]), 'button_play': play_button(art),
        'lake': [lake(art(name)[0], deep, light) for name, deep, light in SKIES],
        'reeds': [reeds()], 'lily': [lily(False), lily(True)],
    }
    cv = Canvas(11, 10)
    cv.stamp(DUCKLING, 0, 0, {'k': INK, 'Y': '#ffc825', 'L': '#ffeb57', 'S': '#ffa214', 'o': '#ed7614'})
    out['swim_duckling'] = afloat(cv.im, 9, 4)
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
