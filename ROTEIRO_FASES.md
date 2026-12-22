# Jump Duck — Roteiro de fases

Montado a partir das ideias e respostas da conversa de 25/11/2026. Complementa o
[PLANO.md](PLANO.md) (Fase 6).

**Estrutura (desde a reforma da torre, 28/11/2026):** cutscene inicial → 10 fases jogáveis
(A Fazenda … O Topo da Torre, nomes de `Game.fases.lista` em `scripts/game.gd`) → cutscene final no
topo da torre. As seções abaixo de "Como cada coisa nova funciona" guardam as decisões na
ordem em que foram tomadas; quando falam em "Fase 4", "Fase Final" etc. usam a numeração
antiga, que é a do nome do arquivo (Fase 4 = `fase4.tscn`, Fase Final = `fase_final.tscn`). A
tabela a seguir liga cada arquivo ao nome atual; o conteúdo de `fase4`, `fase5` e `fase_final`
mudou na reforma (ver "Reforma da torre").

## Regras de design combinadas

- **Inimigos como obstáculos:** cada inimigo fica num ponto de passagem onde atrapalha a jornada
  (não é só enfeite no caminho). O primeiro aparece perto do fim do tutorial, como última lição.
- **Puzzles inteligentes, ligados ao cenário:** empurrar algo para alcançar uma parte mais alta,
  ou para destravar uma porta. Nada de puzzle "solto" sem motivo na fase.
- **Cada mecânica nova é apresentada com segurança antes de ser cobrada com perigo.**
- **Chefes e mini-chefes:** 5 acertos por chefe (ou por etapa de chefe).

## As fases

| # | Fase (cena) | Onde | Mecânicas | Inimigos |
|---|---|---|---|---|
| — | Cutscene inicial (`scenes/cutscene_inicial.tscn`) | Fazenda, de manhã | o pato dá uma flor à Pata; o Rei Gavião a leva para a torre (~38 s, pode pular) | — |
| 1 | **A FAZENDA** (`scenes/tutorial.tscn`) | Fazenda (3264 px desde 21/12/2026) | movimento (andar, pulo, pulo duplo, descer por degraus, nadar) e caixas (empurrar o feno, carregar por cima do murinho, caixa + pulo duplo, arremessar); 6 flores; só 2 placas, de história | raposas |
| 2 | **O CAMINHO** (`scenes/fase1.tscn`) | Da fazenda ao brejo (9696 px desde 21/12/2026) | estrada, bosque, ponte quebrada e beira do brejo: lajes, **carroça** que vira degrau, **toca das raposas** e árvore oca, plataformas móveis, **tábuas que balançam**, uma caixa e depois duas empilhadas, **lama funda** | 10 raposas e 3 cobras |
| 3 | **O BREJO** (`scenes/fase2.tscn`) | Brejo (9088 px desde 21/12/2026) | nado e fôlego, troncos, raízes de mangue, **bolhas de ar**, palafitas e tábuas podres, **canoa a remo**, portão com chave, caixa boiando, canal em penumbra | 9 jacarés, 2 cobras |
| 4 | **O JACARÉ GIGANTE** (`scenes/fase3.tscn`) | Brejo fundo, até a base da torre (9280 px desde 21/12/2026) | rastros, **caçada nos juncos**, aqueduto em dois níveis, travessia com emboscada e **estacada**, covil; arena aberta com troncos boiando | 3 jacarés, 3 cobras, 3 jacarés dormindo + **mini-chefe jacaré** |
| 5 | **O CORREDOR DO REI** (`scenes/fase4.tscn`, gerada) | Torre: portaria com porão, biblioteca em andares, salão dos lustres e antecâmara (6400 x 720 px) | duas chaves, **estantes que deslizam**, caixas empilhadas, **lustres que balançam**, **alavanca**, **grade levadiça** de 4 s, caixa na placa | gaviõezinhos |
| 6 | **A SALA DO TRONO** (`scenes/fase5.tscn`, gerada) | Torre: banquete em três andares, adega em ziguezague, claustro com tanques e antessala (6400 x 688 px) | lajes soltas, **barris que viram e descem**, **muros frágeis**, **registros e comportas**, mergulho na fonte, chave; duelo breve com o Rei Gavião; **chave dourada** | poucos + **Rei Gavião (duelo)** |
| 7 | **A ESCADARIA** (`scenes/fase6.tscn`, gerada) | Torre (vertical, 640 x 3792 px desde 21/12/2026): pé da torre, contrapesos, relógio e campanário | **escadas vai-e-volta** (BAIXO + PULO desce), pedras que caem, **contrapesos**, **rodas do relógio**, **sino** | gaviõezinhos + corvos |
| 8 | **VENTO FORTE** (`scenes/fase7.tscn`, gerada) | Torre (vertical, por dentro e por fora) | o **vento vira o caminho**: venezianas com alavanca, muralha com vendaval e ameias, cestos do cabo que só andam na rajada e chaminé de tubos alternados | 6 gaviõezinhos + 3 corvos |
| 9 | **O POÇO ALTO** (`scenes/fase8.tscn`, gerada) | Torre (poço vertical) | a **água vira o elevador**: registros que enchem o poço, galerias a nado com bolsões de ar, baldes da bica, roda d'água e a cheia que sobe atrás do pato; no alto o Rei provoca e a **porta grande** só abre com a chave dourada | 5 gaviõezinhos + 3 corvos |
| 10 | **O TOPO DA TORRE** (`scenes/fase_final.tscn`, gerada) | Alto da torre, a céu aberto (8848 px desde 22/12/2026): terraço, telhados, viveiro real, revoada e arena | o **bando de aves vira caminho**: gaiolas que a caixa abre, o Rei que caça o pato e fura as telhas podres, três trancas em qualquer ordem, dois bandos que levam o pato pelo céu; luta contra o gavião em 2 etapas | 6 gaviõezinhos + 3 corvos + **gavião (chefe)** |
| — | Cutscene final (`scenes/cutscene_final.tscn`) | Topo da torre | o pato encontra a **Pata** e os dois olham o pôr do sol | — |

Todas jogáveis e com a arte revisada (ver "Arte"). "Gerada" = a cena sai de
um script de `tools/fases/` (um por fase); não edite essas cenas à
mão no editor, porque a próxima geração reescreve o arquivo.

## Reforma da torre (28/11/2026)

- **Fim de fase (placa com seta):** a saída de cada fase é a placa de madeira com seta
  (`saida.gd`, `seta.png` de 16 quadros, `tools/arte/revisao_16_placa.py`). Ao passar por ela o
  pato para de obedecer e anda sozinho para a frente até sair da tela (a câmera para no limite
  da sala, o relógio para; no mínimo 2 s, mesmo com a placa perto da borda). A tábua balança
  inclinando até 2 px nas pontas e tem uma luz pequena: nas fases escuras da torre ela aparece
  de longe. A fase seguinte começa com ele entrando andando pela borda
  da tela (`entrada_andando` no nó raiz, `level.gd`). Os portais (`cenario/portal_*.png`)
  saíram do jogo.
- **Fundo de cada fase:** cada fase tem o seu (`tema` no nó `Fundo`), parado no nível; ele não vira
  mais o da fase seguinte perto da placa. Só O Caminho muda no meio, do campo para o brejo
  (`muda_entre`), em quadriculado.
- **Chão do fim misturado:** fazenda, caminho e lago terminam com estrada de terra batida no
  topo do chão (`ChaoSeguinte`, blocos de topo `cenario/estrada.png`,
  `tools/arte/revisao_16_estrada.py`; sem tufos de grama por cima); o pântano do jacaré passa
  da grama para a pedra da torre bloco a bloco (`TerrenoSeguinte`, quadriculado por célula); o poço alto termina num tapete até a saída (`tools/fases/mescla_fim.py`).
- **Escadas:** linha 9 dos tilesets (bloco 0 sobe para a direita, bloco 1 sobe para a
  esquerda; *custom data* `rampa`). O pato sobe e desce andando (degraus de 4 px, `solids.gd`).
- **Degraus finos:** linha 10 do tileset de pedra (40 sobe para a direita, 41 para a esquerda,
  42 patamar fino; *custom data* `fino`): mão única, só seguram pisando por cima; BAIXO + PULO
  desce através. Lances que se cruzam ficam nas camadas `EscadasFrente` (na frente do pato) e
  `EscadasFundo` (atrás). Linha 11: piso com tapete embutido (44/45/46 ponta esq./meio/ponta
  dir., 47 meio sem enfeite).
- **Fases da torre geradas**: O Corredor do
  Rei (`fase4`), A Sala do Trono (`fase5`), A Escadaria (`fase6`), Vento Forte (`fase7`) e O Topo
  da Torre (`fase_final`); saem do `corredor_longo.py`,
  `trono_longo.py`, `escadaria_longa.py`, `vento_longo.py` e `topo_longo.py`, com as mesmas peças. Nas cinco: piso com tapete (linha 11) no lugar do tapete solto, tochas
  de parede 8x16 (uma a cada ~10 colunas, 2-3 blocos acima do piso), placa de saída a ~120 px da
  borda direita, entrada andando pela abertura da parede esquerda e tapete até a borda no fim.
- **Escadas vai-e-volta (A Escadaria e Vento Forte, 3º pedido de 28/11):** os lances não se
  cruzam mais. Cada torre (`vai_e_volta` em `fases_torre_partes/escadas.py`) tem lances de degraus finos numa
  camada só (`EscadasFundo`, atrás do pato): um sobe da parede esquerda até um patamar junto da
  direita, o seguinte volta para a esquerda, e assim por diante; no patamar o pato vira e pega o
  lance de cima. BAIXO + PULO desce. As pedras dos patamares ficam no caminho e cair delas agora
  custa dano. Vento Forte ganhou uma placa avisando da pedra solta antes da rajada e um salão
  (vida e flor) embaixo da segunda torre, ligado ao chão. Os mapas mudaram: save versão 4. As torres são ligadas por
  passarelas com pedras que caem (Vento Forte: rajadas nos lances e correntes de ar entre as
  passarelas). Os patamares de fora do caminho guardam flores e a vida.
- **Vento Forte refeita (21/12/2026):** as escadas com rajadas saíram; o vento agora é o caminho
  (`vento_longo.py`): janelas com venezianas e alavanca, muralha com vendaval, cestos do cabo e chaminé.
  Fossos medidos com o pulo duplo: 144 px só com vento a favor, 96 px só sem vento contra. Save versão 19.
- **O Topo da Torre refeito (22/12/2026):** a fase deixou de ser só um corredor até a arena (`topo_longo.py`):
  o pato solta as aves presas e o bando vira caminho. Decisões do dono: o mergulho do Rei tira 1 coração,
  sempre com a sombra avisando 1 s antes, e as aves soltas passam ao fundo da cena final
  (`aves_soltas_final.gd`). A luta não mudou. Sem águia.
- **O Poço Alto refeito (22/12/2026):** as correntes de ar e a águia saíram; agora o poço enche (`poco_longo.py`):
  fundo seco, galerias alagadas, baldes e roda d'água, cheia e a sala do portão. Decisões do dono: alcançado
  pela cheia o pato boia, e a água só sobe. Save versão 20.
- **Duelo na Sala do Trono (`fase5`):** o Rei Gavião (`gaviao_chefe` com `duelo`) fala, faz uma
  luta breve só com mergulhos (tonto depois de cada um, 5 pisões), desafia o pato, deixa cair a
  **chave dourada** (`chave_rei.tscn`) e voa para o topo. A saída da sala tem
  `exige_chave_rei`.
- **Chave dourada (`chave_rei`):** pegar grava `chave_rei` no save; vale também jogando o topo
  depois pelo menu FASES.
- **Porta grande (`porta_trono.tscn`):** no Topo da Torre; trancada, é sólida e a câmera não
  passa dela. Com a chave dourada a fechadura gira, as folhas abrem e o pato entra sozinho até
  a arena da luta final.
- **Cutscene inicial (`cutscene_inicial.tscn`):** abre o jogo novo (JOGAR / NOVO JOGO) e termina
  no tutorial.
- **Curva de dificuldade:** mais inimigos nas fases 7 a 9 e escadas de grama na fazenda e no
  caminho (`tools/fases/inimigos_extra.py`, migração já aplicada).

## Fazenda → brejo (28/11/2026, 3º pedido)

Numeração do jogo: fase 2 = `fase1.tscn`, fase 3 = `fase2.tscn`, fase 4 = `fase3.tscn`. As três
cenas são montadas por `tools/fases/caminho_longo.py`, `brejo_longo.py` e `jacare_longo.py` (idempotentes; mostra o mapa ascii e confere
os pulos) e o chão/paisagem do fim por `tools/fases/mescla_fim.py`.

- **Fase 2 (transição):** começa na mesma estrada de terra em que a fase 1 termina (camada de
  enfeite `ChaoAnterior`, que some aos poucos) e o chão vai ficando úmido: grama → grama úmida
  (camada `TerrenoUmido`, colunas inteiras em manchas de 2 colunas na ordem de Bayer, colunas
  45 a 75) → lama do brejo (camada `TerrenoSeguinte`, bloco a bloco em manchas irregulares de ruído,
  colunas 105 a 135, sem o xadrez de 16 px; inteira até a placa). O `Terreno` continua com o tileset de grama (a fase segue "fazenda" para o
  ambiente; vaga-lumes só sobre o brejo). O fundo vai do Caminho ao Brejo ao longo de quase a
  fase toda (`transicao` 1600). A decoração passa de cerca, milho e espantalho para juncos,
  taboas, tocos, cogumelos, árvores mortas e um mangue (com copa, `cenario/mangue_copa.png`). **Sem placa de pressão nem porta** (só
  na torre): no lugar, um muro de 5 blocos no planalto (colunas 57-58, topo y=144) que só se
  sobe com a caixa + pulo duplo (o mesmo desafio do paredão de 5 da fase 1), longe do bloco
  solto da flor (de lá o pulo duplo alcança ~94 px e o muro fica a 144), com um degrau e um
  patamar de 3 blocos (y=208) do outro lado: andando, o pato passa direto por um degrau de 1
  bloco e as quedas se somavam (do muro ao chão baixo dava 128 px, com dano); agora cai no
  patamar e do patamar no chão (64 px cada). De cima da caixa faltam 64 px e o pulo duplo vai a
  no máximo 68 (o 2º pulo perto do ápice do 1º): é o único valor que a grade de 16 px permite
  (sem a caixa, 80 > 68). **Guarda de caixas** (`scripts/objetos/guarda_caixas.gd`, nós
  `Mecanicas/GuardaCaixa1` e `GuardaCaixa2`): arremessada no pulo duplo, a caixa voa ~13 px
  acima do que o pato sobe de cima dela, então podia parar em cima do paredão ou do muro (ou do
  outro lado) e a fase travava. A guarda devolve a caixa ao ponto de partida quando ela fica
  parada ~1 s fora do `alcance` (onde o pato a pega) e o pato está do `lado` que precisa dela.
- **Fase 3 (brejo), refeita em 21/12/2026** (`tools/fases/brejo_longo.py`, 6720 px): margem, raízes de
  mangue, aldeia de palafitas (`passarela.gd`, tábuas podres em `plataforma_cai.gd`) e canal escuro.
  Decidido pelo dono: canal em **penumbra**, com o cenário visível (`trecho_escuro` no nó `Fundo`), e
  chuva que para dentro da caverna. O gerador confere o fôlego de cada mergulho.
- **Fase 4, caminho até a arena refeito em 21/12/2026** (`tools/fases/jacare_longo.py`): a luta não
  mudou, só andou 292 colunas. Decidido pelo dono: a bocada da travessia (`emboscada_jacare.gd`) tira
  **1 coração**, sempre com 1 s de aviso (bolhas e tronco tremendo), e nunca ataca as ilhas; **chuva mais
  forte** (`temporal`), sem relâmpagos, que para no covil. A sombra (`sombra_jacare.gd`) só aparece.
- **Duração (decisão do dono, 21/12/2026):** todas as fases devem durar 5 minutos, menos a Fase 1, que
  continua curta. Uma por vez: 2 a 7 prontas; faltam 8, 9 e 10.
- **Fase 2 alongada em 21/12/2026** (mesmo gerador, `caminho_longo.py`): a carroça da ladeira, a toca das
  raposas com a árvore oca, as tábuas que balançam e a lama funda. Decidido pelo dono: a lama **só
  atrasa** e a toca é **clara**. O robô leva 2min44 (antes, 1min48).
- **Fase 3 alongada em 21/12/2026** (mesmo gerador, `brejo_longo.py`): o túnel das bolhas, a canoa e o
  portão da aldeia e o braço fundo do canal. Decidido pelo dono: a canoa vai **a remo** e fica onde o
  pato a deixar. O robô leva 3min05 (antes, 2min05).
- **Fase 4 alongada em 21/12/2026** (mesmo gerador, `jacare_longo.py`): a caçada nos juncos, o aqueduto
  em dois níveis, a estacada e o covil com galeria. Decidido pelo dono: fora dos juncos a sombra
  **morde** (1 coração), com o aviso de 1 s. O robô chega à arena em 2min42 (antes, 1min30). A luta não
  mudou, só andou 180 colunas.
- **Fase 5 alongada em 21/12/2026** (mesmo gerador, `corredor_longo.py`): porão, biblioteca em andares,
  travessia dos lustres em ida e volta e antecâmara em dois andares. Decidido pelo dono: a **estante
  fica** onde o pato a deixou; dá para empurrar dos dois lados e passar por cima. O robô leva 3min23,
  esperando o balanço de cada lustre (antes, 1min10).
- **Fase 6 alongada em 21/12/2026** (mesmo gerador, `trono_longo.py`): banquete em três andares, adega
  que desce e sobe em ziguezague, três tanques no claustro e a chave da antessala. Decidido pelo dono:
  depois de girar o **registro**, a água **fica** no nível novo; girar de novo desfaz. O robô chega à
  arena em 2min49 (antes, 1min01). O duelo não mudou.
- **Fase 7, A Escadaria refeita em 21/12/2026** (`tools/fases/escadaria_longa.py`): a escadaria antiga
  virou a base e a torre ganhou 18 andares de 9 linhas, em sentidos alternados. Decidido pelo dono: a
  **badalada** derruba as pedras **e empurra o pato**. Nunca há fosso sobre fosso: quem cai volta um
  andar. Sem águia, e a coruja só avisa das aves (não ensina comando).
- **Fase 6, A Sala do Trono refeita em 21/12/2026** (`tools/fases/trono_longo.py`, sai do
  `fases_torre.py`): banquete, adega, claustro e antessala antes do duelo, que não mudou (só andou
  286 colunas e 6 linhas). Decidido pelo dono: o **barril** (`barril_rolando.gd`) tira **1 coração**,
  empurrando e derrubando, sempre depois do aviso (`barril_aviso`, o barril treme no lugar); o
  **claustro** é a céu aberto com **garoa fina** só ali (`FundoFase.ceu_aberto`). Só o barril quebra a
  parede frágil (`parede_fragil.gd`) que esconde a pena. O Rei passa voando no claustro
  (`rei_passagem.gd`) e provoca, sem atacar.
- **Fase 5, O Corredor do Rei refeito em 21/12/2026** (`tools/fases/corredor_longo.py`, sai do
  `fases_torre.py`): portaria com a segunda chave no nicho da sala da guarda, biblioteca (estantes,
  estante maciça com a pena num nicho ao pé, galeria e duas caixas que empilhadas alcançam a
  prateleira alta), salão dos lustres e antecâmara. Decidido pelo dono: os **lustres** (`lustre.gd`)
  são só plataformas, nunca machucam; a **grade levadiça** (`porta.gd`, `estilo_grade` e
  `fecha_depois`) segura **4 s** depois que a placa solta, descendo aos poucos. A segunda grade fica
  longe demais da placa para correr: a caixa resolve.
- **Fase 4 (arena do jacaré):** tileset do brejo, água turva, fundo Brejo fundo → Base da torre;
  a coluna de pedra do lago B também virou raízes de mangue. A arena **não é mais fechada por
  barrancos de terra**: saíram as colunas 50-51 e 72-73 que desciam do teto e os portões viraram
  barreira invisível (`portoes_invisiveis`, até 64 px acima do retângulo). As plataformas
  flutuantes (linha 16, 48 px acima d'água) viraram **três troncos boiando na superfície**
  (x 880, 960 e 1056; 3, 4 e 3 blocos). O jacaré salta até a altura do pato (no mínimo 32 px
  acima da superfície), então pega quem está no tronco; a terceira flor foi para o fundo da
  arena, embaixo do tronco do meio. No fim, o brejo passa para a pedra da torre bloco a bloco.
  A paisagem que muda usa `transicao` 400: a parede da torre só começa a aparecer depois da
  arena, nunca em quadriculado por cima da luta.

## Placas, caixa de texto, pisão e portão do topo (28/11/2026, 3º pedido)

- **Placas** (`dica.gd`): com o pato bem perto (16 px) aparece só uma setinha para CIMA piscando;
  o texto abre com CIMA (letra a letra) e fecha com CIMA de novo ou ao se afastar. Quem não quer
  ler passa reto. Perto de uma placa, CIMA não vira "olhar para cima".
- **Caixa de texto** (`caixa_texto.gd`, `ui/caixa_texto.png`): fonte pequena, moldura em pixel art
  (madeira fora da torre, pedra dentro), nome de quem fala numa aba, texto letra a letra com um
  blip. As falas de personagem esperam PULO/ENTER (o 1º aperto completa o texto, o 2º passa; a
  setinha ▼ pisca no canto de baixo, dentro da moldura, que ganha 4 px a mais para ela) e a
  fase fica congelada enquanto isso, também na pausa. As legendas das cutscenes usam a mesma
  caixa, mas passam sozinhas.
- **Cerca da cutscene inicial:** a tira de 3 quadros (ponta, meio, ponta) agora é desenhada um
  mourão a cada 16 px, como no tutorial (antes ficavam buracos de 16 px entre os pedaços).
- **Pisão nos chefes:** o jacaré pode ser pisado em qualquer ataque com o corpo fora d'água
  (submerso, não); o gavião, no atordoado (2 golpes por vez na luta final) e no meio dos ataques
  (mergulho, investida: 1 golpe por ataque, ele recua); pairando no alto encostar machuca.
- **Portão do topo** (`portao_topo.gd`): fim da fase 9 e começo da 10. Fechado, é sólido e a
  parede vai até o teto em cima dele. Com a chave o pato para, a chave voa até a fechadura, o
  portão destranca e abre, a música tensa volta ao normal e o pato atravessa (a fase termina no
  portão). Na fase 10 ele começa aberto e fecha atrás do pato (nunca com o pato dentro). Antes,
  no alto da fase 9, o Rei desce pela claraboia, provoca o pato e some (`rei_passagem.gd`).
- **Save versão 4:** recordes da fazenda, das fases 2 a 4, 7 a 10 descartados (os mapas mudaram).

## Checkpoints, pulo, jacaré, gaviãozinho, vento e portões (28/11/2026, 4º pedido)

Neste pedido as fases foram numeradas pelo nome do arquivo (fase4 = O Corredor do Rei, fase5 = A
Sala do Trono, fase6/fase7 = A Escadaria/Vento Forte, fase8 = O Poço Alto, final = O Topo).

- **Checkpoints invisíveis** (`checkpoint.gd`): sem bandeira, animação, brilho nem som; no editor
  aparece um retângulo verde para achar o nó. Cada um é pego **uma vez só** (`pego`): voltar até
  um anterior não o reativa, e o ponto de volta é sempre o do último pego. Recomeçar zera tudo.
- **Menos placas:** a fazenda ficou com 10 (as 2 da história e 1 por mecânica nova, com os textos
  juntados); a fase 2 (`fase1.tscn`) ficou sem placa (a vaca já avisa do brejo); o Vento Forte
  ficou só com a da pedra solta. Ficaram as do aviso dos jacarés e do jacaré gigante.
- **Pulo mais baixo:** `spd_pulo` -4 → -3,75. Pulo simples 34 → 30 px, duplo 68 → 60 px, quique
  do pisão 22 → 19,5 px. O simples não sobe mais 2 blocos e o duplo não sobe 4. Revalidado com
  `tools/fases/alcance_pulo.py`, `revalida_fases.py` e `valida_fase8.py` (e a bateria do Godot):
  na fazenda o murinho do começo tem 1 bloco, o paredão do feno 4, o paredão da caixa 4, o das
  duas caixas 5 e a laje da flor alta desceu 1 bloco; na fase 2 o ressalto do começo vai até o
  paredão (a caixa 1 encosta nele), o muro tem 4 blocos e o alto depois da raposa 2 desceu 1
  bloco; brejo, arena do jacaré e torre não precisaram mudar.
- **Jacaré gigante** (`jacare_chefe.gd`, arte `revisao_32_jacare.py`, quadros de 88x36): boca
  mais longa, quadros refeitos sem cortes, e a "dor de dente" virou a **mordida presa no
  tronco**: ele escolhe o tronco do pato, sobe na ponta dele com bolhas e a boca abrindo e dá o
  bote. Quem ficou no tronco leva a mordida (e ele solta); quem pulou fora (o tronco vizinho é a
  esquiva certa e nunca machuca: rente à água a máscara dele fica abaixo do pé de quem está num
  tronco) faz a boca **cravar na madeira**: ~4 s preso, se debatendo e puxando o tronco, com
  estrelinhas, sem machucar quem encosta. É a hora do pisão (no dorso ou na cabeça). Ao soltar,
  20 quadros sem machucar enquanto mergulha.
- **Fase 5 (`fase4.tscn`):** começa na lama do brejo com lajes e névoa (`TerrenoBrejo`), a
  paisagem do brejo até a porta da torre, onde começa a parede de dentro; o resto do
  corredor andou 352 px. O fim da fase 4 (`fase3.tscn`) já termina na lama com lajes e névoa,
  emendando com ele.
- **Fase 6 (`fase5.tscn`):** depois do duelo uma pequena subida (escada de 3 degraus) até o
  patamar da placa de saída.
- **Fases 7 e 8 (`fase6`/`fase7`):** cenário cheio com 13 enfeites novos (`decoracao.gd` tipos
  24..36, arte `revisao_34_torre_decor.py`: estante, barril, pilha de barris, armadura, correntes,
  tapeçaria, caixotes, retrato do Rei, janela com grade, teia, velas, candelabro, escudo; velas,
  candelabro e janela acendem). **Vento suave** (`vento.gd`): força 0,5 que cresce e some aos
  poucos (`aceleracao`), riscos finos e transparentes (`vento_fino.png`).
- **Gaviãozinho** (`gaviaozinho.gd`, arte `revisao_33_gaviaozinho.py`): voa baixo (20 px acima do
  chão, só sobre chão reto) e devagar, tem a vista curta e demora a avistar (um "!" cresce);
  avistou, investida na hora com a animação inteira (preparo, investida, recuperação) e volta
  devagar, sem nunca entrar em parede (se preso, volta pelo rastro). Nenhum inimigo fica entre
  plataformas na diagonal: o gerador confere (`Fase.conferir_gavioezinhos`) e os da escadaria,
  do vento forte e do poço alto foram mudados de lugar (um saiu).
- **Portão do topo em 1º plano** (`portao_topo.gd`, `revisao_35_portao_frente.py`): a metade da
  frente (ombreira, folha de dentro, sombra pontilhada e um muro de pedra até a borda da sala) é
  desenhada na frente do pato (nó `Frente`, z -490). Na fase 9 (`fase8.tscn`) o pato some dentro
  dele; atrás, um corredor em perspectiva com o tapete e uma luz no fundo, e o fundo escuro
  (`FundoPortao`) até a borda; a placa de saída fica invisível (`Saida.invisivel`). Na fase 10 o
  pato sai de dentro do mesmo portão.
- **Arena final** (`fase_final.tscn`): andou 3 blocos para a direita (antessala com teto entre a
  porta grande e a grade; o pato entra sozinho até 64 px dentro da arena, `entrar_ate`), as
  plataformas viraram **meio-blocos** finos (de mão única, como os degraus) e há uma caixa de
  reserva no chão junto da grade da saída. **A caixa atordoa o Rei** (`acerto_de_caixa`): não tira
  vida; no voo, aviso, mergulhos e investida ele despenca (`caindo`) e fica tonto no chão ou num
  meio-bloco, a hora do pisão (que continua sendo o golpe). Depois de um atordoamento por caixa,
  outra caixa só o derruba quando ele voltar a atacar.
- **Save versão 5:** recordes de todas as fases menos o brejo (`fase2`) descartados.

## Pulo, falas, jacaré, Rei e o poço alto (13/12/2026)

- **Pulo:** a altura continua 30 px (simples) e 60 px (duplo); no pico o pato fica **~0,125 s
  parado no ar** (8 quadros, `CorpoPato.PICO_QUADROS`) **só com o PULO segurado**: soltar o PULO
  quebra a pausa e ele cai na hora. Na pausa anda a metade (`PICO_ANDAR`). Qualquer impulso
  (pulo duplo, quique, corrente) também a cancela. `tools/fases/alcance_pulo.py` acompanha.
- **Cutscenes:** sem a dica "ENTER: PULAR"; só o **ESPAÇO** (a tecla de pular) avança, fala a
  fala (o relógio vai ao começo da próxima legenda; os sons do trecho saltado não tocam).
- **Jacaré gigante:** todo salto que erra o pato o deixa **tonto 2 s** na superfície (sem
  machucar, pisável); depois ele segue para os saltos que faltam. O bote que erra continua
  cravando no tronco (preso).
- **Rei Gavião na Sala do Trono (fase 6):** checkpoint logo antes da sala; ele **entra voando**
  do alto, pousa e grita antes das falas; depois do último pisão **sobe ao centro da sala** e só
  então desafia o pato e larga a chave.
- **Vento Forte (`fase7.tscn`):** o gaviãozinho do pé da primeira escada foi para o salão de baixo
  da torre D, entre a vida e a flor.
- **Fase 9 (O Poço Alto):** redesenho completo, gerado (trocado de novo em 22/12/2026, ver `poco_longo.py`):
  quatro andares e a sala do portão (ver a tabela das fases). Saíram `portao_fase8.py` e
  `valida_fase8.py`; a fase8 também saiu do `mescla_fim.py`, do `estender.py` e do
  `inimigos_extra.py`.
- **Tela FASES:** ícone de 9x9 de cada fase e o cadeado nas trancadas
  (`tools/arte/revisao_36_icones_fases.py` → `ui/icones_fases.png`).
- **C3:** ainda virão novos chefes. **C4:** sim — a torre é infestada de aves caçadoras a serviço
  do Rei Gavião (gaviõezinhos e águias).

## Ajustes e ideias extras (13/12/2026, 2º pedido)

- **Pulo:** a pausa no pico caiu para ~0,125 s (8 quadros) e só acontece com o PULO segurado:
  soltar quebra a pausa.
- **Sala do Trono:** o Rei para no alto batendo as asas durante as falas (anima com a fase
  congelada); a saída abre quando o pato pega a chave dourada (gatilho, com "SIGA EM FRENTE").
- **Fim de jogo:** TENTAR DE NOVO volta ao último checkpoint com vidas cheias, sem recarregar a
  fase (relógio e flores continuam).
- **Nada flutuando:** conferido em todas as fases por teste (itens, placas, bichos, caixas e
  decoração de chão).
- **Passagem 9 → 10:** porta de madeira do terraço (`revisao_37`); a fase 10 é o terraço a céu
  aberto, com ameias (`revisao_39`).
- **Menu:** mapa da aventura (`revisao_38`), FASES nos marcos do mapa, painéis em madeira
  (`revisao_41`).
- **Ideias extras:** medalha de tempo (até o tempo-alvo); clima (chuva no brejo, folhas no Vento
  Forte e no terraço); bichos-dica (sapo no brejo, coruja na Escadaria e no Vento Forte, no lugar
  das placas); cobra no Caminho (bote) e corvo na Escadaria (rasante); pena dourada secreta em cada
  fase, dentro de um pilar falso (ParedeFalsa: o pato atravessa e ele desbota), e com as 10 o pato
  ganha o chapéu. Arte em `revisao_40_ideias.py`.
- **Sem parallax (2026-12-21):** saiu do jogo inteiro. O fundo é feito de TileSets
  (`revisao_46_tilesets_fundo.py`), com céu pela fase e nuvens pelo clima.
- **Penas por fase (2026-12-21):** a faixa e a pausa contam só as da fase aberta, a partir de 0.

## Como cada coisa nova funciona (decidido)

### Nado (Fases 2 e 3)
- O pato **boia na superfície** e anda nadando de um lado para o outro.
- **BAIXO mergulha**; debaixo d'água ele nada nas 4 direções e sobe sozinho ao soltar.
- **Fôlego limitado** debaixo d'água, mostrado no HUD (bolhas). Na superfície o fôlego volta.
- *Proposta (confirmar):* sem fôlego, o pato perde 1 coração e volta à superfície com o fôlego cheio.
- Água nadável é diferente da água-perigo (`perigo.tscn`), que continua existindo para outros lugares.

### Jacaré comum (Fases 2 e 3)
- Inimigo da água, herda `enemy.gd`.
- *Proposta (confirmar):* patrulha nadando; morde quem passa perto. Pode ser pisado quando está
  com a cabeça fora d'água; encostar nele machuca.

### Mini-chefe jacaré (Fase 3)
- De tempos em tempos **salta da água e ataca os troncos** (onde o pato está).
- Depois dos saltos dá o **bote na ponta do tronco** do pato. Quem fica leva a mordida; quem pula
  fora faz a boca **cravar na madeira** e ele fica preso, atordoado (estrelinhas), sem
  machucar: é a janela para pisar nele (a "dor de dente" antiga saiu em 28/11/2026).
- **5 pisões** para vencer. Derrotado, ele **desmaia** (olhos em X, estrelinhas) e fica boiando
  no lugar como plataforma (o pato anda em cima dele); a saída da arena abre.
- A arena não tem margem seca: o lago vai de portão a portão. Colado no portão, o pato ainda
  fica ao alcance do salto e da mordida normais, então não há canto seguro.

### Aves de rapina (Fases 4 a 8) — feito
Inimigos voadores da família do gavião, em dois tipos:
- **Gaviãozinho** (`gaviaozinho.gd`): patrulha baixo e devagar (20 px acima do chão reto). Demora
  a avistar o pato à frente (um "!" cresce) e então dá a **investida** com a animação inteira
  (preparo, investida, recuperação) e volta devagar (desde 28/11/2026; antes era o rasante em
  arco). 1 golpe (pisão ou caixa).
- **Águia** (`aguia.gd`): circula no alto, grita e treme, e **mergulha em diagonal** em linha reta
  até onde o pato estava. Se bate no chão ou na parede, fica com o **bico preso** um tempo (a hora
  de pisar); depois sobe de volta. 2 golpes (pisão ou caixa).
- Nenhuma das duas mergulha através de paredes: só ataca com o caminho livre.

### Chave e porta trancada (Fases 4, 5 e 8) — feito
- A chave (`chave.gd`) é um item; as chaves no bolso aparecem no HUD, embaixo dos corações.
- `porta.gd` tem o modo `trancada`: encostar com uma chave abre (para sempre) e gasta a chave; sem
  chave, toca o som de "negado". Porta trancada ignora placas.

### Interior da torre (Fases 4 a 8)
- TileSet de pedra (`assets/tilesets/pedra_solida.tres`, arte `tileset_pedra.png`) e fundo
  `tema` do andar no nó `Fundo` (parede, janelas com céu e estandartes).
- Fases verticais (A Escadaria, Vento Forte, O Poço Alto): o pato sobe de baixo para cima,
  de andar em andar, com pulos, correntes de ar, pedras que caem e alguns cipós. O Corredor do
  Rei, a Sala do Trono e o Topo da Torre são horizontais, com escadas.

### Vento e plataformas que caem (Fases 6 a 8) — feito
- **Vento** (`vento.gd`): área com riscos finos que empurra o pato (e as caixas paradas) para a
  direita ou para a esquerda, suave (o empurrão cresce aos poucos até 0,5), constante ou em **rajadas** (as listras voltam um pouco antes de cada rajada,
  avisando). A direção **Cima** é uma corrente de ar que levanta o pato até o andar de cima
  (substitui o cipó em alguns lugares; dentro dela cair não machuca).
- **Plataforma que cai** (`plataforma_cai.gd`, pedra rachada): treme meio segundo ao ser pisada,
  despenca e volta 3 segundos depois (só se o lugar estiver livre).

### Chefe gavião (Fase Final) — feito (`gaviao_chefe.gd`)
- Ataca em **sequências de mergulhos**. No fim da sequência **bate na parede da torre e fica atordoado**.
- Atordoado, leva o **pisão**. A **caixa arremessada atordoa** (no voo, nos mergulhos e na
  investida ele despenca e fica tonto), mas não tira vida (desde 28/11/2026).
- **Etapa 1:** 5 acertos. **Etapa 2:** mais 5 acertos, com ele mais agressivo
  (*proposta:* mergulhos mais rápidos e mais mergulhos por sequência).
- Só 2 etapas. (A barra de vida no HUD foi proposta, mas não existe: o dano acumulado aparece só
  no próprio chefe, nas marcas de cada linha de dano da arte.)
- Como ficou: cada sequência tem 3 mergulhos (5 na etapa 2) e termina com uma **investida** rente
  ao chão de uma parede à outra; a batida na parede deixa ele atordoado. Atordoado, aceita até
  2 golpes e levanta voo. Na troca de etapa ele fica vermelho e deixa cair um coração. A arena
  tem o tamanho exato da tela, com dois meio-blocos finos (fogem da investida) e uma caixa em
  cada um, mais uma de reserva no chão junto da saída.

### Cutscene final — feito (`cutscene.gd`)
- No topo da torre, o pato encontra a **Pata**; os dois olham o pôr do sol. Termina nos créditos.
- Pode ser pulada. Precisa de: sprite da Pata, fundo de pôr do sol.
- Como ficou (~22 s): o pato chega correndo, a Pata vê ele do ninho e pula (coraçãozinho), vem
  andando até ele (coração grande), os dois se viram para o sol que se põe atrás das montanhas,
  o céu escurece com estrelas, "JUNTOS, ENFIM." e "FIM". Depois os créditos com "OBRIGADO POR
  JOGAR!". Entra pelo botão VER O FINAL da tela de vitória da Fase Final.

## Arte

**Estado (26/11/2026):** toda a arte do jogo é nova, em pixel art quadradinha ("plana crocante":
geometria simples, contorno de 1 px na cor escura do material, cor só para detalhe). Nenhum sprite
do GameMaker é usado mais. O que continua desenhado em código, de propósito, são efeitos e
interface: partículas, bolhas, estrelinhas de tontura, sombras, luz, o céu em faixas, o balão de
texto das dicas, os painéis do menu e as guias que só aparecem no editor.

### Tamanhos (16x16 desde 26/11/2026)

**Pixel art 16x16:** 1 pixel do arquivo = 1 pixel do jogo (`Sprites.ART_SCALE = 1`). Até
26/11/2026 os desenhos tinham o dobro de resolução (32 por bloco); foram reduzidos para 16 com
o contorno de 1 px refeito, a pedido do dono. Os geradores antigos de `tools/arte/` desenham na
grade de 32 e o `pixelkit` reduz para 16 ao gravar (`Canvas.reduz2`); os `revisao_*.py` (fonte
atual) desenham direto em pixels do jogo.

| Tipo | Tamanho do quadro | Tamanho no jogo |
|---|---|---|
| **Blocos e texturas** (chão, parede, caixa, pedra que cai, cipó, água) | **16x16** por bloco | 1 bloco |
| **Entidades pequenas** (pato, Pata, flor, chave, coração) | **16x16** por quadro | o tamanho do pato |
| **Inimigos comuns** | raposa 23x17, jacaré 32x14, gaviãozinho 27x29, águia 37x37 | um pouco maiores que o pato |
| **Mini-chefes e chefes** | jacaré gigante **72x32**, gavião **48x48** por quadro | o jacaré tem 4,5 x 2 blocos e o gavião 3 x 3 |
| Objetos mais altos que um bloco (bandeiras, porta) | 16 de largura x altura em blocos | conforme o objeto |
| **Cenário grande e fundos** | conforme o desenho, na mesma densidade (1:1) | ver "Escala" abaixo |

**Paleta única: Endesga 32** (32 cores, escolhida pelo dono em 26/11/2026). Toda cor de todo
asset é uma das 32: o `pixelkit` troca cada cor pela mais próxima ao gravar (`na_paleta`).

**Animação: no mínimo 15 quadros** (exigência do dono, 26/11/2026). Toda animação tem 16
quadros, e desde a revisão geral (28/11/2026) são 16 **desenhos realmente diferentes** (nenhum
quadro repete o vizinho); `tools/arte/verifica_arte.py` confere.

Os inimigos comuns foram reduzidos para o tamanho do pato e os chefes para 2 blocos (colisões e
testes já ajustados), então os desenhos novos encaixam sem mexer nas fases.

### Categoria de arte: pixel art plana "crocante"

Definida a partir do pato e do tileset originais (25/11/2026). Vale para todos os sprites novos.

| Regra | Como é |
|---|---|
| **Grade** | 16 px por bloco (como o original), gravados em 1:1. Chefes maiores (72x32 e 48x48). Nada de meio pixel, rotação ou escala quebrada. |
| **Contorno** | 1 pixel, contínuo, seguindo só as bordas (sem pixel sobrando nos cantos de dentro), nunca preto puro. Hoje a cor é a da **família** (`CONTORNO_*` em `tools/arte/pixelkit/contorno.py`): `262b44` pato e Pata, `3e2731` bichos/inimigos/itens/objetos, `193c3e` vegetação, `181425` pedra da torre e molduras. (No começo era cinza `#636363` no pato e verde `#1d6b22` no terreno.) |
| **Preenchimento** | Cor chapada, mais no máximo 1 ou 2 tons de sombra onde o volume dobra (barriga do pato `#e2e2e2`, base da terra `#d89d40` / `#99692c`). Sem degradê, sem pontilhado, sem suavização e sem textura de ruído. |
| **Paleta** | **Endesga 32** em todos os assets (viva, a mais parecida com a original). Poucas cores por sprite. |
| **Formas** | Silhuetas simples e quadradas, fáceis de ler, degraus de pixel limpos (sem pixel solto). Detalhe mínimo: o olho é 1 pixel, sem pupila nem brilho. |
| **Luz** | Vem de cima e da **esquerda** (o sol fica à esquerda no céu): tom claro em cima/esquerda, tom de sombra embaixo/direita. Sombra projetada cai para baixo e para a direita. |
| **Escala** | O pato é pequeno e o cenário é grande. Régua: 1 pato = 16 px. Cerca 1,5 pato; arbusto 1,5; árvore jovem 4; árvore 7; celeiro 6,5 de altura por 9,5 de largura; moinho 7,5 (10 com as pás); torre ao longe de 4 a 8,5. Nada de cenário menor que o pato perto do chão do jogo. |
| **Distância** | Quanto mais longe, mais claro e azulado, sem contorno (ou com contorno suave) e com menos detalhe. Só o plano do jogo usa as cores vivas inteiras. |
| **Blocos** | Faixa de grama com franja de folhas em dentes e florzinhas; terra lisa em duas faixas; borda de 1 px verde-escura; cantos arredondados nas pontas e na base das plataformas. Tudo se repete a cada 8 ou 16 px para emendar sem costura. |
| **Animação** | No mínimo 15 quadros (todas têm 16), com movimentos de 1 pixel: pés, asas e cabeça mexem; passos sempre inteiros (nada de meio pixel entre quadros). |

Sem acessórios no pato e sem tema medieval: o estilo é o do original, só que com mais detalhe.

**A base está em código:** `tools/arte/estilo.py` tem a paleta, o contorno de 1 px, os tons de luz
e sombra (luz da esquerda) e a cor "de longe". Todo sprite novo (cenário, fundos, inimigos, itens,
chefes) é desenhado com ela, para sair igual ao pato e ao tileset.

### Cenário, fundo, luz e sombra (aprovados em 25/11/2026; fundo em tiles desde 21/12/2026)

- **Cenário na escala do pato** (`tools/arte/cenario.py` → `assets/sprites/arte/cenario/`): moinho
  (corpo + 8 quadros das pás, sem girar pixel), celeiro, árvore e árvore jovem (tronco + copa que
  balança meio pixel), arbusto e cerca (ponta esquerda, meio, ponta direita). `decoracao.gd` usa
  essa arte; placa de saída, junco e pilar ainda são desenhados em código.
- **Fundo** (`scripts/cenario/fundo/`, TileSets em `assets/tilesets/fundo/`): céu em 5 faixas
  chapadas, sol, nuvens, horizonte e marco da fase, torre ao longe e colinas de perto, tudo parado no
  nível. A torre cresce de fase em fase (longe → média → perto). Por dentro da torre: a parede do
  andar, janelas com o céu da hora, estandartes e colunas.
- **Hora do dia** (linha do céu em `temas_fundo.gd`): A Fazenda de manhã, O Caminho de dia,
  O Lago à tarde, O Jacaré Gigante ao entardecer; torre 1 e 2 com o entardecer nas janelas e
  torre 3 em diante de noite.
- **Luz** (`luz.gd`): uma película que multiplica a cena pela luz ambiente da hora e abre
  clareiras em faixas chapadas em volta de tochas, janelas, chave, saída e do pato (só no escuro
  da torre). De dia fica desligada.
- **Sombra** (`sombras.gd`): sombra no chão embaixo do pato, dos inimigos, caixas e itens (encolhe
  e desliza para a direita conforme sobem) e faixa de sombra deitada à direita de árvores, moinho,
  celeiro e arbustos.
- O lago ganhou um fundo opaco: os morros do fundo apareciam "dentro" d'água.

### Arte nova aprovada e já no jogo

> **Histórico (26/11/2026).** Esta tabela registra a primeira leva de arte nova e os geradores
> antigos. Depois veio a revisão geral (28/11/2026): as peças em uso hoje saem de
> `tools/arte/revisao_01_pato.py` … `revisao_12_ambiente.py`, com 16 desenhos distintos por
> animação. Tamanhos e quadros atuais: "Editar a arte à mão", abaixo.

| Sprite | Arquivo | Observação |
|---|---|---|
| Pato parado | `assets/sprites/arte/pato_parado.png` | o original ampliado com contorno de 1 px; pés com a linha entre eles de 1 px (sem contorno dobrado) |
| Pato correndo | `assets/sprites/arte/pato_correndo.png` | 8 quadros a 16 por segundo: corpo do parado subindo e descendo a cada passo, pés gordinhos (o de trás um pouco mais escuro), só o olho da frente e uma linha só de contorno entre os pés |
| Pato pulando, no ápice e caindo | `pato_pulando.png` (4 quadros, 8/s), `pato_apice.png` (2, 6/s), `pato_caindo.png` (6, 8/s) | subindo: pés encolhendo, sem asa; ápice: transição em que a asa pequena bate e os pés começam a descer; caindo: pernas penduradas e asa batendo. A asa se separa do corpo por cores leves (sombra `#e2e2e2` embaixo, tom `#f0f0f0` na parte de baixo dela), com contorno escuro só na borda de fora. |
| Pato levando dano e morrendo | `pato_dano.png` (4 quadros, 12/s), `pato_morte.png` (4, 8/s) | dano: olhos fechados de dor, piscando vermelho e rosa; morte: de barriga para cima, cinza, olhos em X, pés mexendo (o pulinho é da física do jogo). Com isso, todas as animações do pato usam a arte nova |
| Tileset de grama | `assets/sprites/arte/tileset_grama.png` (64x160 = 4x10 blocos de 16; a linha 9 tem as escadas: bloco 0 sobe para a direita, bloco 1 sobe para a esquerda) | os 16 blocos originais ampliados com todas as bordas finas (1 px) e suaves (`#1d6b22`), mais 20 novos: 4 variações do topo (sem flores, flores amarelas, pedrinha, cogumelo), 4 da terra (pedrinhas, raiz, camada, pontinhos), canto interno dos dois lados, coluna de 1 bloco (topo, meio, base), teto de terra (esq., meio, dir.), bloquinho sozinho, tronco (esq., meio, dir.) e ponte. O jogo escolhe sozinho o bloco de cada célula (`Level._retile_grass`), com as variações pela posição; tronco e ponte são colocados à mão (linha 8 do tileset) |
| Tileset de pedra da torre | `assets/sprites/arte/tileset_pedra.png` (64x192 = 4x12 blocos de 16, `tools/arte/pedra.py` + `escadas.py` na linha 9: bloco 0 sobe para a direita, bloco 1 sobe para a esquerda; `revisao_13_tiles.py` nas linhas 10, degraus finos, e 11, piso com tapete) | alvenaria medieval escura e suja: pedras de tamanhos diferentes, capa de pedras no topo, manchas de umidade, musgo, rachaduras e tijolo faltando. Mesmos 40 blocos e índices do tileset de grama, então o auto-tile do jogo serve para os dois; a linha 8 tem uma laje solta de meio bloco |
| Flor, estrela, chave, caixa e feno | `flor.png` (4 quadros), `estrela.png` (cheia, vazia), `chave.png`, `caixa.png`, `feno.png` em `assets/sprites/arte/` (`tools/arte/itens.py`) | flor e estrela são as originais com o dobro de detalhe e contorno de 1 px (a flor perdeu o brilhinho solto); chave, caixa e feno são os desenhos que o jogo fazia em código, no dobro. O coração continua sendo o original, que já estava na grade |
| Inimigos comuns | `raposa.png` (6 quadros de trote), `jacare.png` (4 nadando + 2 de mordida), `gaviaozinho.png` (6 de voo + 1 de rasante), `aguia.png` (6 de voo + 1 de mergulho) em `assets/sprites/arte/` (`tools/arte/inimigos.py`) | simples como o pato e um pouco maiores que ele (águia bem maior); aves quadradas com asas em degraus que seguem a batida, pernas recolhidas no voo; raposa com as quatro pernas de coxa e meia escura; jacaré verde-água com quatro pernas, cauda ondulando e dentes presos às mandíbulas. Revisados depois de uma avaliação com 20 agentes. A máscara de colisão continua do tamanho da do pato |
| Coração, água e bloco | `coracao.png` (cheio, vazio), `agua.png` (4 quadros), `bloco.png` (`tools/arte/lote_base.py`) | coração em degraus de 2 px (HUD e vida extra); água com espuma que anda; bloco de terra com grama para paredes e chão escondido |
| Chefes | `chefe_jacare.png` (11 quadros de 64x64: nadando, saltando, mordida em 3 aberturas, dor de dente), `chefe_gaviao.png` (13 quadros: voo, grito, mergulho, investida, atordoado) (`tools/arte/chefes.py`) | 2 blocos no jogo (32 px); o gavião usa a mesma construção das aves comuns; a cor de raiva da etapa 2 e o piscar do aviso vêm do código (tinta por cima da arte) |
| Cutscene | `pata.png` (11 quadros: parada, andando, feliz), `ninho.png` (`tools/arte/cutscene_arte.py`) | a Pata é o pato aprovado com laço rosa, cílios e bochecha; topo da torre montado com o tileset de pedra; sol, montanhas e nuvens dos fundos; corações com a arte do HUD |
| Objetos | `porta.png`, `placa.png`, `saida.png`, `checkpoint.png`, `cipo.png`, `pedra_cai.png`, `vento.png`, `dica.png`, `seta.png`, `junco.png`, `brilho.png` (`tools/arte/objetos.py`) | porta em peças (topo, meio, base) com fechadura por cima; placa de pressão solta/apertada; bandeiras tremulando; cipó em trechos; pedra inteira/rachada; lufadas de vento; placas de madeira; juncos; brilho de coletar. O pilar dos lagos usa o tileset de pedra |
| Fonte | `assets/sprites/arte/fonte.png` + `scripts/interface/fonte_meta.gd` (gerados por `tools/arte/fonte.py`) | maiúsculas de 7 px, traço grosso e arredondado, largura proporcional; acentos em cima da letra inteira (a letra acentuada tem o mesmo tamanho das outras). Usada em todos os textos (`scripts/interface/pixel_font.gd`) |

**Geradores atuais:** `tools/arte/revisao_NN_*.py` (01 pato, 02 inimigos, 03 itens, 04
decoração, 05 chefes, 06 mecanismos, 07 água, 08 cutscenes e Pata, 09 bichos da fazenda, 10 UI,
11 fundos e escadas do tileset de grama, 12 ambiente), conferidos por
`tools/arte/verifica_arte.py`. O `revisao_08` usa os PNGs do pato: rode depois do `revisao_01`.
Os geradores antigos (`pato16.py`, `pato.py`, `tileset.py`, `tileset_novos.py`, `cenario.py`,
`fundos.py`, `pedra.py`, `itens.py`, `inimigos.py`, `lote_base.py`, `chefes.py`,
`cutscene_arte.py`, `objetos.py`, `animais.py`, `fazenda.py`, `portais.py`, `torre_rei.py`,
`escadas.py`) continuam na pasta porque os `revisao_*.py` importam funções deles; veja no
[README](README.md#arte) quais não devem rodar com `--salvar`. `estilo.py` e o pacote `pixelkit/` são a
base comum; `gif_jogo.py` faz GIFs a partir de quadros gravados por `tests/gif_fundo.tscn`.
Cada sprite novo só entra
no jogo depois de aprovado; o pé do pato fica apoiado sobre a borda do chão (o contorno de baixo
do pato é desenhado por cima da borda do terreno).

### Menus e textos (25/11/2026)

- **Menu inicial:** cenário vivo (chão do tileset novo, moinho, árvore, o pato novo passeando e
  pulando quando a seleção muda) e título grande. Botões conforme o progresso (desde
  28/11/2026): instalação nova = JOGAR, OPÇÕES, SAIR; com progresso = CONTINUAR, NOVO JOGO
  (apaga tudo, com confirmação NÃO/SIM), OPÇÕES, SAIR; **FASES só aparece depois de zerar o
  jogo**. JOGAR e NOVO JOGO começam pela cutscene inicial. CRÉDITOS e CONTROLES (troca de
  teclas) ficam em OPÇÕES.
- **Botões e painéis:** arredondados, com sombra; o selecionado fica amarelo com uma florzinha
  pulando ao lado. Vale para pausa, fase concluída, fim de jogo, fases e opções.
- **Nomes das fases** na lista (`Game.fases.lista`, desde a reforma da torre): A FAZENDA
  (tutorial), O CAMINHO, O BREJO, O JACARÉ GIGANTE, O CORREDOR DO REI, A SALA DO TRONO,
  A ESCADARIA, VENTO FORTE, O POÇO ALTO, O TOPO DA TORRE.
- **Textos reescritos:** mais curtos e diretos, em tom amigável (dicas das placas, controles,
  opções, resultado da fase, fim de jogo e créditos).

### Editar a arte à mão (ajuste fino)

Toda a arte nova fica em `assets/sprites/arte/` como **PNG em 1:1** e pode ser aberta em qualquer
editor de pixel art (Aseprite, LibreSprite, Piskel; no Photoshop/GIMP use interpolação "vizinho mais
próximo"). Salvou, o Godot reimporta sozinho e o jogo já mostra a mudança.

1. **Não mude o tamanho do arquivo nem a ordem dos quadros.** As tiras são quadros lado a lado do
   mesmo tamanho, 16 por animação (medidos nos PNGs atuais):

   | Arquivo | Quadro | Quadros | Animações (16 cada) |
   |---|---|---|---|
   | `pato_*.png` | 16x16 | 16 por arquivo | uma por arquivo |
   | `pata.png` | 16x16 | 96 | parada, andando, feliz, agarrada, recebe, pulo alegre |
   | `raposa.png` | 23x17 | 32 | trote, derrota |
   | `jacare.png` | 32x14 | 48 | nado, mordida, derrota |
   | `gaviaozinho.png` | 27x29 | 64 | voo, rasante, grito, derrota |
   | `aguia.png` | 37x37 | 96 | voo, mergulho, bico preso no chão, grito, bico preso na parede, derrota |
   | `chefe_jacare.png` | 88x36 | 112 por linha, 5 linhas (uma por estágio de dano) | nado, salto, mordida, preso no tronco, dano, desmaio, desmaiado (`revisao_32_jacare.py`) |
   | `chefe_gaviao.png` | 48x48 | 192 por linha, 5 linhas (uma por estágio de dano) | 12 blocos (voo, grito, mergulho, investida…; lista em `gaviao_chefe.gd`) |
   | `galinha.png` / `ovelha.png`, `porco.png` / `vaca.png` (e `_fala`, `_susto`) | 16x16 / 24x16 / 32x24 | 16 | uma por arquivo |
   | `flor`, `agua`, `agua_corpo`, `brilho`, `cipo`, `chave`, `chave_dourada`, `vida` | 16x16 | 16 | uma |
   | `cenario/portal_*.png` | 64x64 | 16 | uma (fora de uso: o fim de fase é a placa `seta.png`) |
   | `seta.png` | 20x24 | 16 | placa de saída balançando, 13 silhuetas diferentes (`revisao_16_placa.py`) |
   | `cenario/estrada.png` | 16x16 | 4 blocos parados | topo de terra batida do fim das fases ao ar livre (`revisao_16_estrada.py`) |
   | `porta_trono_grande.png` | 64x96 | 16 | fechada, fechadura soltando, abrindo |

   Os tilesets (`tileset_grama.png` 64x160 = 4x10, `tileset_pedra.png` 64x192 = 4x12) têm blocos de 16 em
   posições fixas (o jogo escolhe cada bloco pela posição no arquivo); a linha 9 tem as escadas
   (bloco 0 sobe para a direita, bloco 1 sobe para a esquerda). Pintar dentro de cada quadro pode
   à vontade. Use só as cores da Endesga 32 (`python tools/arte/verifica_arte.py` confere).
2. **Fundo transparente e cores cheias:** nada de pixel meio transparente, suavização ou pincel
   macio (vira borda borrada no jogo).
3. **Cuidado com os geradores.** Os geradores antigos que gravam pelo `pixelkit` guardam a
   impressão de cada arquivo que gravaram em `tools/arte/gerados.json`; se o PNG foi mexido
   depois, avisam `PROTEGIDO: ... foi editado à mão` e não sobrescrevem (`--forcar` troca todos
   pela versão do gerador, `--forcar=nome1,nome2` só os listados). **Os `revisao_*.py`, que são a
   fonte atual, NÃO respeitam essa proteção:** com `--salvar` eles regravam o PNG por cima da sua
   edição sem avisar. O caminho é **fazer commit antes de rodá-los** e, depois, conferir com
   `git diff` (e voltar o que precisar). Sem `--salvar`, os geradores só fazem prévias em
   `tools/arte/saida/`.
4. Se mudar a pose a ponto de mexer onde os pés ou o centro ficam, me avise: a origem de cada
   sprite (o ponto que encosta no chão) está no código (`ART_ORIGIN` / `PIVO`).

Os sprites originais do GameMaker que os geradores usam como referência ficam em
`tools/arte/originais/`.

### Padrão para exportar
- PNG em **tira horizontal** (todos os quadros lado a lado), fundo transparente, em 1:1, em
  `assets/sprites/arte/`.
- O personagem deve **ocupar o quadro**, com uma folga pequena (1 ou 2 px) nas bordas.
- **Origem:** para quem anda no chão, o meio da base (os pés); para quem voa ou nada, o centro.
- **Tileset:** 64x160 (4x10 blocos de 16; linha 9 = escadas: bloco 0 sobe para a direita,
  bloco 1 sobe para a esquerda), na mesma ordem do `tileset_grama.png`.
- Para cada sprite, anote **quantos quadros** e o **FPS**; o resto eu configuro (origem, animações).
- O jogo amplia a arte com filtro "vizinho mais próximo": os pixels ficam nítidos em qualquer
  resolução.

### O que desenhar, na ordem em que as fases vão precisar

**Histórico:** tudo desta lista já tem arte nova, inclusive o pato escalando
(`pato_escalando.png`) e nadando (`pato_boiando.png`, `pato_nadando.png`,
`pato_mergulhando.png`). A tabela é o pedido original, na grade antiga de 32 px e com menos
quadros; os tamanhos e quadros atuais estão em "Editar a arte à mão".

| Para | Sprite | Tamanho | Quadros |
|---|---|---|---|
| Geral | pato (parado, correndo, pulando, caindo, dano, morte) | 32x32 | 4 + 6 + 1 + 1 + 2 + 4 |
| Geral | pato escalando o cipó | 32x32 | 2 |
| Geral | flor, coração (vida extra) | 32x32 | 4 / 1 |
| Geral | bandeira de checkpoint (apagada, acesa) e bandeira de saída | 32x64 / 32x96 | 1–2 / 2–4 |
| Tutorial | tileset da fazenda (terra, grama) | 128x288 | — |
| Tutorial | moinho (pás girando) | conforme o desenho | 8 |
| Tutorial | celeiro, cerca, árvore, arbusto, junco (decoração) | conforme o desenho | 1 |
| Tutorial | fardo de feno | 32x32 | 1 |
| Tutorial e Fase 1 | raposa (andando) | 32x32 | 4–6 |
| Fase 1 | caixa de madeira | 32x32 | 1 |
| Fase 1 | placa de pressão (solta, apertada) e porta (fechada, com fechadura) | 32x32 / 32x96 | 2 / 2 |
| Fases 2–3 | pato nadando (boiando / mergulhando) | 32x32 | 2–4 cada |
| Fases 2–3 | água (superfície e fundo, animada) | 32x32 | 4 |
| Fases 2–3 | jacaré comum (nadando, mordendo) | 32x32 | 4 + 3 |
| Fase 3 | jacaré gigante (nadando, saltando, mordendo, dor de dente) | 64x64 | 4 + 2 + 3 + 2 |
| Fases 4–8 | tileset de pedra da torre | 128x288 | — |
| Fases 4–8 | fundo: parede de tijolos com janelas e tochas | 128x128 | 1 (+ tochas 3) |
| Fases 4–8 | chave (brilhando) | 32x32 | 2–4 |
| Fases 4–8 | gaviãozinho (voo, grito, rasante) | 32x32 | 4 + 1 + 2 |
| Fases 4–8 | águia (voo, grito, mergulho, bico preso) | 32x32 | 4 + 1 + 2 + 2 |
| Fases 6–8 | pedra que cai (inteira, rachada) | 32x32 | 2 |
| Fases 6–8 | vento (listras) | 32x32 | 3–4 |
| Final | gavião chefe (voo, grito, mergulho, investida, atordoado, dano) | 64x64 | 4 + 2 + 2 + 2 + 3 |
| Cutscene | Pata (parada, andando, pulinho) | 32x32 | 3 + 4 + 2 |
| Cutscene | céu de pôr do sol com sol e montanhas, topo da torre, ninho | 1024 de largura / 32x32 | 1 |

**Alternativa:** pacotes de pixel art prontos (itch.io etc.) aceleram, mas como o jogo tem licença
proprietária, só servem pacotes com licença que permita uso comercial. Confira a licença de cada um.

## Ambientação e conteúdo

### Feito em 25/11/2026
- **Câmera** um pouco mais afastada: mostra 384x216 do mundo (20% a mais que antes).
- **Partículas:** poeira ao correr, pular e pousar; anel de ar no pulo duplo; respingos ao cair na
  água e bolhas mergulhado; penas, pelo ou respingos ao derrotar inimigos; pedrinhas quando a pedra
  rachada cai ou o gavião bate na parede; brilho na chave, no checkpoint e na porta destrancada.
- **Vida no cenário** (montada sozinha em cada fase): tufos de grama, florzinhas e pedrinhas no
  chão, borboletas e folhas caindo das árvores (fazenda), libélulas (lago), musgo, entulho, teias,
  musgo pendurado e poeira flutuando na luz (torre). Pássaros distantes no céu, brilho das tochas e
  feixes de luz das janelas, brilhos e raios de luz na água.
- **Animações com mais quadros:** pato estica no pulo e achata no pouso; bandeira do checkpoint sobe
  e tremula ao ativar; chave girando; coração batendo; folhas do cipó, árvores, arbustos e juncos
  balançando; aves com 4 poses de asa; jacaré piscando, balançando a cauda e soltando bolhas; Pata
  andando em 4 quadros, piscando e batendo as asas de alegria (e do tamanho do pato).
- **Posições corrigidas:** paredes no meio dos lagos viraram pilares de pedra com musgo (antes eram
  colunas de terra com grama no topo); placas, juncos, árvore, cerca e arbusto que se sobrepunham
  foram afastados; a moldura fora da sala não aparece mais com a câmera afastada.

### Assets que faltam
- **Música:** ✅ feita em 13/12/2026 (`tools/audio/musica.py`, uma trilha por ambiente e
  situação; ver o PLANO.md). Pode ser trocada por música composta à mão: basta gravar um WAV com o
  mesmo nome em `assets/audio/musica/`.
- **Efeitos sonoros:** ✅ refeitos em camadas (`tools/audio/efeitos.py`, 13/12/2026).
- **Som ambiente:** ✅ fazenda, brejo, torre e vento (`tools/audio/ambiente.py`, 13/12/2026).
- **Interface:** ✅ ícone de cada fase na seleção de fases (`revisao_36_icones_fases.py`).

### Ideias para mais conteúdo (feitas em 13/12/2026, ver "Ajustes e ideias extras")
- **Pena dourada secreta** em cada fase (em áreas escondidas, atrás de paredes falsas), liberando
  um extra (chapéu para o pato, galeria de artes ou uma cena a mais).
- **Medalha por tempo** em cada fase (contra-relógio).
- **Hora do dia:** manhã na fazenda, tarde no lago, anoitecendo na torre (combina com o pôr do sol
  do final).
- **Clima:** chuvinha no lago, folhas voando nas fases de vento.
- **Bichos amigos** dando dicas no lugar de algumas placas (um sapo no lago, uma coruja na torre).
- **Mais inimigos:** cobra na fazenda, corvo na torre (da família das aves de rapina, como pediu o roteiro).

## Ordem de construção

Cada fase vira uma entrega jogável, com a mecânica dela feita logo antes:

1. ✅ **Tutorial novo** (fazenda/moinho, com arte provisória) e **Fase 1**: os dois só usam mecânicas que já existem.
2. ✅ **Nado + jacaré comum → Fase 2**, e depois **mini-chefe jacaré → Fase 3**.
3. ✅ **Chave + aves de rapina → Fases 4 e 5**.
4. ✅ **Vento + plataformas que caem → Fases 6, 7 e 8**.
5. ✅ **Chefe gavião → Fase Final**, e depois **cutscene com a Pata**.
6. ✅ Arte provisória trocada pela definitiva (26/11/2026).
7. ✅ História do pato: cutscene inicial, placas narrando, fazenda com bichos (27/11/2026).
8. ✅ Reforma da torre (28/11/2026): escadas, portais de fim de fase, Corredor do Rei, Sala do
   Trono com o duelo e a chave dourada, porta grande no Topo da Torre (ver "Reforma da torre").
9. ✅ Revisão geral da arte (28/11/2026): `revisao_01` … `revisao_12`, 16 desenhos distintos por
   animação.
10. Falta o ajuste geral de dificuldade e de pontuação (passos 1 a 5 usam a numeração antiga
    das fases).

## Ainda para confirmar

| # | Pergunta |
|---|---|
| C1 | ✅ Sem fôlego: perde 1 coração e volta à superfície (ou ao checkpoint, se houver parede em cima). |
| C2 | ✅ Jacaré comum: pode ser pisado na superfície; mergulhado, não. |
| C3 | ✅ "5 hits em cada mini-boss": por enquanto só o jacaré; ainda virão novos chefes. |
| C4 | ✅ Aves da torre: gaviãozinho e águia servem — a torre é infestada de aves caçadoras a serviço do Rei Gavião. |
