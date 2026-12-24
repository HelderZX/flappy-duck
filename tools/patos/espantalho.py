"""Pato espantalho: saco de serapilheira cheio de palha, chapéu torto, olho de botão e estaca em vez de patas."""
from patos.base import INK

COR = {
    # serapilheira
    '1': '#5a3728', '2': '#94643f', '3': '#c69660', '4': '#e6c088',
    # palha
    'o': '#a85a14', 'y': '#ffc825', 'Y': '#ffeb77',
    # chapéu e cauda, de palha mais velha
    'a': '#8a5a24', 'c': '#d3a040', 'e': '#f6d57e',
    # ganga, bico de pano e botão
    'g': '#2b62a0', 's': '#c9502a', 't': '#f08a42', 'w': '#fff3d0', 'k': INK,
}

CORPO = (10, 25, [
    '...........3333332...',
    '...........3444433...',
    '..........344444433..',
    '.333....33344444443332',
    '3333333333444444443332',
    '3344433344444444433332',
    '2333444444444433333322',
    '.23333333333333333322.',
    '..233333333333333222..',
    '...2222333333322222...',
    '.....222222222222.....',
])
CABECA = (21, 14, [
    '...444...',
    '.3444444.',
    '344444444',
    '344444444',
    '344444444',
    '344444444',
    '334444443',
    '.33444433',
    '.2333333.',
    '.2233333.',
    '.2333333.',
])
BOTAO = (23, 17, [
    '..11..',
    '.1ww1.',
    '1wkww1',
    '1wwww1',
    '1wkww1',
    '.1ww1.',
    '..11..',
])
BICO = (30, 19, [
    'tt....',
    'ttttt.',
    'tttttt',
    'ssss..',
    '.ss...',
])
CHAPEU = (16, 5, [
    '......eee.cc......',
    '.....eecccccc.....',
    '.....eccccccca....',
    '.....gccccccgg..ec',
    '.....ggggggggceecc',
    '...eecggggggcccca.',
    '.eeecccccccccccaa.',
    'eeccccccccccccaa..',
    'ccccccccccaaaa.a..',
    'c.ccaaccaa.a......',
    '..c..a..a.........',
])
GOLA = (21, 24, [
    '.yYyyYyy.',
    'yYoYyoYyo',
    '.y.oy.oy.',
])
CAUDA = (4, 27, [
    '....ccc',
    '..cccca',
    'cccacca',
    '..accaa',
    '.cca.ca',
    '.a..ca.',
])
ESTACA = (19, 36, [
    '112',
    '122',
    '122',
    '122',
])
ASAS = [
    (6, 26, [
        '..........344443.',
        '........344444444',
        '.......3444444444',
        '......34444444443',
        '.....344444444433',
        '....2344444444332',
        '....233444444332.',
        '...oo2333443322..',
        '..yyooo23332.....',
        '.YYyyYYoo22......',
        'YYy.YYyyoo.......',
        'y..YYy.YYy.......',
        '..YYy..Yy........',
        '..y...Yy.........',
    ]),
    (2, 26, [
        '..............344443.',
        '...........3444444444',
        '.........344444444444',
        '........3444444444443',
        '........3444444444433',
        '........2344444444332',
        '.....yyyo23344443332.',
        '..yYYYYyoo2333322....',
        'YYYyyyyYYYo222.......',
        'yy..YYYYyyo..........',
        '..YYYyy.YYo..........',
        '..yy..YYyy...........',
        '......yy.............',
    ]),
    (5, 17, [
        '.yYy..............',
        '..yYYy............',
        '....yYYo..........',
        '.....YYYo.........',
        '.yyyyYYYo34.......',
        'yYYYYYYyo3444.....',
        '.....YYyo344444...',
        '....YYyoo34444444.',
        '..yYYy.o.234444444',
        '.yyy......23444444',
        '............233444',
        '...............223',
    ]),
    (5, 13, [
        '...yy.............',
        '...yYy............',
        '....yYy...........',
        '.yy..YYYo.........',
        '.yYYyyYYo.........',
        '...yYYYYYo34......',
        '....yyYYYo344.....',
        '.yyyYYYyo34444....',
        'yYYYYyyoo2344444..',
        '.yyy..o.23444444..',
        '.........23444444.',
        '..........23444444',
        '...........2334444',
        '.............23344',
        '...............223',
    ]),
    (5, 10, [
        '.....yy...........',
        '.y...yYy..........',
        '.yYy.yYy..........',
        '..yYy.YYo.........',
        '...yYyYYo.........',
        '....YYYYo.........',
        '....YYYYo3........',
        '.yyyYYYoo34.......',
        'yYYYYyyo2344......',
        '.yyy...23444......',
        '........23444.....',
        '........234444....',
        '.........234444...',
        '.........2344444..',
        '..........2344444.',
        '...........2344444',
        '............234444',
        '..............2344',
    ]),
]
PONTOS = (24, 28, [
    '..w....',
    '.......',
    '......w',
    'w......',
    '.......',
    '.......',
    '...w...',
])
REMENDO = (25, 29, [
    'gggg.',
    'ggggg',
    'ggggg',
    '.gggg',
    '.ggg.',
])


# por quadro: desvio da cabeça e do chapéu (que se atrasa), da cauda, e asa
POSES = [
    ((0, 0), 0, -1, 0), ((1, 0), 0, -1, 0), ((1, 1), -1, -2, 1), ((1, 2), -1, 1, 2), ((1, 2), 0, 1, 3),
    ((1, 2), 0, 1, 4), ((1, 2), 0, 1, 3), ((1, 2), 0, 0, 2), ((1, 1), 0, -2, 1), ((1, 0), 0, -1, 0),
]


def vestir(d):
    (dx, dy), chapeu, cauda, asa = POSES[d.n]
    d.im.paste((0, 0, 0, 0), (0, 0, 42, 44))

    def peca(p, dx=0, dy=0, linha=None):
        x0, y0, grelha = p
        px = {(x0 + dx + i, y0 + dy + j): c for j, r in enumerate(grelha) for i, c in enumerate(r) if c != '.'}
        for x, y in px:
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if linha and q not in px and 0 <= q[0] < 42 and 0 <= q[1] < 44 and d.px[q][3]:
                    d.put(*q, linha)
        for q, c in px.items():
            d.put(*q, COR[c])

    peca(CAUDA, 0, cauda)
    peca(ESTACA)
    peca(CORPO, linha=COR['1'])
    peca(REMENDO, linha=COR['1'])
    peca(PONTOS)
    peca(CABECA, dx, dy)
    peca(BICO, dx, dy)
    peca(GOLA, dx, dy, COR['1'])
    peca(BOTAO, dx, dy)
    peca(CHAPEU, dx, dy + chapeu, COR['1'])
    peca(ASAS[asa], linha=COR['1'])
    solido = {(x, y) for x in range(42) for y in range(44) if d.px[x, y][3]}
    for x, y in solido:
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q not in solido:
                d.put(*q, INK)
