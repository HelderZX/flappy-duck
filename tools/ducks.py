"""Os patos com personagem, vestidos sobre a animação do pato-real.

O pato-real já tem cores próprias para cabeça, corpo, asa, bico e patas; cada pato troca-as e
acrescenta o que é seu. As cristas acompanham a cabeça.
"""
from PIL import Image

OX, OY, SIZE = 5, 12, (42, 44)  # espaço a mais à volta, para cristas e caudas
INK = '131313'
RAMPS = {
    'head': ['0c2e44', '134c4c', '195e4f', '1e6f50', '29834d', '33984b'],
    'body': ['1c121c', '391f21', '4c2625', '5d2c28', '753b30', '8a4836'],
    'wing': ['a55c41', 'bf6f4a'],
    'beak': ['ffa214', 'ffb51d', 'ffc825', 'ffeb57'],
    'feet': ['c64524', 'da5e1c', 'ed7614', 'ffa214'],
}
ORANGE = ['c64524', 'da5e1c', 'ed7614', 'ffa214']
PIX = {
    'A': INK, '1': '1b1b1b', '2': '272727', '3': '3d3d3d', 'w': 'ffffff', 'l': 'c7cfdd', 'm': '92a1b9', 'n': '657392',
    'y': 'ffeb57', 'g': 'ffc825', 'a': 'ffa214', 'o': 'ed7614', 'O': 'c64524', 'r': 'ea323c', 'R': 'c42430', 'q': '891e2b',
    '4': '3b1443', '5': '622461', '6': '93388f', '7': 'ca52c9', 'b': '0069aa', 'B': '0098dc', 'c': '94fdff', 'G': '33984b',
    't': '5d2c28', 'T': '8a4836', 'e': 'f6ca9f',
}
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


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


SKINS = [('mandarim', mandarim), ('barcelos', barcelos), ('fenix', fenix), ('galaxia', galaxia)]


def ducks(mallard):
    """Cada pato novo, com os dez quadros da animação."""
    out = {}
    for name, dress in SKINS:
        out['duck_' + name] = []
        for i, src in enumerate(mallard):
            d = Duck(src, i)
            dress(d)
            out['duck_' + name].append(d.img)
    return out
