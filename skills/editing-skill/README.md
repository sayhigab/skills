# editing-skill

Uma frase basta para começar. A skill monta o roteiro, anima o produto e revisa o vídeo exportado. Se uma frase some rápido demais ou a música cobre a voz, ela ajusta a edição e confere a nova versão.

**[Baixar para Claude ou Codex](https://github.com/sayhigab/skills/raw/main/dist/editing-skill.skill)** · **[Baixar para ChatGPT](https://github.com/sayhigab/skills/raw/main/dist/editing-skill-chatgpt.zip)** · [Como instalar](../../README.md#instalar)

## Veja em seis segundos

> Faça um anúncio vertical de seis segundos para o Pulso, um metrônomo a 120 BPM. Use o som das batidas, sem locução.

[![Três cenas do Pulso com o ponteiro em movimento](../../exemplos/editing-skill/capa.jpg)](https://github.com/sayhigab/skills/raw/main/exemplos/editing-skill/pulso.mp4)

[Baixar o exemplo com som · MP4](https://github.com/sayhigab/skills/raw/main/exemplos/editing-skill/pulso.mp4)

| Tempo | O que acontece |
| --- | --- |
| 0–2 s | “Fora do tempo?” convida quem toca a acompanhar a batida. |
| 2–4 s | O ponteiro marca duas batidas por segundo. O texto revela os 120 BPM. |
| 4–6 s | A marca aparece com o convite “Toque junto.” O ritmo continua até o fim. |

Pulso é um produto fictício. Nesta demonstração compacta de 540 × 960, a revisão incluiu as três cenas selecionadas pelo Watch, as sequências de quadros do MP4 e a escuta das doze batidas.

## Referência de direção criativa

[Estudo aprovado Google Lens, 10 s](references/google-lens.md): como transformar um pedido aberto em uma história que mostra uma função do produto, com volume, cor, transições, legibilidade e som a serviço da narrativa. O estudo documenta o que funcionou e o que foi corrigido sem distribuir o vídeo ou materiais de terceiros.

## O que a edição leva em conta

- **Referências e estilo** — registra decisões do projeto e trechos reprovados para orientar a versão seguinte.
- **Pessoas em cena** — orienta cortes de fala, reenquadramento, revisão de máscaras e legendas com tempos editáveis.
- **Som** — gera quatro efeitos em WAV com Python, sem baixar bibliotecas. A [receita de montagem](references/montagem.md) mostra como marcar o instante de cada som.
- **Continuidade** — gera sequências ampliadas dos cortes escolhidos e indica onde investigar tela preta, pausas visuais e silêncio.

## Experimente

- “Faça um vídeo de 10 segundos para este fone. Mostre como ele dobra e cabe no bolso.”
- “Crie um Reel de 15 segundos para a minha cafeteria. Use as fotos anexas e o som do café sendo passado.”
- “Divulgue o Mercado X em 30 segundos. Mostre uma ideia de jantar com três ingredientes.”

Por padrão, a skill trabalha em português brasileiro e formato vertical 9:16. Sem duração indicada, usa 30 segundos. Se tiver fotos, logotipo ou uma oferta confirmada, envie junto com o pedido.

## Compare duas aberturas

Para explicar por que um fone dobrável cabe na mochila, experimente começar pelo pivô da haste ou pela dificuldade de fechar o zíper. Mantenha a fala igual nas duas provas e veja em qual delas se entende mais cedo o que está em jogo.

```sh
python skills/editing-skill/scripts/ensaio.py ideia-a.mp4 ideia-b.mp4 --saida prova-01
```

Abra **aberturas.jpg** para comparar seis instantes dos três primeiros segundos. Ouça os MP4 de emenda, que juntam o fim ao começo. Com uma única versão, passe só um arquivo. Use uma pasta de saída nova.

[Como ligar a fala ao movimento e escolher o fechamento](references/narrativa.md)

## Para produzir e revisar

O fluxo completo usa um agente com acesso a arquivos e execução local. A ferramenta de animação depende da cena. Sculta, Three.js e HyperFrames são opções. A revisão usa Python 3.11+, FFmpeg, FFprobe e a [CLI do Watch](https://pypi.org/project/watch-skill/). Esses programas são instalados separadamente. Rode `watch-skill doctor --json` para conferir o ambiente.

Para testar a revisão a partir da raiz deste repositório, copie o MP4 para uma pasta de trabalho ou use o exemplo diretamente.

```sh
python skills/editing-skill/scripts/revisar.py exemplos/editing-skill/pulso.mp4 --segundos 6 --sem-fala --corte 2 --corte 4
```

No exemplo, os cortes mudam de cor aos 2 e 4 segundos. Os silêncios entre batidas são intencionais. O script cria uma pasta nova ao lado do vídeo a cada execução, com o hash no nome e um identificador único, preservando as evidências anteriores. Abra o caminho retornado no campo pasta do JSON. Falhas de extração ou do Watch permanecem visíveis em alertas; a saída 1 indica revisão técnica incompleta. A avaliação exige examinar os quadros e ouvir o áudio. Em ambientes sem acesso às ferramentas, inclusive GPTs personalizados, a entrega indica o que foi possível executar e quais verificações ficaram pendentes.

[Direção e roteiro](references/direcao.md) · [Produção e revisão](references/producao.md) · [Voltar ao catálogo](../../README.md)

### Teste da referência aprovada (opcional)

Se você possui o MP4 exato do estudo Google Lens, pode conferir a integridade da mídia e as métricas publicadas sem compartilhar o vídeo:

```sh
python ferramentas/testar_edicao.py --referencia-lens "/caminho/Google-Lens-10s.mp4"
```

O teste exige Watch, FFmpeg e FFprobe no ambiente. Ele verifica os pacotes numa pasta vazia e o arquivo pelo hash; mede duração, dimensões, taxa de quadros, níveis de áudio e quatro pontos críticos. Não mede criatividade, não comprova o resultado de outra geração e não envia a mídia ao GitHub.
