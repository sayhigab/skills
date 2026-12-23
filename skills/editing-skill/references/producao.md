# Produção e controle

## Ferramentas

Leia as skills instaladas das ferramentas escolhidas e confira o ambiente antes de depender dele. Trabalhe em diretório próprio. Preserve fontes e não envie material privado a serviços externos sem autorização. Em Windows, FFmpeg e FFprobe podem estar em ~/.watch-skill/bin e o CLI do Sculta em %LOCALAPPDATA%/Sculta/node_modules/.bin. Não altere outros projetos para usar as ferramentas.

**Sculta** modela sólidos. Planeje peças, unidades, espessura, pivôs e materiais. No MCP, use eval com strict e scene verdadeiros na exportação, inspect e prévia em ângulos diferentes. Se a raiz do MCP não for a do projeto, use localmente `sculta eval --strict --scene --out produto.glb --render teste.png produto.sculta`. Sem scene só a última peça pode sair. Verifique WT, NM, dimensões e o GLB importado. Confira o eixo vertical, texturas, normais e sombras no renderizador final. Uma foto inclinada não substitui uma malha 3D. Prefira imagens reais quando a fidelidade de um produto específico assim exigir.

**HyperFrames** organiza HTML e tempo. Trabalhe com recursos locais e aguarde fontes e malhas. Registre timeline pausada pelo id da composição. Calcule a cena 3D no evento hf-seek usando detail.time. Confira também ao saltar no tempo. Rode check e snapshot, veja amostras de entradas, ápices e saídas e só então renderize. Se usar outra implementação, mantenha função do tempo reproduzível e exporte pelo FFmpeg. Compare prévia e MP4.

**Áudio**. Dê preferência à voz autorizada já disponível. Não salve uma voz nova sem permissão. Selecione a fala pela pronúncia, constância de timbre, ritmo e última sílaba. Monte as imagens pelas palavras reais, não pelos tempos do roteiro. Escute música e sons isoladamente e no conjunto. A referência mede aproximadamente −16 LUFS e −1,6 dBTP. Use isso como ponto inicial, com folga para AAC. Não fixe volume de trilha por receita. Teste em mono e a volume baixo.

## Revisão obrigatória por versão

Teste o ambiente com `python --version`, `ffmpeg -version`, `ffprobe -version` e `watch-skill doctor --json`. No macOS ou Linux, use `python3` se necessário. Em um ambiente incompleto, preserve as etapas possíveis e identifique a pendência. Não instale serviços pagos ou envie fontes privadas para contornar a ausência de uma ferramenta.

Para cada ligação crítica, repita `--corte 1.3 --corte 4.75` com os tempos reais em segundos. Examine as grades de até 15 amostras a 30 Hz começando 0,25 s antes de cada marca, limitadas pelo início e fim do vídeo. Espaços vazios na última grade podem ser preenchimento. Em material a 60 fps, aprofunde quadro a quadro se houver salto. Confira posição, escala, luz, texto e a relação entre gesto e som.

Em `estado.json`, confira `alertas`, `inspecionar`, `lufs` e `pico_dbtp`. Um campo de áudio nulo indica ausência de medição finita. Os eventos mostram o início do trecho. Consulte decodificacao.txt para sua extensão. Classifique cada grupo como intencional, defeito ou dúvida e registre por quê. O silêncio entre batidas de um metrônomo é esperado. O silêncio no meio do nome de uma marca merece correção.


1. Defina o que o espectador deve poder responder no início, na prova e na saída. Registre a duração de leitura após a animação, legibilidade em tela pequena, coerência de movimentos, exatidão do texto e sincronia.
2. Com Python 3.11+, FFmpeg, FFprobe e Watch, execute `python <pasta-da-skill>/scripts/revisar.py filme-v1.mp4 --segundos 30`. Ajuste o tempo. Use --sem-fala para música apenas e --sem-audio se o silêncio foi pedido. O relatório por hash não é um veredito. Veja probe, decodificação integral, pico, silêncio, congelamento, quadros escuros, início e fim. Um alerta exige inspeção, por exemplo a assinatura parada pode ser intencional.
3. Leia watch.txt e todas as imagens listadas em ordem. Veja as grades de 5 amostras/s sem som, depois ouça escuta.wav em sequência até o fim. Reúna imagem e som por tempo. Verifique transições a 12–60 amostras/s e cada quadro se necessário. Confira manualmente nomes, números e letras. Se Watch falhar use doctor e corrija ou use o MCP watch_video. Para o mesmo vídeo indexado use ask ou get_moment. Em vídeo novo gere índice novo.
4. Quando disponível aplique the-loop com critérios explícitos, loop start e loop iterate após editar. Sem modelo crítico configurado, faça o ciclo diretamente com Watch, leitura visual, escuta e comparação cronometrada. Nunca invente aprovação automática.
5. Mantenha por versão um registro com hash, tempo, defeito e impacto, alteração, evidência após revisão e pendência. Refaça cada trecho que falhar e reveja o filme inteiro. Se a mesma falha persistir, mude a estratégia. Só encerre com os critérios conferidos ou uma limitação concreta declarada. Não force alterações cosméticas para simular uma rodada.
