"""Faz a pasta que vai para o site: a página de entrada, de pagina/site, e em jogo/ o jogo que o GameMaker
exporta para browser.

    powershell -File tools\\compilar.ps1 browser
    python tools/pagina.py [pasta de destino, por omissão web]
    python tools/pagina.py entrada     só a página de entrada; o jogo que está em web/jogo fica como está

A página que o GameMaker escreve fica com o nome do jogo, o ícone, a ficha de instalação e as regras
de estilo que fazem o jogo ocupar o ecrã todo. O resto da pasta é substituído.
"""
import hashlib
import re
import json
from PIL import Image
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MADE = ROOT / 'build/html5'
SITE = ROOT / 'pagina/site'
EXTRA = [ROOT / 'pagina/manifest.webmanifest',
         ROOT / 'referencia/icon-192.png', ROOT / 'referencia/icon-512.png']
LOGO = sorted((ROOT / 'sprites/spr_logo').glob('*.png'))[0]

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
            /* Enquanto o jogo carrega: o logótipo e uma barra, por cima da barra do GameMaker */
            #espera { position: fixed; inset: 0; z-index: 10; display: flex; flex-direction: column; align-items: center;
                justify-content: center; gap: 28px; background: #0a2638; }
            #espera img { width: min(66vw, 420px, 60vh); image-rendering: pixelated; }
            /* O pato a bater as asas, com os quadros do próprio jogo */
            #espera div { width: WAIT_Wpx; height: WAIT_Hpx; background: url(espera.png) 0 0 / auto 100%; image-rendering: pixelated;
                animation: espera WAIT_Ts steps(WAIT_N) infinite; }
            @keyframes espera { to { background-position: -WAIT_ALLpx 0; } }
"""

WAIT = """        <div id="espera"><img src="logo.png" alt="Flappy Duck" /><div></div></div>
"""


def strip(folder, scale):
    """Os quadros de um desenho animado, lado a lado e ampliados: é o que mexe na página de espera."""
    data = json.loads(re.sub(r',(\s*[}\]])', r'\1', next(folder.glob('*.yy')).read_text(encoding='utf-8')))
    frames = [Image.open(folder / (f['name'] + '.png')).convert('RGBA') for f in data['frames']]
    w, h = frames[0].size
    out = Image.new('RGBA', (w * len(frames), h))
    for i, frame in enumerate(frames):
        out.paste(frame, (i * w, 0))
    return out.resize((out.width * scale, h * scale), Image.NEAREST), len(frames), w * scale, h * scale


def front(out):
    """A página de entrada. Substitui tudo menos o jogo."""
    out.mkdir(exist_ok=True)
    for old in out.iterdir():
        if old.name == 'jogo':
            continue
        shutil.rmtree(old) if old.is_dir() else old.unlink()
    shutil.copytree(SITE, out, dirs_exist_ok=True)


def build(out):
    moving, count, w, h = strip(ROOT / 'sprites/spr_duck01', 3)
    style = STYLE.replace('WAIT_W', str(w)).replace('WAIT_H', str(h)).replace('WAIT_ALL', str(w * count)).replace('WAIT_N', str(count)).replace('WAIT_T', str(round(count * 0.07, 2)))
    page = (MADE / 'index.html').read_text(encoding='utf-8')
    page = page.replace('<html lang="en">', '<html lang="pt">')
    page, n = re.subn(r' *<meta name ?="viewport"[^>]*/>\n', HEAD, page)
    page, m = re.subn(r'( *)/\* Custom Runner Styles \*/', style + r'\1/* Custom Runner Styles */', page)
    page, k = re.subn(r'(<body[^>]*>\n)', lambda found: found.group(1) + WAIT, page)
    assert n == 1 and m == 1 and k == 1, 'a página exportada mudou de formato'
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(MADE / 'html5game', out / 'html5game', ignore=shutil.ignore_patterns('teste_*'))
    # O browser guarda os ficheiros 10 minutos. O jogo já traz um número novo a cada exportação; o ficheiro
    # da extensão não, e um antigo com o jogo novo deixa-o parado. Por isso leva o resumo do conteúdo no nome.
    game = next(f for f in (out / 'html5game').glob('*.js') if not f.name.startswith('tph_'))
    code = game.read_text(encoding='utf-8')
    # O motor espera pelo passo seguinte com um temporizador, e o Chrome do telemóvel segura os temporizadores
    # uns 100 ms sempre que um dedo pousa: o jogo parava a cada toque. A espera passa a contar-se pelos
    # quadros do ecrã, que não são segurados, e o passo continua a 60 por segundo num ecrã mais rápido.
    code, waits = re.subn(r'if\((\w+)>4\)\{setTimeout\(function\(\)\{if\(window\.(\w+)\)\{window\.\2\((\w+)\)\}else\s*\{\}\},\1\)\}',
                          r'if(\1>4){var zzDue=Date.now()+\1;window.\2(function zzWait(t){if(Date.now()>=zzDue-3){\3(t)}else{window.\2(zzWait)}})}', code)
    assert waits == 1, 'o motor exportado mudou a forma de esperar pelo passo seguinte'
    # Ao criar um som a partir de dados, o motor tira 1 a cada amostra, o que só está certo para dados de 8 bits
    # sem sinal. Os nossos são de 16 bits com sinal: a onda ficava toda abaixo de zero e cortada a meio, com um
    # estalo no princípio e no fim de cada som. Com 16 bits não se tira nada.
    code, sounds = re.subn(r'(\[\w+\]=\(\w+\(\w+,\w+\)/(\w+)\))-1\.0', r'\1-(\2===32768?0:1.0)', code)
    assert sounds == 1, 'o motor exportado mudou a forma de criar sons a partir de dados'
    for script in sorted((out / 'html5game').glob('tph_*.js')):
        named = f'{script.stem}.{hashlib.md5(script.read_bytes()).hexdigest()[:10]}.js'
        assert code.count(f'"{script.name}"') == 1, 'o jogo exportado não carrega ' + script.name
        code = code.replace(f'"{script.name}"', f'"{named}"')
        script.rename(script.with_name(named))
    game.write_text(code, encoding='utf-8')
    # E a página pede o jogo pelo resumo do que ele é agora, não pelo número da exportação
    mark = hashlib.md5(code.encode('utf-8')).hexdigest()[:10]
    page, j = re.subn(r'\?cachebust=\d+', '?cachebust=' + mark, page)
    assert j == 1, 'a página exportada mudou de formato'
    (out / 'index.html').write_text(page, encoding='utf-8')
    for path in EXTRA:
        shutil.copy(path, out / path.name)
    shutil.copy(LOGO, out / 'logo.png')
    moving.save(out / 'espera.png')
    size = sum(f.stat().st_size for f in out.rglob('*') if f.is_file())
    print(f'{out}: {sum(1 for f in out.rglob("*") if f.is_file())} ficheiros, {size // 1024} KB')


if __name__ == '__main__':
    if sys.argv[1:] == ['entrada']:
        front(ROOT / 'web')
    else:
        site = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / 'web'
        site.mkdir(parents=True, exist_ok=True)
        build(site / 'jogo')
        front(site)
