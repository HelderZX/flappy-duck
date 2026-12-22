"""Propostas de patos novos. Não entram no jogo: só geram as folhas desta pasta.

Partem da animação do pato-real, que já tem cores próprias para cabeça, corpo, asa, bico e patas.
Uso: python3 propostas/patos.py
"""
import json
import math
import re
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
WEB = HERE.parent / 'web'
OX, OY, SIZE = 5, 12, (42, 44)  # espaço a mais à volta, para chapéus e capacetes
INK = '131313'
RAMPS = {
    'head': ['0c2e44', '134c4c', '195e4f', '1e6f50', '29834d', '33984b'],
    'body': ['1c121c', '391f21', '4c2625', '5d2c28', '753b30', '8a4836'],
    'wing': ['a55c41', 'bf6f4a'],
    'beak': ['ffa214', 'ffb51d', 'ffc825', 'ffeb57'],
    'feet': ['c64524', 'da5e1c', 'ed7614', 'ffa214'],
}
WHITE = ['424c6e', '657392', '7c8aa6', '92a1b9', 'afbacd', 'c7cfdd']
ORANGE = ['c64524', 'da5e1c', 'ed7614', 'ffa214']
PIX = {
    'A': INK, '1': '1b1b1b', '2': '272727', '3': '3d3d3d', 'w': 'ffffff', 'l': 'c7cfdd', 'm': '92a1b9', 'n': '657392',
    'y': 'ffeb57', 'g': 'ffc825', 'a': 'ffa214', 'o': 'ed7614', 'O': 'c64524', 'r': 'ea323c', 'R': 'c42430', 'q': '891e2b',
    '4': '3b1443', '5': '622461', '6': '93388f', '7': 'ca52c9', 'b': '0069aa', 'B': '0098dc', 'c': '94fdff', 'G': '33984b',
    't': '5d2c28', 'T': '8a4836', 'e': 'f6ca9f',
}
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def frames():
    atlas = json.loads(re.search(r'ATLAS = (.*)', (WEB / 'sprites.js').read_text()).group(1))
    sheet = Image.open(WEB / 'sprites.png').convert('RGBA')
    s = atlas['duck02']
    return [sheet.crop((x, y, x + s['w'], y + s['h'])) for x, y in s['f']]


class Duck:
    """Um quadro do pato, com as partes separadas. (x, y) são as do desenho original no quadro 0."""

    def __init__(self, src, i):
        self.i = i
        self.img = Image.new('RGBA', SIZE)
        self.part = {}
        for y in range(src.height):
            for x in range(src.width):
                p = src.getpixel((x, y))
                if not p[3]:
                    continue
                c = '%02x%02x%02x' % p[:3]
                self.part[x, y] = ('ink', 0)
                if c in ('272727', 'afbacd'):
                    self.part[x, y] = ('eye', c)
                for name, ramp in RAMPS.items():
                    if c in ramp and (name != 'feet' or y > 20) and (name != 'beak' or y <= 20):
                        self.part[x, y] = (name, ramp.index(c))
        eye = [k for k, v in self.part.items() if v[0] == 'eye' and v[1] == '272727']
        self.hx = min(x for x, _ in eye) - 20
        self.hy = max(y for _, y in eye) - 7

    def put(self, x, y, colour, head=False):
        if head:
            x, y = x + self.hx, y + self.hy
        x, y = x + OX, y + OY
        if 0 <= x < SIZE[0] and 0 <= y < SIZE[1]:
            self.img.putpixel((x, y), rgb(PIX.get(colour, colour)))

    def paint(self, head, body, wing, beak=RAMPS['beak'], feet=ORANGE, eye='272727', shine='afbacd'):
        ramps = {'head': head, 'body': body, 'wing': wing, 'beak': beak, 'feet': feet}
        for (x, y), (name, n) in self.part.items():
            c = INK if name == 'ink' else (eye if n == '272727' else shine) if name == 'eye' else ramps[name][n]
            self.put(x, y, c)

    def stamp(self, x0, y0, rows, head=False):
        for j, row in enumerate(rows):
            for i, c in enumerate(row):
                if c != '.':
                    self.put(x0 + i, y0 + j, c, head)

    def where(self, *names):
        return [(k, v[1]) for k, v in self.part.items() if v[0] in names]


def mandarim(d):
    d.paint(['5d2c28', '8a4836', 'bf6f4a', 'ed7614', 'ffa214', 'ffc825'], ['391f21', '5d2c28', '8a4836', 'bf6f4a', 'e69c69', 'f6ca9f'],
            ['1e6f50', '33984b'], beak=['891e2b', 'c42430', 'ea323c', 'f5555d'])
    green, white = ['0c2e44', '134c4c', '1e6f50', '1e6f50', '33984b', '5ac54f'], ['92a1b9', 'afbacd', 'c7cfdd', 'c7cfdd', 'ffffff', 'ffffff']
    for (x, y), n in d.where('head'):
        hx, hy = x - d.hx, y - d.hy
        if hy <= 4:
            d.put(x, y, green[n])
        elif hy <= 8 and hx <= 22 and not (hy == 8 and hx > 18):
            d.put(x, y, white[n])
    for (x, y), n in d.where('body'):
        if x >= 20 and y >= 15:
            d.put(x, y, ['2a1a3c', '3b1443', '4a1a52', '622461', '7a3078', '93388f'][n])
    for y in range(16, 23):
        if d.part.get((20, y), ('', 0))[0] in ('body', 'wing'):
            d.put(20, y, 'ffffff')
    # Penacho atrás da cabeça e as velas cor de laranja das asas
    d.stamp(10, 6, ['..AAA', 'AAGGA', 'AoooG', '.AAoo', '...AA'], head=True)
    d.stamp(6, 10, ['..AA.....', '.AyoA....', '.AyaoA...', '..AyaoAA.', '..AyaaooA', '...AyaaoO', '...AAyaOO', '.....AAAA'])


def pirata(d):
    d.paint(WHITE, ['0c1a2e', '0c2e44', '12385a', '0f4670', '00518a', '0069aa'], ['0069aa', '0098dc'], beak=RAMPS['beak'])
    d.stamp(14, 6, ['222222222', '...222222', '......222'], head=True)
    d.stamp(11, -4, [
        '......AAAAAAA.....', '....AA2222222AA...', '...A22222wwww22A..', 'AAA222222w1w12222AAA'[:18], 'A32A22222wwww22A23A'[:18],
        'A322AA2222ww22AA23A'[:18], '.A3222AAAAAAAA223A', '..AgggggggggggggA.', '...AAAAAAAAAAAAA..'], head=True)
    # Gola e botões dourados do casaco
    d.stamp(14, 14, ['.ggggggg.', 'ggaaaaagg'], head=True)
    for y in (18, 21):
        d.put(22, y, 'g')


def ninja(d):
    dark = ['0e0e18', '1a1c2c', '20233a', '262b44', '2f3656', '3a4466']
    d.stamp(1, 5, ['AAA........', 'ArrA.......', 'AgrrA......', '.AAgA......', '..AglA.....', '...AmlA....', '....AmlA...', '.....AmlA..', '......AmlA.', '.......AmlA', '........AmA'])
    d.paint(dark, dark, ['3a4466', '4f5b80'], feet=['0e0e18', '1a1c2c', '262b44', '3a4466'])
    d.stamp(17, 6, ['lll', 'lll'], head=True)
    d.stamp(22, 6, ['ll', 'll'], head=True)
    d.stamp(14, 3, ['.rrrrrrrrr.', 'RrrrrrrrrrR', 'qRRRRRRRRRq'], head=True)
    wave = [['.AAAAA.', 'ArrrrrA', '.AAArRA', '.ArrRA.', 'ArRAA..', '.AA....'], ['..AAAA.', 'AArrrrA', 'ArRArRA', '.AArRA.', '.ArrA..', '..AA...'],
            ['AA.AAA.', 'ArArrrA', '.ArRrRA', '..ArRA.', '.ArrA..', '..AA...']][d.i % 3]
    d.stamp(8, 3, wave, head=True)


def astronauta(d):
    d.stamp(7, 9, ['.AAAAAA.', 'AllllmnA', 'AlrrlmnA', 'AllllmnA', 'AllllmnA', 'AmmmmmnA', '.AAAAAA.'])
    d.paint(['da5e1c', 'ffa214', 'ffb51d', 'ffc825', 'ffda3f', 'ffeb57'], ['657392', '7c8aa6', '92a1b9', 'c7cfdd', 'e3e6ef', 'ffffff'],
            ['ed7614', 'ffa214'], beak=ORANGE, feet=['424c6e', '657392', '92a1b9', 'c7cfdd'])
    # Capacete de vidro
    cx, cy, r = 21 + d.hx, 6 + d.hy, 9.2
    glass = rgb(PIX['c'])
    for y in range(-6, 24):
        for x in range(8, 36):
            k = math.hypot(x - cx, y - cy)
            p = (x + OX, y + OY)
            if y - d.hy > 13 or not (0 <= p[0] < SIZE[0] and 0 <= p[1] < SIZE[1]):
                continue
            if r - 1 <= k < r:
                d.img.putpixel(p, rgb('c7cfdd' if x + y < cx + cy else '92a1b9'))
            elif r <= k < r + 1:
                d.img.putpixel(p, rgb(INK))
            elif k < r - 1:
                old = d.img.getpixel(p)
                d.img.putpixel(p, tuple(round(a * .86 + b * .14) for a, b in zip(old[:3], glass)) + (255,) if old[3] and old[:3] != rgb(INK)[:3] else old if old[3] else glass[:3] + (70,))
    d.stamp(14, 0, ['...ww', '..w..', '.w...', '.w...'], head=True)
    d.stamp(13, 13, ['.AAAAAAAAAAAAA.', 'AlllllllllllmnA', '.AmmmmmmmmmnnA.', '..AAAAAAAAAAA..'], head=True)
    d.stamp(21, 19, ['rb', 'gG'])


def feiticeiro(d):
    robe = ['1c1030', '2a1a4a', '3b1443', '4a1a52', '622461', '7a3078']
    d.paint(WHITE, robe, ['7a3078', '93388f'])
    for x, y in ((8, 19), (11, 22), (15, 24), (21, 21)):
        for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            if d.part.get((x + i, y + j), ('', 0))[0] in ('body', 'wing'):
                d.put(x + i, y + j, 'y' if (i, j) == (0, 0) else 'g')
    d.stamp(18, 11, ['AlllllllA', 'AmwwlwllA', '.AmwllwA.', '.AmlwlA..', '..AmlA...', '...AA....'], head=True)
    d.stamp(9, -10, [
        '..AAAA...........', '.A6665A..........', 'A65AA66A.........', '.AA..A665A.......', '.....A6665A......', '.....A66y65A.....',
        '.....A6yyy665A...', '......A6y66665A..', '......A66666665A.', '.....A666666g665A', '.....AgggggggggA.', '.AAAAAaaaaaaaaaAAAA',
        'A56666666666666665A', '.A555555555555555A.', '..AAAAAAAAAAAAAAA..'], head=True)


def barcelos(d):
    black = ['0a0a0a', '131313', '1b1b1b', '272727', '333338', '3d3d46']
    d.paint(black, black, ['4a4a55', '5d5d6b'], beak=RAMPS['beak'], eye='272727', shine='ffffff')
    d.stamp(19, 6, ['ww.', '...'], head=True)
    d.stamp(22, 6, ['w', 'w'], head=True)
    d.stamp(19, 7, ['w'], head=True)
    # Crista, barbela e o rabo às cores do galo
    d.stamp(13, -2, ['...AA.AA....', '..ArrArrAA..', '.ArrrrrrrrA.', '.ArrrrrrrrrA', 'ArRrRRrRRRrA', 'ARRRRRRRRRA.', '.A.........'], head=True)
    d.stamp(22, 11, ['ArrA', 'ArRA', '.AA.'], head=True)
    d.stamp(0, 8, ['..AAA...', '.ArrrAA.', 'ArAAggrA', 'AAggAAgrA', 'AgAABBAgA', 'AAABAAGBA', '..ABAGAGA', '...AAGAA'])
    # Coração e pintas pintadas à mão
    d.stamp(17, 17, ['.yy.yy.', 'yrryrry', 'yrrrrry', '.yrrry.', '..yry..', '...y...'])
    for x, y, c in ((16, 13, 'w'), (18, 14, 'g'), (20, 13, 'w'), (8, 21, 'w'), (10, 23, 'g'), (13, 24, 'w'), (16, 24, 'B')):
        d.put(x, y, c, head=y < 15)
    for x, y, c in ((9, 18, 'B'), (12, 19, 'g'), (14, 17, 'w')):
        if d.part.get((x, y), ('', 0))[0] in ('body', 'wing'):
            d.put(x, y, c)


def fenix(d):
    flick = d.i % 3
    tail = [['...AA.....', '..AyA.AA..', '.AagAAyA..', 'AoagAagA..', 'ArogaaogA.', '.ArroaogaA', '..ArroooaA', '...AArrooA', '.....AAAA.'],
            ['.AA.......', 'AyA..AA...', 'AagAAygA..', '.AoagagA..', 'AAroaaogA.', 'ArrooaogaA', '.ArrroooaA', '..AAArrooA', '.....AAAA.'],
            ['....AA....', 'AA.AyA.A..', 'AyAAgaAyA.', 'AogaagagA.', '.AroagoogA', '.ArroaogaA', '..ArroooaA', '...AArrooA', '.....AAAA.']][flick]
    d.stamp(-3, 7, tail)
    d.paint(['891e2b', 'c42430', 'ea323c', 'ed7614', 'ffa214', 'ffc825'], ['571c27', '891e2b', 'a7212e', 'c42430', 'ea323c', 'ed7614'],
            ['ffa214', 'ffeb57'], beak=['3d3d3d', '3d3d3d', '5d5d5d', '858585'], feet=['3d3d3d', '3d3d3d', '5d5d5d', '858585'], eye='272727', shine='ffffff')
    crest = [['..AA.......', '.AyA.AA....', '..AgAyA.AA.', '.AAagagAyA.', 'AyaoaoaagA.', '.AAorooaoaA', '...AAAAAAA.'],
             ['.....AA....', 'AA..AyA....', 'AyA.AgA.AA.', '.AgAagaAyA.', '..AaoaoagA.', '.AorrooaoaA', '..AAAAAAAA.'],
             ['...AA......', '..AyA...A..', '.AAgA.AAyA.', 'AyAagAygaA.', '.AgaoaaogA.', '..AorooaoaA', '...AAAAAAA.']][flick]
    d.stamp(12, -2, crest, head=True)
    d.stamp(15, 4, ['aaaaaaa'], head=True)
    for k in range(3):  # fagulhas que ficam para trás
        x, y = -4 + (d.i * 2 + k * 5) % 9 - 1, 5 + (k * 7 + d.i * 3) % 18
        if (x, y) not in d.part and not d.img.getpixel((x + OX, y + OY))[3]:
            d.put(x, y, 'yao'[k])


def galaxia(d):
    d.paint(['1a1040', '2a1a5e', '45238a', '6b2fa8', '9a3fc0', 'ca52c9'], ['0c0a24', '14123a', '1a1a50', '20246a', '283a8a', '3150a8'],
            ['6b2fa8', 'ca52c9'], beak=['0098dc', '26b4e8', '5ed6f5', '94fdff'], feet=['0069aa', '0084c4', '0098dc', '5ed6f5'], eye='ffffff', shine='94fdff')
    spots = [(7, 18), (10, 21), (14, 23), (18, 16), (21, 19), (19, 23), (12, 18), (16, 20), (23, 17), (6, 20), (9, 23)]
    for k, (x, y) in enumerate(spots):
        phase = (d.i + k * 3) % 10
        if d.part.get((x, y), ('', 0))[0] not in ('body', 'wing') or phase > 7:
            continue
        d.put(x, y, 'w' if phase < 5 else 'c')
        if phase == 2 and k % 2 == 0:
            for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if d.part.get((x + i, y + j), ('', 0))[0] in ('body', 'wing'):
                    d.put(x + i, y + j, 'c')
    for x, y in ((17, 4), (22, 4), (16, 9)):
        d.put(x, y, 'w', head=True)
    # Poeira de estrelas que fica para trás
    for k in range(7):
        x, y = 2 - (d.i + k * 3) % 10, 9 + (k * 5) % 14
        if not d.img.getpixel((x + OX, y + OY))[3] if 0 <= x + OX else False:
            d.put(x, y, ['ca52c9', 'c', 'w', '9a3fc0'][k % 4])


SKINS = [('Mandarim', mandarim), ('Pirata', pirata), ('Ninja', ninja), ('Astronauta', astronauta),
         ('Feiticeiro', feiticeiro), ('Barcelos', barcelos), ('Fénix', fenix), ('Galáxia', galaxia)]


def make():
    out = {}
    for name, dress in SKINS:
        out[name] = []
        for i, src in enumerate(frames()):
            d = Duck(src, i)
            dress(d)
            out[name].append(d.img)
    return out


if __name__ == '__main__':
    ducks = make()
    sheet = Image.new('RGBA', (SIZE[0] * 10, SIZE[1] * len(ducks)))
    for j, row in enumerate(ducks.values()):
        for i, img in enumerate(row):
            sheet.paste(img, (i * SIZE[0], j * SIZE[1]))
    sheet.save(HERE / 'patos.png')
