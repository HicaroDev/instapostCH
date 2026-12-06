window.MiraHistoria = {
    titulo: 'O Mapa Que Revela Caminhos',
    voz: { nome: 'pt-BR-ThalitaMultilingualNeural', rate: '-12%', pitch: '-4Hz' },
    musica: 'assets/musica/quiet-storybook-night.mp3',
    volumeMusica: 0.28,

    atores: {
        ganso: { arquivo: 'ganso.svg', altura: 150, olha: 'direita' },
        arvore: { arquivo: 'arvore.svg', altura: 300 },
        taboa: { arquivo: 'taboa.svg', altura: 170 }
    },

    lugares: {
        lago: {
            cenario: 'lago',
            decoracao: [
                { ator: 'arvore', em: 'fundo.esquerda', plano: 'fundo' },
                { ator: 'taboa', em: 'chao.direita', plano: 'frente' }
            ]
        }
    },

    cenas: [
        {
            id: 'capa', capa: true, lugar: 'lago', dur: 1.2,
            ambiente: { ceu: 'amanhecer', dur: 0.01 },
            acoes: [{ acao: 'mostrar', ator: 'ganso', em: 'chao.centro', dur: 0.01 }]
        },
        {
            id: 'observar', lugar: 'lago', dur: 5.5,
            ambiente: { ceu: 'amanhecer', nuvens: 0.2, ondas: 0.25, dur: 0.01 },
            camera: { plano: 'medio', alvo: 'ganso', movimento: 'aproximar', de: 0, ate: 4 },
            acoes: [
                { acao: 'mostrar', ator: 'ganso', em: 'agua.centro', modo: 'boiar', dur: 0.01 },
                { acao: 'balancar', ator: 'ganso', forca: 0.15, de: 0.6, ate: 3.5 }
            ],
            legendas: ['Todo caminho começa com um olhar atento.']
        },
        {
            id: 'revelar', lugar: 'lago', corte: 'dissolve', dur: 6.5,
            ambiente: { ceu: 'tarde', ondas: 0.4, quente: 0.2, dur: 1.2 },
            camera: { plano: 'aberto', alvo: 'centro', movimento: 'acompanhar', de: 0, ate: 5 },
            acoes: [
                { acao: 'mover', ator: 'ganso', para: 'agua.direita', modo: 'nadar', de: 0.5, ate: 4.8 },
                { acao: 'balancar', ator: 'ganso', forca: 0.12, de: 5, ate: 6 }
            ],
            legendas: ['Quando a direção aparece, avançar fica possível.']
        },
        {
            id: 'fim', fim: true, lugar: 'lago', dur: 4.5,
            ambiente: { ceu: 'porDoSol', ondas: 0.15, quente: 0.45, dur: 1.2 },
            camera: { plano: 'close', alvo: 'ganso', movimento: 'aproximar', de: 0, ate: 3 },
            acoes: [{ acao: 'mostrar', ator: 'ganso', em: 'agua.direita', modo: 'boiar', dur: 0.01 }],
            legendas: ['O próximo passo já está diante de você.']
        }
    ]
};
