# Série Deep Work (Deep Focus 40)

Decidida pelo dono (King Bale) em 31/12/2026, com automação total: os vídeos saem sozinhos.

## Ritmo
- Segunda, quarta e sexta às 9:00 (Brasília), YouTube (2 horas) e TikTok (59 min em pé). Domingo: som do canal, pelo robô.
- Próximo vídeo = o próximo número, na primeira segunda, quarta ou sexta sem deepwork/NN.json com aquela "estreia".
- Se faltar um vídeo, o robô publica um som no lugar. O dia só fica reservado quando existe deepwork/NN.json.

## Regras da imagem
- A janela é a estrela: vista linda em cerca de 70% do quadro, com luzes quentes ao longe. A sala só emoldura.
- Muita variedade de vista, escritório (rústico-moderno, moderno, clássico, comum) e estilo.
- Telas sempre em movimento (paisagem filmada, código em inglês, ondas, gráficos), mais de uma nos escritórios modernos.
- Sempre um cavalo (escultura, quadro ou foto, alternando) e um vasinho com EXATAMENTE três folhas de espada-de-são-jorge.
- Defeitos que já aconteceram: caneca com duas alças, quatro folhas, marca em monitor ou notebook, teclado embaixo do cronômetro. Corrigir por retoque; só gerar outra imagem se não der.
- Fogo de lareira: filmagem real do Pexels (13270910). Nada desenhado. Gotas claras no céu parecem neve: manter discretas.
- Deixar limpo o canto de baixo à esquerda (cronômetro). Capa: "DEEP WORK" fino e espaçado, sem cobrir a vista.

### Realismo (pedido do dono em 31/12/2026, vale para vídeos, capas e chamadas)
- Tem que parecer foto ou filmagem de verdade. Nada com cara de pintura, desenho, jogo ou render.
- No pedido da imagem: fotografia de interiores feita com câmera comum, luz natural do lugar, cores contidas, contraste normal, grão leve, madeira, vidro e tecido com textura e pequenas imperfeições, objetos em tamanho real. Pedir sem HDR, sem saturação forte, sem brilho plástico, sem céu exagerado e sem luzes demais.
- Vista: um lugar que poderia existir, com perspectiva, reflexos e sombras coerentes. Se houver no Pexels uma filmagem real, com câmera parada e uso livre, que combine com a cena, prefira usá-la na janela.
- Cavalo: escultura, quadro ou foto com acabamento de objeto real.
- Antes de animar, olhe a imagem inteira e com zoom e pergunte: passaria por foto? Se não, acerte cor e contraste; se ainda assim não passar, use a segunda tentativa. Se nenhuma servir, não publique.

### Visual "noite azul" (pedido do dono em 31/12/2026, com foto da TV; vale do episódio 03 em diante)
- Onde divergir das outras regras de imagem, vale esta seção. Os episódios 01 e 02 ficam como estão.
- Cena: sala alta e escura à noite, janela de vidro do chão ao teto, vista ampla com muitas luzinhas ao longe, nuvens carregadas e um relâmpago iluminando o céu por dentro das nuvens.
- Cor: tudo em azul profundo com brilho ciano, quase de uma cor só; sala em silhueta. Aqui o azul forte é desejado, mas tem que continuar parecendo foto real, com detalhe nas sombras e sem estourar o clarão.
- Primeiro plano: mesa com notebook aberto (código em inglês em movimento, sem marca), xícara com vapor, sofá ou poltrona baixa, planta. Um gato preto deitado, de costas, em parte dos episódios.
- Continuam obrigatórios: o cavalo e o vasinho com EXATAMENTE três folhas, visíveis mesmo no escuro (recorte contra a janela ou reflexo azul).
- Movimento: vapor, código, luzes da cidade, nuvens lentas e relâmpago suave, que cresce e apaga devagar, 1 ou 2 por laço de 28 s. Nunca piscar rápido nem clarear a tela toda. Sem som de trovão forte.
- Café (pedido do dono em 31/12/2026): em TODOS os episódios, uma xícara de café quente em primeiro plano, com a fumaça subindo sem parar, bem visível contra a janela escura e iluminada pelo azul. Fumaça fina e realista (de preferência filmagem real de vapor em fundo preto, do Pexels, somada à cena), lenta, desfazendo-se no alto, sem emenda no laço e sem parecer desenho. Xícara com uma alça só, fora do canto do cronômetro, e também visível no corte em pé do TikTok. Conferir nos quadros antes de enviar.
- Climas (pedido do dono em 31/12/2026): a maioria dos episódios é DENTRO DA CIDADE, com prédios próximos e ao longe, e o clima muda a cada vídeo, sem repetir o do anterior: nublado (nuvens baixas passando entre os prédios, sem chuva nem relâmpago), temporal (chuva forte, água escorrendo no vidro, relâmpago suave), nevasca (neve densa levada pelo vento, telhados brancos, luzes abafadas), chuva fina, neblina, neve calma. Relâmpago só no temporal ou em tempestade ao longe.
- O som ambiente combina com o clima: chuva no temporal; só vento na nevasca e na neve, NUNCA som de água; quase silêncio no nublado e na neblina. Na nevasca a neve deve ser claramente vista; a regra das gotas discretas vale só para chuva.
- É referência de estilo, não para copiar: imagem sempre original, com prédios, sala, ângulo e objetos próprios. A variedade vem da vista, da sala, do cavalo e do ritmo.

## Regras da música
- ElevenMusic, 12 faixas instrumentais de 300000 ms, 1 variação cada (1 crédito cada). Nunca Suno. Um ritmo por vídeo.
- Aprovados, nesta ordem: lo-fi (72 a 82 BPM), jazz suave com escovinha (70 a 84), synth noturno (84 a 94). Deep house recusado: rápido. Não repetir o ritmo do vídeo anterior.
- Pedir no prompt: batida desde o primeiro segundo, mesmo volume, sem subida, sem queda, sem solo, sem voz, grave equilibrado, nem metálico nem abafado.
- A 13a faixa é um interlúdio de cerca de 2 min: reaproveitar uma já feita no mesmo ritmo ou usar outra das 12.

## Passo a passo
1. Trabalhe numa pasta fora do repositório. Imagem: vidiq_image_generate, 16:9 (12 créditos; no máximo 2 por vídeo). Olhe com zoom.
2. Animação: parta de ferramentas/cena_01_lago.py (água, névoa, céu, lareira filmada, tela com filmagem, carros) ou cena_02_cidade.py (avenida, chuva, três telas). Máscaras e coordenadas são de cada imagem. Laço de 28 s (672 quadros, 24 fps, 1920x1080) sem emenda, crf 17, -bf 0 -g 24. O caminho de movimento.py e os clipes precisam ser ajustados. Clipes: videos.pexels.com/video-files/ID/ID-hd_1920_1080_FPSfps.mp4.
3. Som: python ambiente.py (chuva, lareira, vento para neve e nevasca, calmo para nublado e neblina) e, na pasta com 01.wav a 13.wav e ep.json, python faixas.py v y. Gera audio.m4a (2 h, música + ambiente), tiktok.m4a (59 min, só música, em mono) e faixas.txt. A soma das faixas tem que passar de 7200 s: se "musica ate" for menor, repita uma faixa curta na ordem. Meça: pico abaixo de -1 dBFS e nenhum silêncio.
4. Capa: capa.py. Confira a legibilidade em tamanho pequeno.
5. Mídia: ramo novo midia-deepwork-NN só com laco.mp4, capa.jpg, audio.parte00.. e tiktok.parte00.. (split -b 90M -d) e soma.txt (sha256 de audio.m4a, tiktok.m4a, laco.mp4 e capa.jpg). Nunca use push forçado.
6. deepwork/NN.json: copie o anterior e troque ramo, estreia, painel ("Deep Work Music + Lugar"), cor, titulo ("Expressão | Deep Work Music, estilo e lugar | 2 Hours", até 100), descricao com a lista de faixas, tags (até 500) e tiktok (corte = x inicial de 864 px, pegando vista, cavalo e planta; legenda). Só inglês. Nunca escrever nos textos que foi feito com IA, nem dizer o contrário.
7. Teste a montagem com 1 minuto (montar e montar_tiktok) e olhe os quadros.
8. deepwork.txt com "youtube NN" e "tiktok NN", uma por linha, e push. O robô aplica o rótulo de conteúdo alterado no YouTube e a marcação do TikTok (o dono pediu). Leva cerca de 1 hora.
9. Confira no log "agendado |", "Resposta do YouTube ao rotulo: ... 'containsSyntheticMedia': True" (a linha "Conferencia" mostra "rotulo None" mesmo quando o YouTube aceitou: nao e falha, nao reenviar), "TikTok programado: scheduled" e olhe os quadros dos ramos conferencia-*. Se só uma parte falhou, rode só ela de novo.

## Aprendido no 03 (noite azul)
- Parta de ferramentas/cena_03_temporal.py: nuvens que andam sem levar as gotas do vidro, relâmpago dentro das nuvens (pulso), chuva forte, água escorrendo que entorta a vista, luzes variando, avenida, código no notebook, gato respirando e fumaça. Máscaras na escala da imagem de 2000 px (K = .96). Tudo em float32: um mapa float64 no cv2.remap estraga a imagem.
- Fumaça do café: python vapor.py vapor.npy SEMENTE (simulação de fluido, 1 min, laço sem emenda). Troque a semente a cada episódio.
- A imagem costuma vir com folhas a mais e o cavalo com pata a mais: conte com zoom. retoque_03.py corrige copiando um trecho vizinho, sem gastar crédito.
- Raio desenhado na imagem fica parado: apague e deixe só o clarão animado.
- faixas.py agora iguala o volume percebido (LUFS) entre as faixas. Links de download: peça get_download_links com _save_result_to_file e leia o arquivo no curl.
- O ffmpeg deste ambiente pode trocar o preset e deixar o laço maior: cada arquivo do ramo tem que ficar abaixo de 100 MB.

## Chamadas (2 por semana, pedido de 31/12/2026)
- Segunda e quarta, o Short das 14:00 e o curto das 18:00 no TikTok mostram o episódio do dia (deepwork_chamada.py), no lugar da chamada do som. Sai sozinho, sem crédito. Se falhar, sai a do som.
- Nos episódios de segunda e quarta, ponha em NN.json o campo "chamada": "ganchos" (duas frases de até 22 letras, diferentes entre si, do título e das anteriores), "trecho" (segundo onde começa a música no YouTube e no TikTok, em faixas diferentes, com a batida já andando) e "x" (posição inicial da câmera, 0 a 912: no Short ela anda para a direita, no TikTok para a esquerda; o cavalo tem que aparecer nos dois).
- Confira antes: python deepwork_chamada.py NN PASTA_DA_MIDIA (pasta com laco.mp4, audio.m4a e tiktok.m4a) e olhe os quadros. Não guarde os mp4 no repositório.

## Já usados
- 01 (04/01/2027): vila no lago ao anoitecer, rústico-moderno, 1 tela, escultura de bronze, lo-fi. "Pull Up a Chair".
- 02 (06/01/2027): metrópole à noite com chuva, moderno, 3 telas, quadro de cavalo preto, synth noturno. "Own the Night".
- 03 (08/01/2027): temporal na metrópole, noite azul, apartamento alto, sofá com gato preto, notebook, cavalo de bronze, jazz suave. "Let It Storm".

## Fila
Todas no visual "noite azul".
- 04 (11/01): NUBLADO no centro da cidade, nuvens baixas entre os prédios, escritório moderno, 2 telas, escultura branca, lo-fi.
- 05 (13/01): NEVASCA na cidade, loft de tijolos com janela enorme, notebook, foto emoldurada, gato, jazz suave.
- 06 (15/01): CHUVA FINA em cidade antiga de telhados, biblioteca clássica, 1 tela, quadro a óleo, lo-fi.
- 07 (18/01): NEBLINA na metrópole à beira de um rio com ponte iluminada, escritório de canto, 3 telas, escultura preta, synth noturno.
- 08 (20/01): NEVE CALMA em rua de prédios baixos, apartamento comum, notebook, desenho a carvão, gato, jazz suave.
- 09 (22/01): TEMPORAL ao longe, com a cidade seca, visto de um estúdio de cobertura com mezanino, 2 telas, relevo de cavalo em pedra, lo-fi.
- Reserva: vale com neve e chalés iluminados; costa com farol e mar agitado.
Manter pelo menos 4 ideias à frente, sem copiar cenas nem textos de outros canais.
