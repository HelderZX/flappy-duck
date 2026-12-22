"""Faz a pasta que vai para o site a partir do jogo que o GameMaker exporta para browser.

    powershell -File tools\\compilar.ps1 browser
    python tools/pagina.py [pasta de destino, por omissão web]

A página que o GameMaker escreve fica com o nome do jogo, o ícone, a ficha de instalação e as regras
de estilo que fazem o jogo ocupar o ecrã todo. O resto da pasta é substituído.
"""
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MADE = ROOT / 'build/html5'
EXTRA = [ROOT / 'pagina/manifest.webmanifest', ROOT / 'pagina/privacidade.html',
         ROOT / 'referencia/icon-192.png', ROOT / 'referencia/icon-512.png']

HEAD = """        <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover, user-scalable=no" />
        <meta name="theme-color" content="#0a2638" />
        <meta name="description" content="Bate as asas, passa entre os troncos e apanha moedas para comprar patos novos." />
        <link rel="icon" href="icon-192.png" />
        <link rel="apple-touch-icon" href="icon-192.png" />
        <link rel="manifest" href="manifest.webmanifest" />
"""

# O jogo desenha em pixels do ecrã; a página mostra-o sempre do tamanho da janela
STYLE = """            html, body { height: 100%; overflow: hidden; background: #131313; overscroll-behavior: none; }
            canvas { position: fixed; left: 0; top: 0; width: 100% !important; height: 100% !important;
                user-select: none; -webkit-user-select: none; -webkit-touch-callout: none;
                -webkit-tap-highlight-color: transparent; }
"""


def build(out):
    page = (MADE / 'index.html').read_text(encoding='utf-8')
    page = page.replace('<html lang="en">', '<html lang="pt">')
    page, n = re.subn(r' *<meta name ?="viewport"[^>]*/>\n', HEAD, page)
    page, m = re.subn(r'( *)/\* Custom Runner Styles \*/', STYLE + r'\1/* Custom Runner Styles */', page)
    assert n == 1 and m == 1, 'a página exportada mudou de formato'
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(MADE / 'html5game', out / 'html5game', ignore=shutil.ignore_patterns('teste_*'))
    (out / 'index.html').write_text(page, encoding='utf-8')
    for path in EXTRA:
        shutil.copy(path, out / path.name)
    size = sum(f.stat().st_size for f in out.rglob('*') if f.is_file())
    print(f'{out}: {sum(1 for f in out.rglob("*") if f.is_file())} ficheiros, {size // 1024} KB')


if __name__ == '__main__':
    build(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / 'web')
