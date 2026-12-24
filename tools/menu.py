"""Os desenhos do menu inicial: o logótipo, a tabuleta do recorde, o botão Jogar, o lago e os patos a nadar.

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


# ---------- Logótipo ----------

STONE = dict(hi='#ffffff', top='#c7cfdd', base='#c7cfdd', sh='#92a1b9', dk='#657392', ex='#424c6e')
GOLD = dict(hi='#fff6b0', top='#ffeb57', base='#ffc825', sh='#ffa214', dk='#ed7614', ex='#8a4836')
CUT = {0: [], 1: [1], 2: [2, 1], 3: [3, 2, 1], 4: [4, 2, 1, 1], 5: [5, 3, 2, 1, 1], 6: [6, 4, 3, 2, 1, 1]}


def block(x, y, w, h, corners=(1, 1, 1, 1)):
    """Retângulo com os cantos em degraus: cima-esquerda, cima-direita, baixo-direita, baixo-esquerda."""
    out = set()
    for j in range(h):
        left = right = 0
        for row, a, b in ((j, corners[0], corners[1]), (h - 1 - j, corners[3], corners[2])):
            if row < len(CUT[a]):
                left = max(left, CUT[a][row])
            if row < len(CUT[b]):
                right = max(right, CUT[b][row])
        out |= {(x + i, y + j) for i in range(left, w - right)}
    return out


def letter_k():
    out = block(0, 0, 8, 27, (2, 2, 2, 2))
    for j in range(27):
        x0 = 7 + int(max(0, abs(j - 13) - 3) * .72)
        out |= {(i, j) for i in range(x0, min(22, x0 + 9))}
    return out - {(21, 0), (21, 26), (20, 0), (20, 26)}


LETTERS = {
    'F': block(0, 0, 18, 7, (2, 1, 1, 0)) | block(0, 0, 7, 26, (2, 0, 1, 1)) | block(0, 12, 15, 6, (0, 1, 1, 0)),
    'l': block(0, 0, 7, 26),
    'a': block(0, 8, 20, 18, (5, 1, 1, 5)) - block(6, 13, 7, 8, (2, 1, 1, 2)),
    'p': (block(0, 8, 20, 18, (1, 5, 5, 0)) | block(0, 8, 7, 25, (1, 0, 1, 1))) - block(7, 13, 7, 8, (1, 2, 2, 1)),
    'y': (block(0, 8, 7, 14, (1, 1, 0, 0)) | block(0, 15, 19, 10, (0, 0, 0, 5)) | block(12, 8, 7, 24, (1, 1, 3, 0))
          | block(3, 27, 16, 6, (1, 0, 5, 1))) - block(7, 8, 5, 11, (0, 0, 1, 1)),
    'D': block(0, 0, 22, 27, (2, 6, 6, 2)) - block(8, 7, 7, 13, (0, 3, 3, 0)),
    'U': block(0, 0, 30, 27, (0, 0, 6, 6)) - block(7, -1, 16, 15, (0, 0, 2, 2)) - {(0, 0), (6, 0), (23, 0), (29, 0)},
    'C': block(0, 0, 21, 27, (6, 4, 4, 6)) - block(8, 7, 14, 13, (3, 0, 0, 3)) | block(13, 0, 8, 9, (0, 4, 2, 0))
         | block(13, 18, 8, 9, (0, 2, 4, 0)),
    'K': letter_k(),
}


def around(p):
    return [(p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1)]


def letter(cv, name, ox, oy, paint, depth, band=0):
    face = {(x + ox, y + oy) for x, y in LETTERS[name]}
    full = face | {(x, y + d) for x, y in face for d in range(1, depth + 1)}
    for p in full:
        for q in around(p):
            if q not in full:
                cv.put(*q, INK)
    for p in full - face:
        cv.put(*p, paint['ex'])
    for x, y in face:
        c = paint['base'] if y - oy >= band + (x - ox) // 3 % 2 else paint['top']
        if (x, y + 1) not in face:
            c = paint['dk']
        elif (x, y + 2) not in face or (x + 1, y) not in face:
            c = paint['sh']
        elif (x, y - 1) not in face:
            c = paint['hi']
        elif (x - 1, y) not in face:
            c = paint['top']
        cv.put(x, y, c)


def curve(points):
    out = []
    path = [points[0]] + points + [points[-1]]
    for i in range(1, len(path) - 2):
        p = path[i - 1:i + 3]
        for k in range(24):
            t = k / 24
            out.append(tuple(round(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
                             for a, b, c, d in zip(*p)))
    return list(dict.fromkeys(out + [points[-1]]))


def vine(cv, points, behind=False):
    light, dark = ('#1e6f50', '#134c4c') if behind else ('#5ac54f', '#33984b')
    body = {(x + i, y + j) for x, y in curve(points) for i in (0, 1) for j in (0, 1)}
    for p in body:
        for q in around(p):
            if q not in body:
                cv.put(*q, INK)
    for x, y in body:
        cv.put(x, y, light if (x, y - 1) not in body or (x - 1, y) not in body else dark)


LEAF = ['...kkkk..',
        '..kLLLLk.',
        '.kLLLLGk.',
        'kLLLGGDk.',
        'kLGGDDk..',
        'kGGDDk...',
        '.kkkk....']


def leaf(cv, x, y, flip=False):
    cv.stamp([r[::-1] for r in LEAF] if flip else LEAF, x, y, {'k': INK, 'L': '#5ac54f', 'G': '#33984b', 'D': '#1e6f50'})


def logo():
    """Duas partes, para o pato escolhido se sentar no U: o que fica atrás dele e o que fica à frente."""
    back, front = Canvas(134, 80), Canvas(134, 80)
    vine(back, [(13, 5), (18, 2), (24, 3), (29, 9)], True)
    vine(back, [(63, 8), (68, 3), (78, 3), (86, 9)], True)
    vine(back, [(88, 28), (97, 34), (106, 28)], True)
    for name, x, y in zip('Flappy', (6, 27, 37, 60, 83, 106), (7, 5, 3, 2, 3, 5)):
        letter(back, name, x, y, STONE, 2)
    for p in ((20, 9), (19, 10), (19, 11), (18, 11), (75, 27), (74, 26), (74, 25), (118, 20), (119, 21), (119, 22)):
        back.put(*p, '#92a1b9')
    vine(back, [(25, 25), (29, 22), (34, 20)])
    vine(back, [(81, 22), (85, 25), (90, 28)])
    vine(back, [(116, 25), (121, 22), (127, 20)])
    leaf(back, 7, 3, True), leaf(back, 32, 14), leaf(back, 58, 5, True), leaf(back, 76, 17, True), leaf(back, 125, 14)
    for name, x, cv in (('D', 13, back), ('U', 38, front), ('C', 71, front), ('K', 95, front)):
        letter(cv, name, x, 47, GOLD, 3, 8)
        for i, j in ((2, 3), (2, 4), (3, 2), (4, 2)):
            cv.put(x + i, 47 + j, '#ffffff')
    return [cv.im.crop((5, 1, 133, 78)) for cv in (back, front)]


# ---------- Tabuleta e botão ----------

def record_board(art):
    """A tabuleta da pausa, mais curta, com os cordões da tabuleta dos pontos."""
    panel, hang = art('pause_panel')[0], art('board_points')[0]
    w, h, cord = 92, 36, 9
    out = Image.new('RGBA', (w, h + cord))
    for x in (15, w - 22):
        for y in range(0, cord, 4):
            out.paste(hang.crop((20, 0, 27, 4)), (x, y))
    half, low = w // 2, 14
    for sx, dx in ((0, 0), (panel.width - half, half)):
        out.alpha_composite(panel.crop((sx, 0, sx + half, h - low)), (dx, cord))
        out.alpha_composite(panel.crop((sx, panel.height - low, sx + half, panel.height)), (dx, cord + h - low))
    return out


def play_button(art):
    """O botão Jogar com a face dourada das letras do logótipo."""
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
    back, front = logo()
    out = {
        'logo': [back], 'logo_front': [front], 'board_home': [record_board(art)], 'button_play': play_button(art),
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
