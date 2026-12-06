"""Benchmark visual da Missão 003 (Cloudflare FLUX.2 klein 4B), com teto de US$ 2 controlado pelo adaptador.

Cada operação é uma chamada real, registrada em memoria/nex/custos_visuais.jsonl.
Uso: python -I app/agencia/benchmark_visual_003.py <pasta_de_saida>
"""
import json
import sys
from pathlib import Path

import fornecedor_visual as fv

RAIZ = Path(__file__).resolve().parents[2]
RAW = RAIZ / 'app' / 'pacotes' / 'imagens'

OPERACOES = [
    {'rotulo': 'outpainting_I006_9x16', 'finalidade': 'outpainting',
     'refs': [RAW / 'I006' / 'art_raw.png'], 'w': 1080, 'h': 1920,
     'prompt': 'Vertical 9:16 cinematic scene. Keep the small white robot standing on the rooftop at left, '
               'keep the sunrise and the construction tower at right. Extend the sky smoothly at the top and the '
               'dark rooftop city at the bottom with no visible seams, no text.'},
    {'rotulo': 'pose_nova_I001', 'finalidade': 'novas_poses_consistencia', 'refs': [RAW / 'I001' / 'art_raw.png'],
     'w': 768, 'h': 1344,
     'prompt': 'The same small white robot with a round orange-ringed eye and teal glowing face, waving one arm '
               'with a friendly gesture, soft studio light, dark navy background, no text.'},
    {'rotulo': 'pose_nova_I010', 'finalidade': 'novas_poses_consistencia', 'refs': [RAW / 'I010' / 'art_raw.png'],
     'w': 768, 'h': 1344,
     'prompt': 'The same small white robot with a round orange-ringed eye, looking up at a glowing tablet, '
               'three-quarter view, dark navy background, no text.'},
    {'rotulo': 'ambiente_original_sem_personagem', 'finalidade': 'criacao_de_ambiente', 'refs': [],
     'w': 1080, 'h': 1920,
     'prompt': 'Empty modern rooftop garden at sunrise above a quiet city, soft blue and warm orange light, '
               'a single glass wall reflecting the dawn, cinematic, no people, no robots, no text.'},
    {'rotulo': 'cena_reel_A_quadro1', 'finalidade': 'consistencia_entre_cenas', 'refs': [RAW / 'I006' / 'art_raw.png'],
     'w': 768, 'h': 1344,
     'prompt': 'Cinematic vertical frame: the small white robot on a rooftop at dawn, looking at the horizon, '
               'warm light from the left, dark navy tones, no text.'},
    {'rotulo': 'cena_reel_A_quadro2', 'finalidade': 'consistencia_entre_cenas', 'refs': [RAW / 'I006' / 'art_raw.png'],
     'w': 768, 'h': 1344,
     'prompt': 'Cinematic vertical frame: the same small white robot on the same rooftop, now turning toward the '
               'camera, the sun higher, same palette, no text.'},
]


def main(saida):
    saida = Path(saida)
    saida.mkdir(parents=True, exist_ok=True)
    resultados = []
    for op in OPERACOES:
        if not all(r.exists() for r in op['refs']):
            resultados.append({'rotulo': op['rotulo'], 'status': 'ativo_ausente'})
            continue
        r = fv.gerar_cloudflare(op['prompt'], op['refs'], op['w'], op['h'], saida / f"{op['rotulo']}.png",
                                op['rotulo'])
        resultados.append({'rotulo': op['rotulo'], 'finalidade': op['finalidade'], **r})
        print(json.dumps({'rotulo': op['rotulo'], 'status': r['status']}, ensure_ascii=False), flush=True)
    (saida / 'resultado.json').write_text(json.dumps(resultados, ensure_ascii=False, indent=2), encoding='utf-8')
    return resultados


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('uso: python -I app/agencia/benchmark_visual_003.py <pasta_de_saida>')
    main(sys.argv[1])
