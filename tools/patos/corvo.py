"""Pato disfarçado de corvo, mal. Peças desenhadas à mão, sem contorno: `peca` traça-o à volta."""
from patos.base import *

COR = {
    '2': BODY[1], '3': BODY[2], '4': BODY[3], '5': BODY[4], '6': BODY[5],  # o pato
    'e': '#272727', 'd': '#3d3d3d', 'c': '#5d5d5d', 'b': '#657392',  # o fato, nas cores do corvo
    'k': INK, 'w': '#ffffff', 'R': '#9e2835', 'T': '#e69c69', 't': '#bf6f4a',  # olhos e cordel
    'Y': '#ffc825', 'y': '#ffeb57', 'i': '#ffa214', 'h': '#ed7614', 'j': '#c64524',
}

CORPO = [
    '..............dddddddddd..',
    '............dddddddddddcd.',
    '66.........edddddddddddcdd',
    '566.......eddddddddddddddd',
    '.5666...5eddddddddddddddde',
    '.4566665edddddddddddddddde',
    '..4566665eddddeddddeddddee',
    '...455666edde6edde6edde66.',
    '....4455666e666e666e6665..',
    '......3445566666666654....',
    '.........233445555543.....',
]
CABECA = [
    '....bbbccc...',
    '..bbccccccd..',
    '.bccdkkkddcd.',
    '.bcdkRRRkdcd.',
    'bccdkRTRkdddd',
    'bcddkRRRkdddd',
    'bcdddkkkccccd',
    'cdddddc56kw66',
    'cddddc566kk66',
    'ttdddc566kk66',
    'ddttdc566666t',
    'eddcttttttttc',
    '.eddddc55555c',
    '..eddddccccd.',
    '...eddddddd..',
]
PENAS = [
    '...bc',
    '.bbcc',
    'bbccc',
    '..ccc',
    '.bbcc',
]
NO = [
    '...TT',
    'TTTTt',
    '...tT',
    '..tT.',
    '..T..',
]
BICO = [
    'hhhhii',
    'hhhhhi',
    '.jjjj.',
]
POSTICO = [
    'tyy.....',
    'tyyyyy..',
    'tYYYYYyY',
    'tiiiii..',
]
PONTOS = ['T...T', 'T...T', 'T...T']  # o capuz cosido ao fato
# da asa em baixo (0) à asa em cima (5), com o canto de cada uma
ASA = [
    (11, 27, [
        '....bbbb..',
        '..bbccccb.',
        '..bccccccd',
        '.bcccccccd',
        '.bcceccecdd',
        '.bcceccecdd',
        '.bcceccecdd',
        '.bcceccedd.',
        '..bceccecd.',
        '..b..bc.dd.',
        '.....b..b..',
    ]),
    (9, 27, [
        '......bbb..',
        '....bbcccb.',
        '...bccccccb',
        '..bcccccccd',
        '.bccceccecd',
        '.bcceccecdd',
        'bccecccecd.',
        'bcceccecdd.',
        '.b.bccecd..',
        '...bc.cd...',
        '...b..b....',
    ]),
    (7, 26, [
        '.......bbbb..',
        '.....bbccccb.',
        '...bbccccccccb',
        '.bbccceecccccd',
        'bcceeeccccccd',
        '.eecccceecccdd',
        'bcccceeccddd.',
        '.bb.ecccddd..',
        '....bcddd....',
    ]),
    (7, 24, [
        '..bbbbbbbb...',
        'bbccccccccbb.',
        '.ceeeeeeeccccb',
        'bbccccccccccd',
        '.eeeeeeeeccdd',
        '.bbcccccccdd.',
        '...bccccddd..',
    ]),
    (6, 19, [
        '..bb..........',
        '.bccbbb.......',
        '..ecccccbb....',
        'bbceecccccbb..',
        '.bccceecccccb.',
        '..eeccceeccccb',
        '.bbceeecceecccd',
        '...bccceecccdd.',
        '.....bcccddd..',
    ]),
    (7, 17, [
        '...bb.......',
        '..bccb......',
        '..bcccb.....',
        'bb.cccbb....',
        '.bceccccb...',
        '.bccecccb...',
        'beccceccccb.',
        '.beccceccccb',
        '..becccecccb',
        '..bbeccceccd',
        '...bceccccdd',
        '.....ddddd..',
    ]),
]
PATA = ['.iih', 'iihj']

BATER = [0, 1, 2, 3, 4, 5, 4, 3, 2, 1]
SOBE = [0, 0, 1, 2, 2, 2, 2, 2, 1, 0]  # cabeça, como no pato original
PENAS_Y = [0, 0, -1, -1, 0, 0, 0, 0, 1, 1]


def peca(d, *partes):
    cheios = {(x + i, y + j): c for linhas, x, y in partes
              for j, l in enumerate(linhas) for i, c in enumerate(l) if c != '.'}
    for a, b in cheios:
        for v in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
            if v not in cheios:
                d.put(*v, INK)
    for p, c in cheios.items():
        d.put(*p, COR[c])


def vestir(d):
    n = d.n
    d.im.paste((0, 0, 0, 0), (0, 0, 42, 44))
    y = SOBE[n]
    peca(d, (PATA, 18, 38))
    peca(d, (CORPO, 4, 26))
    peca(d, (NO, 11, 20 + y))
    peca(d, (PENAS, 14, 14 + y + PENAS_Y[n]), (CABECA, 17, 12 + y))
    peca(d, (BICO, 31, 23 + y))
    peca(d, (POSTICO, 31, 19 + y))
    d.put(16, 21 + y, COR['t'])  # o cordel, do nó à base do bico postiço
    d.put(30, 22 + y, COR['t'])
    d.stamp(PONTOS, 23, 26 + y, COR)
    peca(d, ASA[BATER[n]][2:] + ASA[BATER[n]][:2])
