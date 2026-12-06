"""Gera e confere o manifesto dos ativos essenciais (SHA256, tamanho e dimensões).

Uso (somente leitura do manifesto; nada é publicado ou alterado):
  python -I ativos/verificar.py            # confere os ativos presentes contra ativos/manifest.json
  python -I ativos/verificar.py --gerar    # regenera o manifesto a partir dos ativos presentes

Os ativos não são versionados. O manifesto (sem imagens) permite provar que uma restauração
ficou idêntica ao original.
"""
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parents[1]
MANIFESTO = RAIZ / 'ativos' / 'manifest.json'

# (caminho relativo, papel, versionado no git?)
ESSENCIAIS = []
for n in range(1, 16):
    pasta = f'app/pacotes/imagens/I{n:03d}'
    ESSENCIAIS.append((f'{pasta}/art_raw.png', 'original aprovado (base do personagem; BASE_NEX)', False))
    ESSENCIAIS.append((f'{pasta}/art.jpg', 'original aprovado (referência em gerar-stories.mjs)', False))
for g in ['MODELO-G1-R01-A-bom-dia.png', 'MODELO-G2-R05-A-hora-da-pausa.png',
          'MODELO-G3-R09-A-fim-de-tarde.png', 'MODELO-G4-R13-A-dicas.png']:
    ESSENCIAIS.append((f'NEX/01-modelos-artes/{g}', 'modelo aprovado 03/12/2026', True))


def sha256(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for bloco in iter(lambda: f.read(1 << 20), b''):
            h.update(bloco)
    return h.hexdigest()


def registro(rel, papel, versionado):
    p = RAIZ / rel
    if not p.exists():
        return {'caminho': rel, 'papel': papel, 'presente': False}
    item = {'caminho': rel, 'papel': papel, 'presente': True, 'versionado_no_git': versionado,
            'bytes': p.stat().st_size, 'sha256': sha256(p)}
    if p.suffix.lower() in ('.png', '.jpg'):
        with Image.open(p) as im:
            item['dimensoes'] = list(im.size)
    return item


def gerar():
    itens = [registro(*e) for e in ESSENCIAIS]
    dados = {'gerado_em': datetime.now().isoformat(timespec='seconds'),
             'observacao': 'Hashes dos ativos essenciais. As imagens não estão no repositório.',
             'ativos': itens}
    MANIFESTO.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding='utf-8')
    return dados


def verificar():
    manifesto = json.loads(MANIFESTO.read_text(encoding='utf-8'))
    resultado = {'ok': [], 'divergente': [], 'ausente': []}
    for a in manifesto['ativos']:
        p = RAIZ / a['caminho']
        if not p.exists():
            resultado['ausente'].append(a['caminho'])
        elif sha256(p) != a['sha256']:
            resultado['divergente'].append(a['caminho'])
        else:
            resultado['ok'].append(a['caminho'])
    return resultado


if __name__ == '__main__':
    if '--gerar' in sys.argv:
        d = gerar()
        print(f"manifesto gerado: {len(d['ativos'])} entradas, {sum(1 for a in d['ativos'] if a['presente'])} presentes")
    else:
        r = verificar()
        print(f"ok={len(r['ok'])} divergente={len(r['divergente'])} ausente={len(r['ausente'])}")
        for k in ('divergente', 'ausente'):
            for c in r[k]:
                print(f'  {k}: {c}')
        sys.exit(1 if r['divergente'] or r['ausente'] else 0)
