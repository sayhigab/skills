# Montagem guiada pelo material

## Antes de animar

Escolha um quadro que resolva a promessa do início. Produza uma prova curta da passagem mais difícil em resolução reduzida. Veja a silhueta em tela pequena e ouça o som que marca o gesto. Se o resultado depende de uma explicação do editor, refaça esse trecho antes de investir no restante.

Quando houver referência, use Watch e anote tempo, recurso observável, hipótese de função e adaptação ao novo tema. Compare também um trecho que o usuário rejeitou, se houver. Priorize o pedido atual. Guarde decisões apenas no projeto, com a origem de cada uma. Exemplo de registro em decisões.md:

| Trecho | Evidência | Decisão | Como conferir |
| --- | --- | --- | --- |
| 1,3 s | Texto azul some sobre as luzes na prévia | Esperar o fundo claro | Ver a entrada quadro a quadro sem som |
| Final | Cliente pediu mais tempo para ler o endereço | Abreviar a fala anterior | Ler o endereço em voz alta no tempo disponível |

Diferencie pedido explícito, hipótese e resultado do teste. Só marque como aprovado o que o usuário aprovou. Reaproveite preferências se forem pertinentes e não exponha gravações ou dados de outro projeto.

## Transições e acabamento

Para cada ligação importante, anote o último estado da cena A, o primeiro da B, o elemento que guia o olhar e o instante sonoro. Se não houver relação visual, prefira um corte simples motivado pela fala.

- **Produto** — um detalhe em primeiro plano recua até revelar o objeto inteiro. Preserve a perspectiva, a sombra e a posição do detalhe. Se o produto gira, confira a lateral e o verso. Verifique textura, reflexo e escala no ponto de maior aproximação. Recupere o foco antes de introduzir texto.
- **Demonstração** — um movimento iniciado na cena A termina na B. Por exemplo, a mão leva o café para a direita e o próximo plano recebe a xícara nessa direção. Compare velocidade e ponto de contato dos dois lados do corte.
- **Tipografia** — use uma palavra para conduzir a mudança. Congele a leitura por um instante depois da animação. Teste com a interface do canal sobre a prévia se houver um modelo disponível. Evite empilhar título, legenda e logotipo na mesma região.

## Quando há alguém falando

1. Transcreva com tempos e confira nomes, números, termos técnicos e negações ouvindo a gravação. Monte primeiro o sentido da fala. Preserve respiração, intenção e pausas que preparam uma resposta. Ouça o áudio com os cortes antes de cobri-los.
2. Marque olhos, boca, mãos e objeto no começo, meio e fim de cada movimento. No reenquadramento vertical, use posições-chave suaves. Se não couberem duas pessoas, alterne planos por fala ou preserve o quadro original em uma composição mais larga.
3. Se o fundo precisar sair, teste cabelo, óculos e dedos contra fundos claro e escuro durante o movimento. Corrija a máscara e a contaminação de cor. Se ela oscilar, mantenha o fundo original e reserve uma área livre para o grafismo.
4. Legende por blocos de sentido em até duas linhas quando possível. Evite separar artigo e substantivo ou valor e unidade. Ajuste as entradas à fala real. Entregue SRT editável quando houver legendas. Confira a última palavra, acentos, contraste e sobreposição com olhos, boca, mãos e controles da plataforma.
5. Faça o grafismo acompanhar o gesto sem encobrir o que está sendo demonstrado. Reveja boca e áudio juntos após os cortes e escute ruídos de ambiente que mudam bruscamente.

## Som com função

Comece pela voz e pelo som direto. Marque o instante em que um objeto toca a mesa, um botão trava ou uma transição muda de direção. Escolha poucos acentos. Um corte seco pode funcionar melhor em silêncio.

Para produção, priorize áudio autorizado ou gerador Sound quando disponível. O exemplo abaixo documenta o utilitário legado de efeitos para ambientes que solicitam explicitamente síntese local não musical; não o use para compor música ou substituir uma faixa protegida. Execute na pasta da skill:

```sh
python scripts/efeitos.py efeitos.wav --segundos 6 --evento 0:toque:-9 --evento 2:passagem:-10 --evento 2:impacto:-12 --evento 4:brilho:-14
```

Cada evento informa segundo, som e ganho em dB. Use ponto decimal. A passagem dura 420 ms e fica centrada na marca. Os outros sons começam nela. O programa recusa eventos cortados nas bordas e arquivos existentes. Gere uma nova versão com outro nome. A saída WAV mono a 48 kHz é uma faixa separada. Misture com voz e música, reduza conflitos durante sílabas e meça novamente o MP4.

Se pedirem uma música em tendência, verifique plataforma, região e data em fontes atuais. Diferencie popularidade de disponibilidade para uso comercial. Sem autorização para incorporar a faixa, ofereça uma trilha original no andamento desejado ou uma versão sem música com as entradas marcadas para a plataforma. Não invente tendências ou permissões.
