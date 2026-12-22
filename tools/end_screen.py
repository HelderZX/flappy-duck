"""As peças da tela de fim de partida, continuadas a partir das tabuletas, dos botões e das letras do jogo."""
from PIL import Image

from new_art import INK, PAL, all_art, ascii_art, outline

NAVY = (12, 46, 68, 255)
GREEN = (19, 76, 76, 255)

# Letra fina do "Recorde", para as etiquetas do quadro. Começam 2 linhas acima as maiúsculas, o d e o t.
THIN = {
    'R': ['cccc.', 'd...c', 'd...c', 'cccc.', 'd...d', 'd...d', 'd...d'],
    'P': ['cccc.', 'd...c', 'd...c', 'cccd.', 'd....', 'd....', 'd....'],
    'M': ['c...c', 'cc.cc', 'd.c.d', 'd...d', 'd...d', 'd...d', 'd...d'],
    'e': ['', '', '.ccc.', 'd...c', 'ccccc', 'd....', '.ddd.'],
    'c': ['', '', '.ccc', 'd...', 'd...', 'd...', '.ddd'],
    'o': ['', '', '.ccc.', 'd...c', 'd...d', 'd...d', '.ddd.'],
    'r': ['', '', 'c.cc', 'cc..', 'd...', 'd...', 'd...'],
    'd': ['....c', '....c', '.cccc', 'd...d', 'd...d', 'd...d', '.dddd'],
    'n': ['', '', 'cccc.', 'd...c', 'd...d', 'd...d', 'd...d'],
    't': ['.c.', '.c.', 'ccc', '.d.', '.d.', '.d.', '.dd'],
    's': ['', '', '.ccc', 'd...', '.cc.', '...d', 'ddd.'],
    'a': ['', '', '.ccc.', '....c', '.cccc', 'd...d', '.dddd'],
}

# Letras gordas, no feitio dos algarismos do placar
FAT = {
    'Q': ['..xxxxx..', '.xxxxxxx.', 'xxx...xxx', 'xxx...xxx', 'xxx...xxx', 'xxx...xxx', 'xxx...xxx', 'xxx...xxx',
          'xxx...xxx', 'xxx...xxx', 'xxx.xxxxx', 'xxx..xxxx', '.xxxxxxx.', '..xxxxxxx', '.......xx'],
    'u': [''] * 4 + ['xxx..xxx'] * 7 + ['xxxxxxxx', '.xxxxxxx', '..xxxxxx'],
    'a': [''] * 4 + ['.xxxxxx.', '.xxxxxxx', '.....xxx', '..xxxxxx', '.xxxxxxx', 'xxx..xxx', 'xxx..xxx', 'xxxxxxxx',
                     'xxxxxxxx', '.xxxxxxx'],
    'c': [''] * 4 + ['..xxxxx', '.xxxxxx', 'xxxx...', 'xxx....', 'xxx....', 'xxx....', 'xxxx...', 'xxxxxxx', '.xxxxxx',
                     '..xxxxx'],
    '!': ['xxx'] * 9 + ['.x.', '', 'xxx', 'xxx', 'xxx'],
}


def label(word):
    img = Image.new('RGBA', (len(word) * 6, 8))
    x = 0
    for ch in word:
        for y, row in enumerate(THIN[ch]):
            for i, c in enumerate(row):
                if c != '.':
                    img.putpixel((x + i, y), PAL['l' if c == 'c' else 'm'] + (255,))
        x += max(map(len, THIN[ch])) + 1
    img = img.crop((0, 0, x, 8))
    # A mesma sombra azul que o "Recorde" tem por dentro das letras
    lit = {(i, j) for i in range(x) for j in range(8) if img.getpixel((i, j))[3]}
    for i, j in lit:
        if (i + 1, j + 1) not in lit and i + 1 < x and j + 1 < 8:
            img.putpixel((i + 1, j + 1), NAVY)
    return img


def title(word):
    parts = []
    for ch in word:
        rows = FAT[ch]
        w = max(map(len, rows))
        solid = {(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == 'x'}
        part = Image.new('RGBA', (w, 15))
        for x, y in solid:
            c = 'l' if (x, y - 1) not in solid else 'n' if (x, y + 1) not in solid or (x + 1, y) not in solid else 'm'
            part.putpixel((x, y), PAL[c] + (255,))
        parts.append(outline(part))
    img = Image.new('RGBA', (sum(p.width for p in parts), 17))
    x = 0
    for p in parts:
        img.alpha_composite(p, (x, 0))
        x += p.width
    return img


def panel(board, w=156, inside=90):
    """A tabuleta dos pontos, mais larga e mais alta. Os veios da madeira são espalhados de novo."""
    def wide(top, bottom):
        strip = board.crop((0, top, 64, bottom))
        out = Image.new('RGBA', (w, bottom - top))
        for x in range(28, w - 28):
            out.paste(strip.crop((32, 0, 33, bottom - top)), (x, 0))
        out.paste(strip.crop((0, 0, 28, bottom - top)), (0, 0))
        out.paste(strip.crop((36, 0, 64, bottom - top)), (w - 28, 0))
        return out

    img = Image.new('RGBA', (w, 14 + inside))
    img.paste(wide(5, 12), (0, 0))
    img.paste(wide(36, 43), (0, 7 + inside))
    corner, middle, base = wide(12, 18), wide(24, 25), wide(30, 36)
    for y in range(6, inside - 6):
        img.paste(middle, (0, 7 + y))
    img.paste(corner, (0, 7))
    img.paste(base, (0, 1 + inside))
    for x, y, n, c in ((34, 2, 9, 'd'), (61, 4, 12, 'b'), (92, 2, 14, 'd'), (112, 5, 8, 'c'), (47, 1, 7, 'b'),
                       (38, 3, 11, 'd'), (70, 5, 10, 'b'), (101, 1, 12, 'c'), (84, 3, 8, 'd')):
        for i in range(n):
            img.putpixel((x + i, y), PAL[c] + (255,))
            img.putpixel((w - 1 - x - i, 7 + inside + y), PAL[c] + (255,))
    # Encaixe da medalha, cavado no quadro
    for y in range(34, 76):
        for x in range(13, 47):
            edge = x in (13, 46) or y in (34, 75)
            if edge and (x in (13, 46)) and (y in (34, 75)):
                continue
            img.putpixel((x, y), INK if edge else NAVY)
    for y in range(35, 75):
        img.putpixel((47, y), (25, 94, 79, 255))
    for x in range(14, 46):
        img.putpixel((x, 76), (25, 94, 79, 255))
    # Riscos que separam as linhas
    for y in (55, 74):
        for x in range(56, 144, 3):
            img.putpixel((x, y), NAVY)
            img.putpixel((x + 1, y), NAVY)
    return img


J = ['..aaaa', '..bbbb', '..ddcc', '....cc', '....cc', '....cc', '....cc', 'a...cc', 'bcaacc', 'dccccd', '.dddd.']
G = ['.aaaaa', 'abbbbb', 'bcddcc', 'cc..cc', 'cc..cc', 'cc..cc', 'ccaacc', 'dccccc', '.dddcc', 'aaaacc', 'cccccd', 'ddddd.']


def play_button(buy, buy_text):
    img = buy.crop((0, 22, 90, 48))
    tones = {'a': PAL['l'], 'b': PAL['1'], 'c': PAL['2'], 'd': PAL['n']}

    def letter(rows):
        out = Image.new('RGBA', (6, 14))
        for y, row in enumerate(rows):
            for x, c in enumerate(row):
                if c != '.':
                    out.putpixel((x, y), tones[c] + (255,))
        return out

    cut = lambda x, w: buy_text.crop((8 + x, 24 + 5, 8 + x + w, 24 + 19))
    g = Image.new('RGBA', (6, 14))
    g.paste(letter(G).crop((0, 0, 6, 12)), (0, 2))
    letters = [letter(J), cut(13, 6), g, cut(48, 6), cut(56, 5)]
    x = (90 - sum(i.width + 2 for i in letters) + 2) // 2
    for i in letters:
        img.alpha_composite(i, (x, 7))
        x += i.width + 2
    return img


HOUSE = [
    '......11......',
    '.....1221.....',
    '....122221....',
    '...12222221...',
    '..1222222221..',
    '.122222222221.',
    'nn2222222222nn',
    '..22222lll22..',
    '..22222lnl22..',
    '..22222lnl22..',
    '..nnnnnnnnnn..',
]


def home_button(blank):
    img = blank.copy()
    house = ascii_art(HOUSE)
    img.alpha_composite(house, (7, 7))
    return img


def star():
    return outline(ascii_art(['..y..', '..y..', 'yygyy', '.ygy.', '.g.g.']))


def empty_medal():
    """A silhueta, no encaixe, de quem ainda não ganhou nenhuma."""
    img = all_art()['medal'][0]
    for y in range(img.height):
        for x in range(img.width):
            if img.getpixel((x, y))[3]:
                img.putpixel((x, y), (17, 62, 74, 255))
    return img


def end_screen(frames, blank):
    return {
        'end_panel': [panel(frames('board_points')[12])],
        'end_title': [title('Quac!')],
        'label_points': [label('Pontos')],
        'label_record': [label('Recorde')],
        'label_coins': [label('Moedas')],
        'button_again': [play_button(frames('button_buy')[0], frames('button_buy_text')[1])],
        'button_home': [home_button(blank)],
        'star': [star()],
        'medal_empty': [empty_medal()],
    }
