# Direção para vídeos guiados pela fala

Use quando o vídeo ensina, compara ou vende explicando. Em um anúncio de dez segundos, escolha uma única mudança que valha a pena ver. Não compacte uma aula inteira.

## Do argumento à imagem

Escreva em uma linha o que o espectador deve conseguir explicar sem repetir o slogan. Para cada trecho importante, complete o mapa antes da animação.

| Tempo na voz | O que muda | O que permanece visível | Ação e consequência | Som e leitura |
| --- | --- | --- | --- | --- |
| 0–2 s | A compra cabe na mochila? | Costura do zíper | A câmera sai do detalhe e revela a abertura estreita | Atrito curto, pergunta inteira visível |
| 2–5 s | O fone dobra | Pivô da haste | A concha gira **no eixo**. A largura diminui | Clique ao travar, destaque em “dobra” |
| 5–8 s | Agora cabe | Mesma mochila e escala | O fone entra. O zíper fecha sem atravessar o produto | Zíper termina antes da marca |
| 8–10 s | Identificar o produto | Cor da costura | Produto e nome legíveis. Retorne ao detalhe apenas se sobrar tempo | Deixe a locução terminar |

Exemplo ilustrativo. Confira a articulação e as dimensões reais antes de afirmar que algo cabe. Aplique o teste do verbo. Se substituir o produto por outro objeto girando não mudar a explicação, falta demonstrar o mecanismo.

## Duas propostas de abertura

Produza duas provas econômicas de 2–4 segundos quando houver duas leituras plausíveis, usando a mesma fala e duração sempre que possível.

- **Detalhe intrigante** — mostre uma parte em ação que só faz sentido ao recuar. A revelação deve responder ao primeiro quadro.
- **Contraste verificável** — mostre o problema em ação e a primeira pista da solução. Uma comparação deve manter câmera, unidade e escala.

Veja primeiro sem som. Identifique a pergunta, o primeiro instante em que se reconhece o assunto e o ponto em que se entende a diferença. Ouça depois. Descarte a proposta que entrega a resposta cedo demais, depende de letras ilegíveis ou promete algo que a demonstração não comprova. Registre a decisão em uma frase. Só um experimento com audiência mede retenção.

## Leitura e movimento

- Faça um teste de substituição. Troque mentalmente “alugar” por “comprar” mantendo o preço. Se o significado muda, dê hierarquia ao verbo. Mantenha o preço na mesma posição enquanto o verbo troca. Preserve qualificadores, unidades, condições e negações.
- Separe legenda integral para acessibilidade de palavras de destaque. A primeira acompanha blocos de fala. A segunda conduz o olhar. Evite duas versões da mesma frase competindo no mesmo ponto.
- Planeje três estados para cada transição ambiciosa. Exemplo: o ponto de uma letra vira o centro de uma roda, o aro ganha profundidade, a câmera recua e revela a bicicleta se movendo. Preserve o centro durante a troca e mantenha a rotação coerente. Confira se o texto já foi lido antes de deformá-lo.
- Para mostrar ganho de tempo, represente as mesmas ações em sequência e em paralelo sobre o mesmo eixo temporal. Para mostrar qualidade de material, use luz rasante e foco que percorre a superfície. Se a fala explica desfoque, mantenha o ponto comparado visível enquanto o foco muda.
- Quando a pergunta mudar, sinalize a virada com espaço, contraste ou alteração sonora. Volte ao objeto anterior para mostrar o resultado. Se a paleta da marca já orienta, não imponha alternância de preto e branco.
- Em vídeos longos, responda à primeira dúvida antes de abrir a próxima. Explore a pergunta que nasce da resposta, como custo após demonstração ou limite após comparação. Teste uma pausa real antes da revelação e retire uma camada musical quando a frase precisar de intimidade. Evite efeitos repetidos por palavra.

## Final e repetição

Mostre o gesto solicitado e o que acontece depois, se isso puder ser demonstrado com honestidade. Use uma interface ilustrativa quando necessário. Não prometa automação, resposta por mensagem ou entrega sem confirmação.

Escolha o fechamento pelo destino. Na reprodução contínua, uma forma do fim pode reconstruir o início. Num anúncio com oferta, preserve a leitura do preço e da próxima ação mesmo que isso descarte a volta. Evite repetir a primeira sílaba ou criar um salto de volume. Uma semelhança de formas não garante uma emenda suave.

## Ensaio local

Na pasta da skill, use dois arquivos renderizados ou apenas um para inspecionar a volta.

```sh
python scripts/ensaio.py ideia-a.mp4 ideia-b.mp4 --janela 3 --saida prova-01
```

Use uma pasta nova. O script requer FFmpeg e FFprobe. Em aberturas.jpg, A fica acima e B abaixo, com seis instantes equivalentes. Os tempos aproximados ficam em ensaio.json. Em cada arquivo de emenda, o último segundo vem antes do primeiro, sem fusão. Para janelas menores que dois segundos, cada lado usa metade da janela. As provas são reduzidas e recodificadas. Verifique detalhes finos e sincronia no MP4 de entrega com revisar.py e Watch.

Nunca distribua um ensaio com imagens de referência de terceiros junto com os arquivos públicos da skill.
