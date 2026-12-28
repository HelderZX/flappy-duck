"""Descarrega as gravações de que tools/musica.py precisa. Não estão no repositório, por serem grandes.

    python tools/instrumentos.py

Ficam em ../flappy-duck-instrumentos (ou na pasta da variável FD_INSTRUMENTOS). Têm licença CC0 1.0 (domínio
público: uso comercial permitido, sem obrigação de crédito) e vêm todas da VS Chamber Orchestra: Community Edition,
de Sam Gossner e Simon Dalzell (https://github.com/sgossner/VSCO-2-CE): marimba, harpa, violas e contrabaixo
beliscados, congas, madeiras e maracas.
"""
import json
import re
import urllib.parse
import urllib.request

from gravados import BASE

VSCO = 'https://raw.githubusercontent.com/sgossner/VSCO-2-CE/master/'
TREE = 'https://api.github.com/repos/sgossner/VSCO-2-CE/git/trees/master?recursive=1'
WANTED = [r'^Percussion/Marimba/', r'^Strings/Harp/', r'^Strings/Viola Section/pizz/', r'^Strings/Solo Contrabass/Pizz/',
          r"^VSCO 1 Percussion/varWood/wood_click", r"^VSCO 1 Percussion/varWood/Camo's Shaker/",
          r'^VSCO 1 Percussion/drums/other/Bongos/', r'^VSCO 1 Percussion/drums/other/ethnic/congo/', r'^Percussion/LogDrum[^/]*$']


def fetch(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=120).read()


def main():
    got = 0
    for entry in json.loads(fetch(TREE))['tree']:
        path = entry['path']
        if entry['type'] != 'blob' or not path.lower().endswith('.wav') or not any(re.search(w, path) for w in WANTED):
            continue
        to = BASE / path
        if not to.exists() or to.stat().st_size != entry['size']:
            to.parent.mkdir(parents=True, exist_ok=True)
            to.write_bytes(fetch(VSCO + urllib.parse.quote(path)))
            got += 1
    (BASE / 'LICENSE-VSCO.txt').write_bytes(fetch(VSCO + 'LICENSE'))
    print(f'{got} gravações descarregadas para {BASE}')


if __name__ == '__main__':
    main()
