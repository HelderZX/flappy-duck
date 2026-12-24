"""Patinho acabado de sair do ovo do ninho. Peças desenhadas à mão, sem contorno: `peca` traça-o à volta."""
from patos.base import *

COR = {
    'y': '#ffeb57', 'Y': '#ffc825', 'o': '#ffa214', 'O': '#ed7614',  # penugem
    'k': INK, 'B': '#ffffff',  # olho
    'i': '#ffa214', 'h': '#ed7614', 'j': '#c64524',  # bico e patas
    'W': '#ffffff', 'e': '#f9e6cf', 's': '#f6ca9f', 'm': '#e69c69', 'n': '#bf6f4a',  # casca
}
PENUGEM, LARANJA, CASCA = '#da5e1c', '#8a4836', '#8a4836'  # linhas interiores

CABECA = [
    '...........y.....',
    '.......yyyyyy.y..',
    '.....yyyyyyyyyy..',
    '....yyyyyyyyyyyy.',
    '...Yyyyyyyyyyyyy.',
    '...Yyyyyyyyyyyyyy',
    '...YyyyyyyykByyyy',
    '.YYYyyyyyyykkyyyy',
    '...Yyyyyyyykkyyyy',
    '...Yyyyyyyyyyyyyy',
    '.oYYYyyyyooyyyyy.',
    '...YYyyyyooyyyY..',
    '...oYYYyyyyyYY...',
    '....ooYYYYYY.....',
]
BICO = [
    'ii....',
    'hhiiii',
    'jjhhh.',
    '.jj...',
]
CORPO = [
    '....YYYYYYYY..',
    '..oYooooooYY..',
    '.oYYyyoooyyyY.',
    'oYYYyyyyyyyyY.',
    'ooYYyyyyyyyyY.',
    'ooYYYyyyyyyYY.',
    'oooYYYYYYYYYo.',
]
OVO = [
    '..............W........',
    '..W..........WWW....W..',
    '.WWW....WW..WWeWW..WWW.',
    'WWeWW..WWeWWWeeeWnWWess',
    'WeeeWWWWeeeeeeeeenWssss',
    'eWWeeeeeeeeeeeeenesssss',
    '.eWeeeeeeeeeeeenesssss.',
    '.eeeeeeeeeeeeeeensssss.',
    '..eeeeeeeeeeeeessnsss..',
    '...seeeeeeeesssssssm...',
    '.....sssssssssssmm.....',
    '........mmmmmmm........',
]
TAMPA = [
    '...WWWWe....',
    '.WWWeeeees..',
    'WWeeeeeeess.',
    'Weeeeeeesss.',
    'eeeeeess.s..',
    'ee.essss....',
    '.....s......',
]
# da asa em baixo (0) à asa em cima (5), com o canto de cada uma
ASA = [
    (12, 25, [
        '......yyy..',
        '...yyyYYYo.',
        '..yYYYYYYoO',
        '.yYYYYOYYoO',
        '.YYYYOYYoO.',
        'yYYYOYYoOO.',
        'YYYOYYoO...',
        '.o.oYoO....',
        '...oO......',
    ]),
    (11, 25, [
        '.....yyyyy.',
        '..yyyYYYYYo',
        '.yYYYYYYYoO',
        'yYYOOOYYYoO',
        '.OOYYYYooO.',
        'yYYYYooOO..',
        '.ooooOO....',
    ]),
    (9, 23, [
        '...yyyyyyy..',
        '.yyYYYYYYYo.',
        'yYYYYYYYYYoO',
        '.OOOOOOYYYoO',
        'yYYYYYYYooO.',
        '.OoooooOOO..',
    ]),
    (8, 20, [
        '..yy........',
        '.yYYyyy.....',
        'yYYYYYYyy...',
        '.OOOYYYYYyy.',
        'yYYYOOYYYYoO',
        '.OoYYYOOYooO',
        '...OoooooOO.',
    ]),
    (7, 18, [
        '.yy.........',
        'yYYyyy......',
        '.oYYYYyy....',
        'yYOOOYYYyy..',
        '.oYYYOOOYYy.',
        '..OoYYYYYYYo',
        '....OooooooO',
        '......OOOOO.',
    ]),
    (5, 14, [
        '..yy.......',
        '.yYYy......',
        '.YYYYy.....',
        'yYOYYYy....',
        '.oYOYYYy...',
        'yYYYOYYYy..',
        '..OYYYOYYy.',
        '...OoYYYYYo',
        '....OOooYoO',
        '......OOooO',
        '.......OOO.',
    ]),
]
PATA = ['.hh.', '.ii.', 'iihj']

BATER = [0, 1, 2, 3, 4, 5, 4, 3, 2, 1]
SOBE = [0, 0, 1, 2, 2, 2, 2, 2, 1, 0]       # cabeça e corpo, como no pato original
OVO_Y = [0, 0, 0, 0, 1, 1, 1, 1, 1, 0]      # a casca vai atrás do pato
TAMPA_Y = [0, 0, -1, -1, 0, 0, 0, 0, 0, 0]  # a tampa salta quando a cabeça desce
PATAS = [(0, 1), (0, 1), (0, 0), (1, 0), (1, 0), (1, 0), (1, 0), (0, 0), (0, 1), (0, 1)]


def vizinhos(x, y):
    return (x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)


def peca(d, linhas, cor, *partes):
    cheios = {(x + i, y + j): c for grelha, x, y in partes
              for j, l in enumerate(grelha) for i, c in enumerate(l) if c != '.'}
    for p, c in cheios.items():
        d.put(*p, COR[c])
        linhas.pop(p, None)
        for v in vizinhos(*p):
            if v not in cheios:
                d.put(*v, cor)
                linhas[v] = cor


def vestir(d):
    n = d.n
    d.im.paste((0, 0, 0, 0), (0, 0, 42, 44))
    y, o, linhas = SOBE[n], OVO_Y[n], {}
    for x, dy in zip((16, 23), PATAS[n]):
        peca(d, linhas, LARANJA, (PATA, x, 37 + o - dy))
    peca(d, linhas, LARANJA, (BICO, 31, 17 + y))
    peca(d, linhas, PENUGEM, (CORPO, 15, 23 + y), (CABECA, 15, 10 + y))
    peca(d, linhas, CASCA, (TAMPA, 16, 8 + y + TAMPA_Y[n]))
    peca(d, linhas, CASCA, (OVO, 10, 25 + o))
    x, dy, asa = ASA[BATER[n]]
    peca(d, linhas, PENUGEM, (asa, x, dy + y))
    for p in linhas:  # o contorno de fora é preto, as linhas de dentro não
        if any(not d.px[v][3] for v in vizinhos(*p)):
            d.put(*p, INK)
