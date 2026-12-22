"""Letreiros pequenos: o preço na loja, o nome do que se apanha e as moedas ganhas."""
from PIL import Image

from buttons import FAT
from end_screen import GREEN, NAVY, title
from new_art import INK, PAL, ascii_art, outline

SHADE, DARK = PAL['m'] + (255,), PAL['n'] + (255,)


def price_tag(tab, coin, digits):
    """A aba de madeira do preço, com o quadro verde do saldo; algarismos, × e moeda centrados como um só."""
    img = Image.new('RGBA', (90, 28))
    img.paste(tab.crop((0, 0, 90, 21)), (0, 0))
    for y in range(21, 28):
        img.paste(tab.crop((0, 15, 90, 16)), (0, y))
    for x in range(90):
        for y in range(28):
            c = img.getpixel((x, y))
            if c in (SHADE, DARK):
                img.putpixel((x, y), NAVY if c == DARK or y == 5 else GREEN)
    img.alpha_composite(coin.crop((47, 8, 68, 19)), (45 - (digits * 8 + 21) // 2 + digits * 8, 8))
    return img


def night(img):
    """De noite o contorno preto some-se; a lua desenha-o a azul claro."""
    out = img.copy()
    for x in range(img.width):
        for y in range(img.height):
            near = [(x + i, y + j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            if img.getpixel((x, y)) == INK and any(
                    0 <= i < img.width and 0 <= j < img.height and not img.getpixel((i, j))[3] for i, j in near):
                out.putpixel((x, y), DARK)
    return out


def double(feather, two, times):
    """A pena traz escrito o que faz."""
    img = Image.new('RGBA', (27, 22))
    img.alpha_composite(feather)
    img.alpha_composite(times, (13, 14))
    img.alpha_composite(two, (20, 11))
    return img


def signs(frames, art):
    tab, coin = frames('button_buy')[0], frames('button_buy_text')[1]
    name = lambda word: [title(word, FAT)]
    return {
        'price_tag': [price_tag(tab, coin, n) for n in (1, 2, 3)],
        'crow_night': [night(f) for f in art['crow']],
        'feather': [double(art['feather'][0], frames('numbers2')[2], coin.crop((47, 10, 54, 17)))],
        'plus': [outline(ascii_art(['..l..', '..l..', 'lllll', '..m..', '..m..']))],
        'name_bubble_small': name('Escudo'),
        'name_magnet': name('Íman'),
        'name_hourglass': name('Devagar'),
        'name_feather': name('Moedas x2'),
    }
