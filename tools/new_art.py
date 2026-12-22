"""Desenhos novos, feitos ao pixel com a paleta dos originais.

Cada função devolve o desenho sem contorno; o contorno quase preto de 1 pixel é posto no fim.
"""
import math

from PIL import Image, ImageDraw

INK = (19, 19, 19, 255)
PAL = {
    '1': (27, 27, 27), '2': (39, 39, 39), '3': (61, 61, 61), '4': (93, 93, 93), '5': (133, 133, 133),
    'w': (255, 255, 255), 'l': (199, 207, 221), 'm': (146, 161, 185), 'n': (101, 115, 146), 'N': (66, 76, 110),
    'y': (255, 235, 87), 'g': (255, 200, 37), 'a': (255, 162, 20), 'o': (237, 118, 20), 'O': (190, 82, 12),
    'r': (234, 50, 60), 'R': (196, 36, 48), 'q': (137, 30, 43), 'p': (245, 85, 93),
    'b': (138, 72, 54), 'c': (93, 44, 40), 'd': (57, 31, 33), 't': (191, 111, 74), 'T': (230, 156, 105),
    'e': (246, 202, 159), 'E': (249, 230, 207), 'x': (148, 253, 255), 'z': (0, 152, 220),
}


def ascii_art(rows):
    img = Image.new('RGBA', (max(map(len, rows)), len(rows)))
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c not in '. ':
                img.putpixel((x, y), PAL[c] + (255,))
    return img


def outline(img, pad=1):
    out = Image.new('RGBA', (img.width + 2 * pad, img.height + 2 * pad))
    out.paste(img, (pad, pad))
    solid = {(x, y) for x in range(out.width) for y in range(out.height) if out.getpixel((x, y))[3]}
    for x, y in solid:
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            p = (x + i, y + j)
            if p not in solid and 0 <= p[0] < out.width and 0 <= p[1] < out.height:
                out.putpixel(p, INK)
    return out


CROW_BODY = [
    '......................................',
    '......33333...........................',
    '.....3444333..........................',
    '....344433333.........................',
    '....34wr433333........................',
    'aggg34rr4333333.......................',
    '.oaa.3444333333333....................',
    '..o...333333333333333.................',
    '......2333333333333333333.............',
    '.......333333333333333333333..........',
    '.......23333333333333333333333333.....',
    '........23333333333333333332333333333.',
    '.........2233333333333333222.23322333.',
    '...........2223333333322222....2222...',
    '.............222222222222.............',
    '...............2222222................',
    '................4..4..................',
    '...............44.44..................',
]
# Asas: (contorno da asa, linhas das penas), em coordenadas do corpo
CROW_WINGS = [
    ([(13, 9), (15, 1), (19, -7), (23, -11), (24, -7), (27, -9), (27, -5), (30, -6), (28, 0), (25, 6), (22, 10)],
     [((24, -7), (20, 3)), ((27, -5), (22, 5))]),
    ([(12, 8), (17, 5), (24, 4), (33, 4), (30, 6), (34, 8), (29, 9), (31, 11), (25, 12), (18, 12)],
     [((30, 6), (21, 8)), ((29, 9), (21, 10))]),
    ([(12, 9), (22, 8), (25, 13), (27, 19), (24, 18), (24, 22), (21, 20), (20, 24), (17, 19), (14, 14)],
     [((24, 18), (20, 12)), ((21, 20), (17, 13))]),
]


def crow(frame):
    img = Image.new('RGBA', (40, 40))
    body = ascii_art(CROW_BODY)
    img.paste(body, (1, 13), body)
    wing = Image.new('RGBA', img.size)
    d = ImageDraw.Draw(wing)
    points, feathers = CROW_WINGS[frame]
    at = lambda p: (p[0] + 1, p[1] + 13)
    d.polygon([at(p) for p in points], fill=PAL['4'] + (255,))
    # Metade de baixo da asa à sombra, um fio de luz azulada na frente
    solid = {(x, y) for x in range(40) for y in range(40) if wing.getpixel((x, y))[3]}
    for x, y in solid:
        if frame == 2 and (x - 1, y) not in solid or frame < 2 and ((x - 1, y) not in solid or (x, y - 1) not in solid) and x < 25:
            wing.putpixel((x, y), PAL['n'] + (255,))
        elif (x + 2, y) not in solid or (x, y + 2) not in solid:
            wing.putpixel((x, y), PAL['3'] + (255,))
    for a, b in feathers:
        d.line([at(a), at(b)], fill=PAL['2'] + (255,))
    rim = outline(wing, 0)
    img.alpha_composite(rim)
    return outline(img)


def bubble(n=42):
    """Grande à volta do pato, pequena para apanhar."""
    img = Image.new('RGBA', (n, n))
    c = (n - 1) / 2
    for y in range(n):
        for x in range(n):
            # Anéis medidos a partir da borda, para terem a mesma espessura nos dois tamanhos
            r = math.hypot(x - c, y - c) + 21 - n / 2
            a = math.degrees(math.atan2(y - c, x - c))
            if 19.5 <= r <= 20.6:
                img.putpixel((x, y), PAL['l'] + (255,) if -170 < a < -20 else PAL['m'] + (255,))
            elif 18.4 <= r < 19.5 and 10 < a < 100:
                img.putpixel((x, y), PAL['x'] + (255,))
            elif 15.4 <= r <= 17.4 and (-160 < a < -118 or -108 < a < -98):
                img.putpixel((x, y), PAL['w'] + (255,))
            elif 15.8 <= r <= 16.9 and 35 < a < 62:
                img.putpixel((x, y), PAL['x'] + (255,))
            elif r < 19.5:
                img.putpixel((x, y), PAL['x'] + (38,))
    return img


def magnet():
    img = Image.new('RGBA', (22, 23))
    for y in range(23):
        for x in range(22):
            dx, dy = x - 10.5, y - 10.5
            r = math.hypot(dx, dy) if y < 11 else abs(dx)
            if not 4.6 <= r <= 10.8:
                continue
            if y >= 17:
                c = 'w' if x in (1, 2, 16) else 'n' if x in (5, 21, 20) else 'l' if x < 5 or x == 17 else 'm'
            else:
                light = (-dx - dy) / 1.4 if y < 11 else -dx / 1.4
                c = 'R' if r > 9.6 and light < 0 or r < 5.8 and light > 0 else 'r'
                if 8 < r < 9.6 and light > 5:
                    c = 'p'
                if y == 16:
                    c = 'q'
            img.putpixel((x, y), PAL[c] + (255,))
    return outline(img)


HOURGLASS = [
    'bttttttttttttttb',
    'cbbbbbbbbbbbbbbc',
    'dccccccccccccccd',
    '..lwmmmmmmmmmn..',
    '..lwmmmmmmmmmn..',
    '..lwyyyggggaan..',
    '...lwyygggaan...',
    '....lwygaann....',
    '.....lwgan......',
    '......lgn.......',
    '......lgn.......',
    '.....lmgmn......',
    '....lwmgmmnn....',
    '...lwmmgmmmmn...',
    '..lwmmmgmmmmmn..',
    '..lwmyyygggmmn..',
    '..lwyyygggaaan..',
    'bttttttttttttttb',
    'cbbbbbbbbbbbbbbc',
    'dccccccccccccccd',
]

FEATHER = [
    '................yyy',
    '.............yyyyyg',
    '...........yyyyyEgg',
    '.........yyyyyyEggg',
    '........yyyyyyEggga',
    '.......yyyyygEgggga',
    '......yyyyygEgggga.',
    '.....yyyyygEgggga..',
    '.....yyyygEgggga...',
    '....yyyygEggg......',
    '....yyygEggggaa....',
    '....yygEgggga......',
    '....ygEggga........',
    '.....Eggaa.........',
    '....Eoo............',
    '...oo..............',
    '..oo...............',
    '.oo................',
    'oo.................',
]

NEST = [
    '...........EEEEE...........',
    '.........EEEEEEeee.........',
    '........EEwEEEEeeee........',
    '........EwEEEEEeeeT........',
    '.t.....EEwEEEEEeeeeT.....t.',
    '..tb...EEEEEEEEeeeeT...bt..',
    'cttTttbcEEEEEEEeeeTcbttTtbc',
    '.btttTttbbccccccccbbttTttb.',
    'dcbbttttTTttbttTTttttttbbcd',
    '.cttbbbttttttTttttbbbbttbc.',
    '..bbttTtbbbbbbbbbttTttbbc..',
    '.t.cbbttttTTtttttttbbcc..b.',
    '....dccbbbbtttbbbbbccd.....',
    '......ddccccccccccdd.......',
]

DUCK = [
    '......xx...',
    '.....xxxx..',
    '.....xx.xxx',
    'x....xxxx..',
    'xx.xxxxx...',
    'xxxxxxxxx..',
    'xxxxxxxxx..',
    '.xxxxxxx...',
    '...xxx.....',
]


def medal(tones, ribbon):
    """tones: brilho, luz, base, sombra, fundo do relevo."""
    hi, light, base, dark, deep = tones
    img = Image.new('RGBA', (24, 32))
    for y in range(11):
        for x in range(4, 20):
            left = 4 + y // 3 <= x <= 9 + y // 3
            right = 14 - y // 3 <= x <= 19 - y // 3
            if left or right:
                k = x - 4 - y // 3 if left else x - 14 + y // 3
                img.putpixel((x, y), PAL[ribbon[1] if k in (2, 3) else ribbon[0] if left else ribbon[2]] + (255,))
    cx, cy = 11.5, 20.5
    ring = outline(img, 0)
    img = ring
    for y in range(9, 32):
        for x in range(24):
            r = math.hypot(x - cx, y - cy)
            if r > 11.6:
                continue
            lit = (cx - x) + (cy - y)
            if r > 10.6:
                c = INK
            elif r > 8.6:
                c = PAL[hi if lit > 9 else light if lit > -2 else dark] + (255,)
            elif r > 7.7:
                c = PAL[deep if lit > 0 else light] + (255,)
            else:
                c = PAL[base] + (255,)
            img.putpixel((x, y), c)
    for y, row in enumerate(DUCK):
        for x, c in enumerate(row):
            if c == 'x':
                img.putpixel((6 + x, 16 + y), PAL[deep] + (255,))
    for y, row in enumerate(DUCK):
        for x, c in enumerate(row):
            if c == 'x' and (y == 0 or DUCK[y - 1][x] != 'x'):
                img.putpixel((6 + x, 15 + y + 1), PAL[dark] + (255,))
    return img


def empty_nest():
    rows = ['.' * 27] * 6 + [NEST[6].replace('E', 'd').replace('e', 'd').replace('T', 'T', 1)] + NEST[7:]
    return outline(ascii_art(rows))


def all_art():
    ribbon = ('r', 'l', 'R')
    return {
        'crow': [crow(0), crow(1), crow(2)],
        'bubble': [bubble()],
        'bubble_small': [outline(bubble(22))],
        'magnet': [magnet()],
        'hourglass': [outline(ascii_art(HOURGLASS))],
        'feather': [outline(ascii_art(FEATHER))],
        'nest': [outline(ascii_art(NEST)), empty_nest()],
        'medal': [medal('eTtbc', ribbon), medal('wlmnN', ribbon), medal('Eygao', ribbon)],
    }
