"""Pato mealheiro: loiça vidrada cor-de-rosa, com a moeda do jogo meio enfiada na ranhura, a subir quando as asas descem."""
from patos.base import INK

COR = {
    # vidrado
    '0': '#5c1f45', '1': '#93305f', '2': '#c94f80', '3': '#ea7ba0', '4': '#f8a3bb', '5': '#ffcbd6', 'W': '#ffffff',
    # flor pintada
    'b': '#2a56b8', 'c': '#ffeb57',
    # bico
    'p': '#a34900', 'q': '#ed7614', 'r': '#ffa214', 's': '#ffc825', 't': '#ffeb57',
    'k': INK,
    # moeda, com as cores do jogo
    'D': '#c95f08', 'E': '#ed7614', 'F': '#ffa214', 'G': '#ffc825',
}

CORPO = (7, 23, [
    '....4444444444...........',
    '...4444444444444333333...',
    '.4444444444444443333333..',
    '4444WW555555554444333333.',
    '344444444444444444333332',
    '3444444444444444443333322',
    '34WW444444444444443333322',
    '23WW444444444444433333322',
    '.2WWW44444444444333333221',
    '.223444444444443333332221',
    '..2333333333333333332221.',
    '...22233333333333322211..',
    '....1222222222222222111..',
    '.....11122222333322111...',
    '.......111111111111......',
])
RABO = (7, 21, [
    '.33.',
    '2333',
    '2333',
    '2233',
    '2223',
])
CABECA = (22, 14, [
    '...444...',
    '.4555443.',
    '45WW54433',
    '4WW554433',
    '4WW554333',
    '345544333',
    '.34443332',
    '.23333322',
    '.1222222.',
    '.1233333.',
])
OLHO = (27, 17, [
    'Wk',
    'kk',
    'kk',
])
BICO = (30, 19, [
    '.ss...',
    'rtsss.',
    'qrrrrq',
    'pqqq..',
])
PES = (12, 36, [
    '2222.........2222',
    '1233.........1233',
    '1233.........1233',
    '0122.........0122',
])
FLOR = (23, 26, [
    '.bb.bb.',
    'bbbbbbb',
    'bbbcbbb',
    '.bcccb.',
    'bbbcbbb',
    'bbbbbbb',
    '.bb.bb.',
])
RANHURA = (11, 24, [
    '0000000000',
    '0000000000',
])
MOEDA = [
    '..EFFE..',
    '.FGGGGF.',
    'EGGFFGGE',
    'FGFGGFGF',
    'FGFGGFGF',
    'EGGFFGGD',
    '.DGGGGD.',
    '..DEED..',
]
ASAS = [
    (11, 29, [
        '.....4444.',
        '..45555WW4',
        '4555555W54',
        '3445555443',
        '.334444433',
        '...33333..',
    ]),
    (9, 28, [
        '......4444..',
        '44445555WW4.',
        '45555555WW54',
        '345555555443',
        '.33445554433',
        '...33444433.',
        '.....3333...',
    ]),
    (6, 26, [
        '444............',
        '45555554444444.',
        '.45555555555WW4',
        '..4455555555W43',
        '..3445555555443',
        '....3444444433.',
        '......333333...',
    ]),
    (4, 25, [
        '444..............',
        '45554............',
        '.455554444444444.',
        '.445555555555WW44',
        '..44555555555W443',
        '...3445555555443.',
        '.....34444444433.',
        '.......333333....',
    ]),
    (2, 23, [
        '.44...............',
        '4554..............',
        '45555.............',
        '.455555...........',
        '4445555544444444..',
        '45555555555555WW4.',
        '.4455555555555W443',
        '..334555555555443.',
        '....3445555544433.',
        '......334444433...',
        '.........333......',
    ]),
]

# por quadro: quanto desce a cabeça, topo da moeda e asa
POSES = [
    (0, 18, 0), (0, 18, 0), (1, 19, 1), (2, 20, 2), (2, 21, 3),
    (2, 21, 4), (2, 21, 3), (2, 20, 2), (1, 19, 1), (0, 18, 0),
]


def vestir(d):
    dy, moeda, asa = POSES[d.n]
    d.im.paste((0, 0, 0, 0), (0, 0, 42, 44))

    def peca(p, dy=0, linha=None):
        x0, y0, grelha = p
        px = {(x0 + i, y0 + dy + j): c for j, r in enumerate(grelha) for i, c in enumerate(r) if c != '.'}
        for x, y in px:
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if linha and q not in px and 0 <= q[0] < 42 and 0 <= q[1] < 44 and d.px[q][3]:
                    d.put(*q, linha)
        for q, c in px.items():
            d.put(*q, COR[c])

    peca(PES)
    peca(CORPO, linha=COR['0'])
    peca(RABO, linha=COR['1'])
    peca(RANHURA)
    peca((12, moeda, MOEDA[:25 - moeda]), linha=INK)
    peca(FLOR)
    peca(CABECA, dy)
    peca(OLHO, dy)
    peca(BICO, dy, COR['p'])
    x0, y0, grelha = ASAS[asa]
    for j, r in enumerate(grelha):
        for i, c in enumerate(r):
            if c != '.' and d.px[x0 + i, y0 + j + 2][3]:
                d.put(x0 + i, y0 + j + 2, COR['2'])
    peca(ASAS[asa], linha=COR['1'])
    solido = {(x, y) for x in range(42) for y in range(44) if d.px[x, y][3]}
    for x, y in solido:
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q not in solido:
                d.put(*q, INK)
