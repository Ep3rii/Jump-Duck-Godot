# Jump Duck — versão Godot 4

Conversão do projeto GameMaker `Jump Duck` para **Godot 4.8** (renderer Compatibility).

**Jogar:** baixe a versão para Windows ou Android na página de
[releases](https://github.com/Ep3rii/Jump-Duck-Godot/releases).

Abra a pasta no Godot (`project.godot`) e rode com F5. Na primeira abertura o editor importa
as imagens e os sons sozinho.

## Controles

Teclas padrão (`TECLAS_PADRAO` em `scripts/nucleo/game/mapa_teclas.gd`). Cada ação tem 2 teclas, que podem ser
trocadas em **OPÇÕES → CONTROLES** (PADRÃO volta às de fábrica). ESC (pausa/voltar) e ENTER
(confirmar) são fixos e não aparecem na troca.

| Ação | Teclado | Controle |
|---|---|---|
| Mover | Setas ou A / D | direcional ou analógico esquerdo |
| Pular (pulo duplo) | Espaço ou K | A |
| Pegar / arremessar caixa | X ou J | X ou Y |
| Pousar caixa na frente | Baixo + X/J | baixo + X/Y |
| Olhar para cima / para baixo | parado no chão, segure Cima (↑/W) ou Baixo (↓/S); segurando um pouco, a câmera vai junto | direcional ou analógico |
| Conversar com os bichos da fazenda | Cima perto do bicho | cima |
| Nadar | boia sozinho; Baixo mergulha (fôlego de 5 s, bolhas no HUD); pular sai da água | — |
| Pausar | P ou Esc | Start ou Back |
| Menus | Setas/W/S, Enter, Espaço ou K, mouse; Esc volta | direcional, A ou Start |

No celular aparecem controles de toque (direcional, A = pular, B = pegar, pausa em cima;
`scripts/interface/toque.gd`).

### Teclas de depuração (só rodando pelo editor / build de debug)

| Tecla | Efeito |
|---|---|
| F1 | Liga/desliga invencível (aparece "TESTE: INVENCÍVEL" no canto) |
| F2 | +1 vida |
| F3 | Recomeça a fase |
| F4 | Conclui a fase na hora |

## Regras do jogo

- A fase termina ao passar pela **saída**: a placa de madeira com seta. O pato para de
  obedecer e anda sozinho para a frente até sair da tela (a câmera para no limite da sala, o
  relógio para; ~2-3 s). A fase seguinte começa com ele entrando andando pela borda da tela até
  o ponto inicial. Perto do fim das fases ao ar livre o chão das últimas
  colunas se mistura com o da próxima. As flores valem pontos (até 50); o tempo vale
  o resto (até 50): cheio até o tempo-alvo da fase (`Pontuacao.TEMPOS_ALVO`, de 130 s na Fazenda a
  390 s no Topo da Torre) e zero em 3× o alvo. 90+ = 3 estrelas, 60+ = 2.
- **Escadas** (blocos diagonais, linha 9 dos tilesets) sobem e descem andando, sem pular.
- **Degraus finos** (torre, linha 10 do tileset de pedra) são de mão única: só seguram pisando
  por cima; por baixo e pelos lados o pato atravessa, e BAIXO + PULO em cima deles desce
  através. Os lances podem se cruzar (camadas `EscadasFrente` / `EscadasFundo`).
- **Pulo** (`SPD_PULO` -3,75 em `scripts/jogador/player/corpo_pato.gd`): o simples sobe 30 px (não vence 2 blocos sozinho),
  o duplo ~60 px (sobe 3 blocos, 4 não). `python tools/fases/alcance_pulo.py` mostra a tabela
  de alturas e vãos (com `--compara` lado a lado com o pulo antigo de 34/68 px).
- Encostar num inimigo tira 1 coração; pular em cima derrota (inimigos com `stompable`).
- Perigos (`perigo.tscn`) e cair para fora do mapa tiram 1 coração e levam ao último
  **checkpoint** ou ao início da fase. Os checkpoints são **invisíveis** (sem bandeira, som ou
  aviso; no editor aparece um retângulo verde) e cada um só é pego **uma vez**: voltar até um
  checkpoint anterior não o reativa, vale sempre o último pego. Recomeçar a fase os zera.
- Sem corações: FIM DE JOGO, e TENTAR DE NOVO devolve as vidas cheias e o pato reaparece no **último
  checkpoint** (ou no começo, sem checkpoint), sem recarregar a fase: o relógio e as flores pegas
  continuam. RECOMEÇAR (na pausa) volta a fase do
  começo, com flores, chaves, checkpoint e relógio zerados, mas mantém os corações que restam.
- Recorde e estrelas de cada fase, as fases liberadas, se o jogo já foi zerado e a chave
  dourada do Rei ficam em `user://jump_duck_save.cfg`. Menu principal: JOGAR
  (abre o mapa da aventura, com as flores, a pena, o tempo e as estrelas de cada fase), OPÇÕES e
  SAIR. OPÇÕES tem as abas TELA, SOM, CONTROLES e JOGO (tremor da câmera, créditos e apagar o
  progresso).
- **Álbum do Pato** (botão no mapa): penas douradas, medalhas de tempo, bichos encontrados e os
  chapéus. Cada chapéu é o prêmio de uma conquista: todas as penas, todas as medalhas, todas as
  fases sem se machucar ou todas as flores.
- **Caixas:** o pato empurra andando contra elas, sobe nelas, pega (X/J) e arremessa. A caixa
  arremessada derrota inimigos (no Rei Gavião ela **atordoa** e não tira vida). Caixa que cai
  para fora do mapa volta ao lugar inicial.
- **Placa de pressão:** fica apertada com o pato ou uma caixa em cima e liga seus `alvos`
  (portas e plataformas móveis).
- **Pato nunca preso:** a caixa arremessada pousa na cabeça dele em vez de o envolver, e
  `desencrave_pato.gd` o tira de dentro de qualquer sólido; sem lugar, a caixa volta ao início ou ele
  perde 1 vida e reaparece.
- **Cenário de fundo:** o jogo não tem parallax. O nó `Fundo` de cada fase (`fundo_fase.gd`) monta
  tudo em `TileMapLayer` parados no nível, com os TileSets de `assets/tilesets/fundo/`. O céu vem do
  `tema` da fase (`temas_fundo.gd`) e as nuvens, do clima dela (`ceu_fundo.gd`): soltas no tempo
  aberto, muitas com vento e um teto carregado, sem sol, na chuva.
- **Troca de cena:** só por `Game.transicao` (`transicao_salas.gd`): um pedido por vez, tela preta com o
  nome da fase e limpeza do que era da sala anterior.
- **Penas:** a faixa e a pausa mostram só as penas da fase aberta, a partir de 0 a cada entrada; o
  save guarda uma por fase, para o mapa, o álbum e o chapéu.
- **Caixa nunca se perde:** onde só se passa com caixa há uma guarda (`guarda_caixas.gd`, tabelas nos
  geradores): se ela para onde o pato não alcança, volta para o lugar de origem em 1 s.
- **HUD discreto:** os corações ficam sempre (e tremem 1 px ao perder vida, se o TREMOR estiver
  ligado); o contador de flores some depois de 4 s e volta ao pegar uma flor, com o pato parado ou
  na pausa. A pena dourada mostra uma faixa com as penas daquela fase (`faixa_pena_ui.gd`): a
  conta começa em 0 a cada entrada na fase; o total da aventura fica no mapa e no álbum.
- **Chave e porta trancada:** a chave vai para o bolso (aparece no HUD, embaixo dos corações);
  encostar numa porta com fechadura gasta 1 chave e abre a porta para sempre.
- **Chave dourada do Rei:** cai na Sala do Trono depois do duelo, fica no save, e a saída
  da Sala do Trono só leva adiante com ela.
- **Aves de rapina:** o gaviãozinho patrulha **baixo e devagar** (20 px acima do chão, só onde o
  chão embaixo da patrulha é reto; nas escadas e saídas de poço fica onde a cena o pôs), tem a
  vista curta e para a frente e **demora a avistar** (um "!" cresce em cima dele enquanto olha);
  avistou, dá a **investida** na hora, com a animação inteira (preparo, investida, recuperação),
  sem nunca entrar em parede, e volta devagar. Nenhum inimigo fica entre plataformas na
  diagonal. O corvo desce num rasante em U. Pisão ou caixa arremessada.
- **Vento:** áreas com riscos finos e transparentes empurram o pato (e caixas paradas) para o
  lado, **suave**: o empurrão cresce aos poucos até 0,5 px/quadro (`forca`, `aceleracao`) e
  some aos poucos ao sair; as rajadas ligam e desligam, e os riscos voltam um pouco antes de
  cada rajada. A **corrente de ar** para cima levanta o pato até o andar de cima, e dentro dela
  cair não machuca.
- **Pedra rachada:** treme quando o pato (ou uma caixa) pisa, cai depois de meio segundo e volta
  para o lugar uns 3 segundos depois.
- **Chefe gavião (O Topo da Torre):** paira no alto e ataca em sequências de mergulhos; no fim de
  cada sequência desce até uma parede e atravessa a arena rente ao chão (pule por cima ou suba
  num **meio-bloco**, as plataformas finas de mão única da arena) até bater na parede do outro
  lado e ficar **atordoado**. O **pisão** é o golpe (2 por vez no atordoado, 1 no meio de um
  ataque). A **caixa arremessada não tira vida: atordoa**. No voo, no aviso, nos mergulhos e na
  investida ele despenca e fica tonto no chão (ou num meio-bloco), a hora do pisão; depois de
  um atordoamento por caixa, outra caixa só o derruba quando ele voltar a atacar. São 2 etapas de
  5 golpes; na segunda ele fica mais rápido, mergulha mais vezes e deixa cair um coração. A
  câmera fica presa na arena durante a luta.

## Fases

Ordem e nomes de `Game.fases.lista` (`scripts/nucleo/game/lista_fases.gd`). O número do arquivo não é o da posição:
desde a fase1 ele fica um abaixo (a cena `fase4.tscn` é a 5ª fase).

| # | Fase (cena) | Conteúdo |
|---|---|---|
| — | Cutscene inicial (`scenes/cutscene_inicial.tscn`) | abre o jogo novo (JOGAR / NOVO JOGO): manhã na fazenda, o pato dá uma flor à Pata, o Rei Gavião a leva para a torre e o pato parte atrás dela (~38 s; Espaço, ou um toque na tela, passa cada fala). Termina no tutorial |
| 1 | A FAZENDA (`scenes/tutorial.tscn`) | 3264 px (`tools/fases/fase1_longa.py`), só as 2 placas da história: as mecânicas se aprendem pelo relevo, uma lição por trecho — murinho e degraus (pulo e pulo duplo), penhasco (descer pelos degraus), feno no paredão de 4, laguinho raso, pisar na raposa, carregar a caixa por cima do murinho até o outro paredão, arremessar na raposa do cercado e a lombada da última flor; os bichos comentam, mas nunca dizem tecla nem solução; 6 flores, sem placa de pressão, porta nem chave (só na torre) |
| 2 | O CAMINHO (`scenes/fase1.tscn`) | 9696 px em quatro trechos (`tools/fases/caminho_longo.py`), sem placa nem águia: **estrada** (raposas, buracos, um atalho de lajes e a **carroça**, `carroca.gd`, que o pato empurra ladeira abaixo e vira degrau numa vala larga demais para pular), **bosque** (vale com caminho alto e baixo, ziguezague de lajes sobre um laguinho, clareira, a **toca das raposas** em três andares com luz pelos buracos do teto, a subida por dentro de uma **árvore oca** e o muro de 4 com uma caixa), **ponte quebrada** (vão sem fundo, pilares, 5 plataformas móveis e três **tábuas penduradas que balançam**, `lustre.gd`) e **beira do brejo** (cobras, muro de 5 com duas caixas empilhadas, lagoa e a **lama funda**, `lama_funda.gd`, que só atrasa); 10 flores, 8 checkpoints. O chão vai de grama a grama úmida e lama, e o fundo, do caminho ao brejo |
| 3 | O BREJO (`scenes/fase2.tscn`, 9088 px) | aprende a nadar, em quatro trechos: **margem** (lago raso, troncos e o primeiro jacaré), **raízes de mangue** (mergulhos cada vez maiores e o túnel que pede as **bolhas de ar**, `coluna_de_bolhas.gd`, que devolvem o fôlego), **aldeia de palafitas** (passarelas, tábuas podres, a **canoa a remo**, `canoa.gd`, a chave do portão e a caixa que boia até o barranco) e **canal escuro** (caverna em penumbra, sem chuva, com um braço fundo só de bolhas); um sapo conta a história da aldeia |
| 4 | O JACARÉ GIGANTE (`scenes/fase3.tscn`, 9280 px) | o brejo tem dono, e ele caça o pato: **território** (rastros, a sombra que só passa e dois lagos em que ela procura o pato, `cacada_jacare.gd`: só as **moitas de juncos**, `moita_juncos.gd`, escondem), **aqueduto em ruínas** em dois níveis (a caixa está embaixo e sobe pelo elevador até a torre partida), **travessia** (quatro lagos só de troncos: bolhas, tremor e a bocada; a **estacada** do último, `estacada.gd`, só cai com duas bocadas), **covil** sem chuva (dois mergulhos, a galeria de cima e **jacarés dormindo**, `jacare_dormindo.gd`) e a arena do **jacaré gigante** (mini-chefe, 5 pisões) |
| 5 | O CORREDOR DO REI (`scenes/fase4.tscn`, 6400 x 720 px) | gerada por `tools/fases/corredor_longo.py`: começa na lama do brejo e entra na torre em quatro trechos: **portaria** (chave no ressalto, porta trancada e a segunda chave no fundo do **porão**), **biblioteca** em três andares e um sótão (**estantes sobre trilhos**, `estante_deslizante.gd`: o pato empurra, elas ficam onde ele deixou e viram degrau, passagem e ponte; duas caixas empilhadas levam ao sótão), **salão dos lustres** (ida por baixo, volta por cima até a **alavanca**, `acionador_toque.gd`; os lustres, `lustre.gd`, são só plataformas; depois a **grade levadiça** que segura 4 s) e **antecâmara** em dois andares (a caixa de cima cai na placa que segura a grade de baixo); gaviõezinhos |
| 6 | A SALA DO TRONO (`scenes/fase5.tscn`, 6400 x 688 px) | gerada por `tools/fases/trono_longo.py`: **banquete** em três andares (mesas, mezanino e galeria, com lajes soltas e plataformas móveis), **adega** em ziguezague (desce três andares e sobe pelo outro lado; os barris viram nas paredes e seguem de andar em andar, `lancador_barris.gd`/`barril_rolando.gd`: 1 coração, empurrando e derrubando; só eles quebram os **muros frágeis**), **claustro** a céu aberto com garoa e três tanques (`acionador_toque.gd` enche e esvazia, `tanque_agua.gd`; a fonte só se cruza mergulhando e, vazia, abre o túnel; o Rei passa e provoca) e **antessala** com a chave na galeria de retratos; no fim, o **duelo breve** com o Rei Gavião: só mergulhos, tonto depois de cada um (o pisão também vale no meio do mergulho), 5 golpes. Ele deixa cair a **chave dourada** (fica no save) e voa para o topo; a saída só leva adiante com ela |
| 7 | A ESCADARIA (`scenes/fase6.tscn`, 640 x 3792 px) | gerada por `tools/fases/escadaria_longa.py`, de baixo para cima: **pé da torre** (escadas vai-e-volta de degraus finos, BAIXO + PULO desce, e passarelas com pedras que caem), **poço dos contrapesos** (`contrapeso.gd`: o prato pesado desce e ergue o outro; a caixa pesa mais que o pato), **casa do relógio** (`roda_relogio.gd`: rodas com estrados de mão única levam ao andar de cima ou cruzam os fossos) e **campanário** (`sino.gd`: depois de balançar em silêncio, a badalada derruba as pedras soltas e empurra o pato, sem tirar coração); gaviõezinhos e dois corvos, sem águia |
| 8 | VENTO FORTE (`scenes/fase7.tscn`) | gerada: torre vertical em zigue-zague (960 x 3072), em quatro trechos: as **janelas com venezianas**, em que a alavanca escolhe por onde o vento sopra; a **muralha** a céu aberto, de noite, em que o vendaval empurra para trás e só as ameias abrigam; o vão dos **cestos** do cabo, que só andam na rajada; e a **chaminé** de tubos de vento que se alternam, com pedras soltas. Quem cai do lado de fora perde 1 coração num telhado e volta por uma escada curta; gaviões e corvos |
| 9 | O POÇO ALTO (`scenes/fase8.tscn`) | gerada: poço vertical (960 x 2944) que enche, e a **água leva o pato para cima**. No **fundo seco** a chave fica nas galerias e abre a casa do registro; girado, a água sobe e as **galerias alagadas** se atravessam a nado, com bolsões de ar no teto e outro registro atrás de uma grade; depois a bica enche os **baldes** que erguem o pato e move a **roda d'água**; o último registro solta a **cheia**, que sobe atrás do pato (alcançado, ele boia; o perigo é o fôlego debaixo de uma laje). As caixas boiam, as tochas cobertas apagam e as aves vão embora; a água nunca desce. No alto o Rei provoca e o pato sai andando |
| 10 | O TOPO DA TORRE (`scenes/fase_final.tscn`) | gerada por `tools/fases/topo_longo.py` (8848 x 576 px), a céu aberto numa tarde sombria: o pato solta as aves que o Rei prendeu, e o **bando vira caminho**. **Terraço** (a caixa jogada quebra o cadeado da gaiola, `gaiola_presa.gd`; o bando, `bando.gd`, faz a ponte ou leva o pato), **telhados** (o Rei caça o pato, `rei_cacador.gd`: a sombra avisa 1 s antes, o mergulho tira 1 coração e fura as **telhas podres**, `telhado_fraco.gd`, que dão nos sótãos; debaixo de um beiral o pato está a salvo), **viveiro real** (três trancas em qualquer ordem abrem a grade e o teto), **revoada** (três travessias sobre dois bandos; o Rei espanta o que ele marcar) e a arena aberta do Rei Gavião, com a mesma luta; depois da vitória, a placa leva ao final |
| — | Cutscene final (`scenes/cutscene_final.tscn`) | botão VER O FINAL na tela de vitória do Topo da Torre e, depois dela, no mapa: no topo da torre o pato encontra a Pata, os dois olham o pôr do sol e as aves soltas passam ao fundo; termina em "FIM" e nos créditos (Espaço, ou um toque na tela, passa cada fala) |

O roteiro e o histórico das decisões das fases estão em [ROTEIRO_FASES.md](ROTEIRO_FASES.md).

## Arte

A arte nova fica em `assets/sprites/arte/`, em PNG **1:1** (dá para editar à mão em qualquer
editor de pixel art; veja "Editar a arte à mão" no [ROTEIRO_FASES.md](ROTEIRO_FASES.md#arte)).
A regra é **pixel art 16x16** (1 pixel do arquivo = 1 pixel do jogo) na paleta **Endesga 32**:
blocos e entidades pequenas em **16x16**, chefes maiores (jacaré 88x36, gavião 48x48), e
toda animação com 16 quadros **realmente diferentes**. Contorno de 1 px por família: `262b44`
pato e Pata, `3e2731` bichos/inimigos/itens/objetos, `193c3e` vegetação, `181425` pedra da
torre e molduras (constantes `CONTORNO_*` em `tools/arte/pixelkit/contorno.py`). A janela desenha em
alta resolução (`stretch mode` = `canvas_items`).

**Revisão de arte (fonte atual):** as peças refeitas na revisão saem dos scripts
`tools/arte/revisao_01_pato.py` … `revisao_12_ambiente.py` (pato, inimigos, itens, decoração,
chefes, mecanismos, água, cutscenes, bichos, UI, fundos, ambiente) — rode `python
tools/arte/revisao_NN_*.py --salvar` para regravar. Cuidados:

- Os `revisao_*.py` gravam o PNG direto, **sem a proteção do `tools/arte/gerados.json`**: uma
  edição feita à mão na peça é perdida sem aviso. **Faça commit antes de rodá-los** (assim dá
  para comparar e voltar com o git).
- O `revisao_08_cutscene.py` monta o casal e as versões "poente" a partir dos PNGs do pato
  (`pato_parado`, `pato_correndo`, `pato_entrega`): ele **depende do `revisao_01_pato.py`** e
  deve rodar **depois** dele sempre que o pato mudar.
- Scripts antigos — **não rode com `--salvar`** sem conferir:
  - `pato16.py`, `inimigos.py`, `itens.py`, `objetos.py`, `cenario.py`, `fundos.py`,
    `lote_base.py`, `chefes.py`, `cutscene_arte.py` e `tileset_novos.py` gravariam as versões
    velhas. Com `--salvar` eles só avisam "substituído por revisao_NN…" e não gravam nada;
    para forçar a versão velha é preciso `--salvar --antigo`.
  - `animais.py`, `fazenda.py`, `portais.py` e `torre_rei.py` ainda gravam as peças que só
    existem neles, mas pulam (avisam `PULEI`) as que hoje são de um `revisao_*.py` (lista
    `OBSOLETOS` no fim de cada um).
  - `escadas.py --salvar` refaz só a linha 9 (escadas) do `tileset_pedra.png`; a escada do
    tileset de grama é do `revisao_11_fundos.py`. Ele corta a folha em 10 linhas: depois dele,
    rode `revisao_13_tiles.py --salvar` (refaz as linhas 10, degraus finos, e 11, piso com
    tapete; a folha volta a 64x192).
  - `pato.py` (pato anterior) e `pedra.py` (grava a folha de pedra 4x9, **sem** a linha das
    escadas; se rodar, rode `escadas.py --salvar` depois) também regravam peças em uso.
- Os geradores que usam o `pixelkit` (os antigos) respeitam o `gerados.json`: se o PNG foi
  editado à mão, avisam `PROTEGIDO` e não sobrescrevem. `--forcar` troca todos pela versão do
  gerador; `--forcar=nome1,nome2` só os listados (nome sem `.png` ou caminho relativo a
  `assets/sprites/arte/`, ex.: `--forcar=raposa,cenario/celeiro`).
- Para conferir tudo: `python tools/arte/verifica_arte.py` (paleta, alfa, quadros distintos e
  contorno de cada PNG; `--so-reprovados`).
- Peças do 4º pedido de 28/11/2026: `revisao_32_jacare.py` (jacaré gigante 88x36, boca longa e a
  mordida presa no tronco), `revisao_33_gaviaozinho.py` (investida do gaviãozinho e o vento
  fino), `revisao_34_torre_decor.py` (14 peças de decoração da torre em `cenario/`) e
  `revisao_35_portao_frente.py` (frente do portão do topo e o muro; rode depois do
  `revisao_30_portao.py`, porque a frente é copiada do fundo).

## Música (`tools/audio/`)

Treze trilhas chiptune originais, sintetizadas em Python puro e gravadas em laço sem emenda
(`assets/audio/musica/<nome>.wav`, 22050 Hz, mono):

| Trilha | Onde toca |
|---|---|
| `menu` | menu principal |
| `fazenda` | A Fazenda (tutorial) |
| `caminho` | O Caminho |
| `brejo` | O Brejo e O Jacaré Gigante (fora da luta) |
| `torre_calma` | Corredor do Rei |
| `torre` | Sala do Trono |
| `torre_tensa` | Escadaria e Vento Forte |
| `poco` | O Poço Alto e O Topo da Torre (fora da luta) |
| `chefe` | lutas (a arena troca ao fechar e volta ao vencer ou ao reiniciar) |
| `chefe_2`, `chefe_3` | camadas da luta, por cima de `chefe`: entram conforme o chefe perde vida (`camadas_luta.gd`) |
| `inicial` | cutscene inicial |
| `final` | cutscene final e os créditos depois dela |

A música de cada fase está em `ListaFases.MUSICAS`; a troca (com fade) é
`Game.audio.tocar_musica(nome)`. A música tensa do clímax da fase 9 continua sintetizada no jogo
(`scripts/nucleo/musica_tensa.gd`). As partituras ficam em `tools/audio/musica_partes/trilhas_*.py`;
`python tools/audio/musica.py [nome ...] --salvar` regrava. Para usar uma música composta à mão,
grave um WAV com o mesmo nome por cima.

**Efeitos** (`tools/audio/efeitos.py` → `assets/audio/efeitos/<nome>.wav`): os 51 sons do jogo
em camadas (tom com curva, ruído filtrado, corpo grave nos impactos, brilho nos itens), com os
mesmos nomes de `scripts/nucleo/sfx.gd`; sem o WAV, o jogo volta à síntese simples de lá (menos os de `SO_GRAVADOS`, que só existem gravados):

- **Passos** (`passo_<chão>_1/2`): grama, lama, pedra, madeira e tapete, um a cada 30 px andados e um
  mais forte no pouso. Objeto em que o pato pisa informa o seu com `som_do_chao()`; blocos usam o
  tileset (`scripts/jogador/player/passos_pato.gd`).
- **Vozes** (`jacare_*`, `rei_*`): cada ataque de chefe tem o seu som de aviso.
- **Menu**: `select` (mover), `confirm` e `back` (voltar, NÃO e ESC), num barramento próprio.
- **Mergulho**: música e efeitos passam por um filtro passa-baixa (`abafador_agua.gd`).

**Som ambiente** (`tools/audio/ambiente.py` → `assets/audio/ambiente/<nome>.wav`, laços de 24 s,
baixinho no barramento SFX): `fazenda` (brisa e passarinhos), `brejo` (sapos, grilos, gotas),
`torre` (vento oco e goteiras com eco) e `vento` (alto da torre). Cada fase tem o seu em
`ListaFases.AMBIENTES`; menu e cutscenes ficam sem.

## Gerador de fases (`tools/fases/`)

- Cada fase longa tem o próprio gerador, com as peças comuns de `gerar_partes/` (convenções em
  [LEIAME.md](tools/fases/gerar_partes/LEIAME.md)). `python tools/fases/<gerador>.py` **reescreve**
  `scenes/<fase>.tscn` inteiro: mudança feita à mão no editor se perde na próxima geração (mude o
  desenho no script). Antes de gravar ele confere os caminhos de nó, se flores, itens, placas e o
  pato estão em cima de chão ou degrau (nunca flutuando nem enterrados) e se as tochas não encostam
  em tile. Com `--previa` ele só mostra o mapa em texto.
- O gerador emite: `Terreno` (chão, escadas sólidas, patamares finos, piso com tapete da linha
  11), as camadas `EscadasFundo`/`EscadasFrente` com os lances finos da linha 10
  (`Mapa.lance`, `Mapa.patamar`), tochas de parede (decoração `Tocha`, `Fase.tochas_auto`: uma
  a cada ~10 colunas, 40 px acima do piso, longe de itens, placas e portas), aberturas nas
  paredes para o pato entrar e sair andando, `entrada_andando`, a placa de saída a 120 px da
  borda direita e `tema` no `Fundo`; o chão do fim é o tapete
  até a borda (pedra com pedra).
- `corredor_longo.py`, `trono_longo.py`, `escadaria_longa.py`, `vento_longo.py`, `poco_longo.py` e
  `topo_longo.py` (partes em `<nome>_partes/`) montam `fase4` (O Corredor do Rei), `fase5` (A Sala do
  Trono), `fase6` (A Escadaria), `fase7` (Vento Forte), `fase8` (O Poço Alto) e `fase_final` (O Topo da
  Torre). As escadas vai-e-volta ficam em `fases_torre_partes/escadas.py`.
- `estender.py` (fim estendido e portais das outras fases) e `inimigos_extra.py` (inimigos a
  mais nas fases 7–9 e escadas de grama) são **migrações já aplicadas** às cenas; só rodam de
  novo com `--refazer`.
- Conferências (porte da física do `player.gd` em Python, sem abrir o Godot):
  `alcance_pulo.py` (alturas e vãos do pulo; também é módulo), `revalida_fases.py
  [tutorial|fase1|fase3|todas]` (passagens com caixa e plataforma e o caminho até a
  saída sem dano, com `revalida_pulos.py`), `revalida_torre.py` (fases da torre) e `confere_emendas.py` (paisagem, chão,
  porta e tapete nas 9 emendas entre fases). Os geradores também recusam gravar uma fase com um
  gaviãozinho patrulhando por cima de degrau (`Fase.conferir_gavioezinhos`); a decoração
  automática da torre vem de `enfeites_torre.py`.

## Laboratório de mecânicas

`scenes/laboratorio.tscn` tem uma de cada mecânica (caixa, placa e porta, raposa,
plataforma móvel, água, checkpoint, vida extra, saída). Abra a cena e rode com **F6**, ou entre
por JOGAR → LABORATÓRIO, no mapa da aventura (só em build de debug). Ele não grava recorde nem progresso.

## Testes automáticos

Jogam sozinhos, sem abrir janela: a fase de testes `scenes/testes/fase_teste.tscn` (o tutorial
original do GameMaker, mantido só para os testes), o laboratório e trechos de cada fase
do jogo (cada pulo, paredão, puzzle e inimigo que precisa ser possível, ou impossível, de passar).
Recomendado (relógio de física fixo em 60 quadros por segundo, como no jogo):

```
godot --headless --fixed-fps 60 --path . res://tests/test_runner.tscn
```

Bem mais rápido, a mesma bateria dividida em partes que rodam ao mesmo tempo (cada uma com a sua
pasta de save) e somadas no fim:

```
bash tests/roda_em_partes.sh
```

O código de saída é o número de falhas. Rode depois de
cada mudança na jogabilidade. Os testes usam arquivos de save próprios e não mexem no seu
progresso.

Para revisar o visual das telas sem jogar, este comando abre uma janela por alguns segundos e
salva uma captura de cada tela em `%APPDATA%\Godot\app_userdata\Jump Duck\screenshots\`:

```
godot --path . res://tests/screenshots.tscn
```

## Criando uma fase nova

1. Duplique `scenes/fase_base.tscn` (modelo vazio 640x360 com moldura, chão, jogador, câmera,
   fundo, saída e uma camada `TilesChao` com o TileSet `assets/tilesets/grama_solida.tres`,
   já marcado como sólido: é só pintar).
2. No nó raiz ajuste `room_size`; `level_id` pode ficar vazio (usa o nome do arquivo).
   `entrada_andando` = o pato entra andando pela borda da tela até o ponto inicial
   (`entrada_lado`: automático, pela esquerda ou pela direita; o trecho da borda até o ponto
   inicial deve ser chão plano). No `Fundo`: `tema` (o fundo da fase),
   `sobe` (tiles que os montes sobem numa fase alta), `celeiro` (onde ele aparece) e, se o fundo muda no
   meio da fase, `tema_do_fim` com `muda_entre` (dois x do mundo). Para o chão do
   fim se misturar com o da próxima fase, uma segunda camada `TerrenoSeguinte` (grupo
   `solid_tiles`, outro TileSet; o auto-tile emenda as duas) ou uma camada de enfeite
   `ChaoSeguinte` (fora do grupo, z -799: vira estrada de terra batida com os blocos de topo de
   `cenario/estrada.png`); os tufos e florzinhas do ambiente saem de cima das duas.
   `tools/fases/mescla_fim.py` faz isso nas fases feitas à mão (e o contrário no começo: a
   camada de enfeite `ChaoAnterior` continua a estrada do fim da fase anterior). A fase 2
   (`fase1.tscn`) é inteira uma transição: `mescla_fim.py` tipo `brejo` passa o chão de grama
   para grama úmida e lama do brejo; as cenas das fases 2 a 4 são montadas por
   `tools/fases/caminho_longo.py`, `brejo_longo.py` e `jacare_longo.py` (que chamam o `mescla_fim.py` no fim).
3. Acrescente a fase em `Game.fases.lista` (`scripts/nucleo/game/lista_fases.gd`), na ordem em que deve ser jogada,
   com o nome que aparece nas telas. O mapa da aventura e o botão PRÓXIMA FASE
   saem dessa lista.
4. Chão: nós `Block` **ou** um `TileMapLayer` no grupo `solid_tiles` cujo TileSet tenha a
   camada de *custom data* `solid` (bool) marcada nos tiles que são chão/parede. **Escadas:**
   linha 9 do tileset (bloco 0 sobe para a direita, bloco 1 sobe para a esquerda; *custom data*
   `rampa` = 1 / -1); o pato sobe e desce andando. **Degraus finos** (só no tileset de pedra):
   linha 10 (bloco 40 sobe para a direita, 41 para a esquerda, 42 patamar fino; *custom data*
   `fino` = true), de mão única (`solids.gd`: `hits()` os ignora; pato e caixa pisam com
   `hits_pe()` / `fino_em()`). Para lances que se cruzam, ponha cada lance num `TileMapLayer`
   próprio, no grupo `solid_tiles`, chamado `EscadasFrente` (desenha na frente do pato) ou
   `EscadasFundo` (atrás); andando num lance o pato só gruda nos degraus da mesma camada, e só
   sobe andando os lances que sobem no sentido em que ele anda (passa pelo pé de um lance que
   sobe para trás sem "escalar" os degraus).
   Linha 11: piso de pedra com tapete (44 ponta esquerda, 45 meio, 46 ponta direita, 47 meio
   sem enfeite), colocado à mão (o auto-tile não mexe nas linhas 9, 10 e 11).
5. Objetos prontos em `scenes/`: `saida` (obrigatória: a placa com seta; `direcao` =
   automático, direita ou esquerda; `exige_chave_rei` = só leva adiante com a chave dourada), `checkpoint`, `perigo` (área com
   `tiles_w`/`tiles_h`; invisível ou com aparência de água), `flor`, `vida` (coração extra),
   `raposa`, `caixa`, `placa` (ligue os `alvos`), `porta`, `plataforma` (deslocamento,
   velocidade, espera; desligue `ativa` para só andar com a placa),
   `dica` (placa com texto; `|` quebra a linha) e
   `decoracao` (moinho, celeiro, cerca, árvore, arbusto, seta de saída, junco, pilar, plantações,
   espantalho, trono, estandarte, tapete), `agua` (água nadável, desenhada translúcida na frente
   do pato; caixas boiam nela), `chave`, `porta` com `trancada` (abre com a chave),
   `portao_de_ferro` (o portão do fim da fase 9: de perfil, 3 por 10 blocos com a torre; gasta uma chave comum e fica aberto),
   `chave_rei` (a chave dourada; normalmente quem a solta é o
   `gaviao_chefe` com `duelo`), `gaviaozinho` (`alcance` da patrulha), `vento` (direção Direita/Esquerda/Cima, `forca`, `rajada` com
   tempos e `atraso`), `plataforma_cai` (pedra rachada; `tempo_tremendo`, `tempo_volta`),
   `gaviao_chefe` (limites da arena, `porta_entrada` que fecha na luta; `duelo`, `falas_inicio`,
   `falas_fim`), `jacare_chefe` (use `alvos_ao_derrotar` para abrir a porta da arena; todo
   inimigo tem esse campo) e `jacare` (vive numa `agua`; `comeca_mergulhado` alterna o ciclo
   entre jacarés). O `tema` do `Fundo` também
   escolhe a parede de cada andar da torre (com janelas e estandartes). Para as fases da torre use o
   TileSet `assets/tilesets/pedra_solida.tres` (mesma grade do de grama).
   Alturas de referência: pulo simples sobe ~34 px (2 tiles), pulo duplo ~68 px (4 tiles);
   5 tiles só com uma caixa embaixo; queda de 6 tiles (96 px) ou mais machuca.
6. Inimigo novo: script com `extends Enemy` (`scripts/inimigos/enemy.gd` explica o contrato).
7. A câmera mostra 384x216 do mundo (um pouco mais afastada que os 320x180 do original;
   `ZOOM` em `scripts/nucleo/camera.gd`). Detalhes do chão, bichinhos e partículas entram sozinhos
   (`scripts/cenario/ambiente.gd` e `scripts/cenario/particulas.gd`). A câmera olha 50 px para cima do pato
   (como no original; `camera_offset_y` no nó raiz da fase muda isso, as fases de lago usam 0):
   perigos muito abaixo de uma plataforma ficam fora da tela.

## Publicando uma release

As releases saem pelo GitHub Actions (`.github/workflows/release.yml`), para Windows (zip) e Android (apk).

1. **Só na primeira vez:** `bash tools/release/cria_chave_android.sh` cria a chave que assina o jogo no Android
   e guarda os segredos no GitHub. Faça uma cópia da pasta que ele cria (`~/jump-duck-chave-android`) fora do
   computador: sem essa chave o celular recusa as atualizações.
2. **Ensaio, sem publicar:** no GitHub, em *Actions → Release → Run workflow*. Os arquivos ficam no fim da
   página da execução.
3. **Publicar:** crie e envie a tag da versão, sempre maior que a anterior:

   ```bash
   git tag v1.0.0
   git push origin v1.0.0
   ```

   O GitHub roda a bateria de testes, exporta os dois jogos e cria a release com as instruções de instalação
   (`tools/release/notas.md`). Se um teste falhar, nada é publicado.

- O `version/code` do Android sai da tag (1.2.3 vira 10203); não há número para subir à mão.
- As predefinições das releases ficam em `tools/release/export_presets.modelo.cfg`. O `export_presets.cfg` da
  raiz é o do editor, só local.
- Para montar os mesmos arquivos neste computador, use `bash tools/release/exporta.sh 1.0.0` (sai em
  `build/release/`; o cabeçalho do script diz o que ele precisa).
- Ao trocar a versão do Godot, mude `GODOT_VERSAO` e `GODOT` no `release.yml` e confira as ferramentas do
  Android em `tools/release/instala_godot.sh`.
- `project.godot` aparece sempre como modificado só por configurações locais do editor: **não faça commit
  dele** por causa disso.

## Mapa GameMaker → Godot

| GameMaker | Godot |
|---|---|
| `obj_game_manager` (estado, menus, pontuação, ini) | `scripts/game.gd` (autoload `Game`) |
| `Draw_64` do manager (menus e HUD) | `scripts/interface/ui.gd` (desenha em código, grade 320x180) |
| `obj_player` | `scenes/player.tscn` + `scripts/jogador/player.gd` |
| `obj_raposa` | `scenes/raposa.tscn` + `scripts/inimigos/raposa.gd` (herda de `scripts/inimigos/enemy.gd`) |
| `obj_flor01` / `obj_efeito` | `scenes/flor.tscn` / `scenes/efeito.tscn` |
| `obj_blocoPiso01` | `scenes/block.tscn` (`tiles_w` / `tiles_h` = image_xscale/yscale) |
| `obj_camera` | `scripts/nucleo/camera.gd` (Camera2D) |
| `obj_parallax` | `scripts/cenario/fundo/fundo_fase.gd` (sem parallax: tiles parados) |
| rooms `menu`, `tutorial_fase1` | `scenes/menu.tscn`, `scenes/testes/fase_teste.tscn` (o tutorial original; hoje só serve aos testes) |
| `place_meeting` contra sólidos | `scripts/nucleo/solids.gd` (blocos + tiles com custom data `solid`) |
| sprites | `assets/sprites/arte/*.png` (arte nova em 1:1, tiras horizontais; geradores em `tools/arte/`) |
| tilemaps `Tiles_1` / `Tiles_2` | `scripts/nucleo/tile_data.gd` → `TileMapLayer` montado em `levels/fase_teste.gd` |
| `ini_*` (jump_duck_settings.ini) | `ConfigFile` em `user://jump_duck_settings.cfg` |

## Decisões da conversão

- **Física idêntica ao GameMaker.** O movimento foi portado passo a passo para `_physics_process`
  (60 Hz): gravidade 0.25, pulo -4, buffer de pulo, dano por queda de 96 px, pisão na raposa.
  A colisão usa retângulos (a máscara dos sprites no GameMaker) contra os blocos, em vez de
  `CharacterBody2D`, para manter a mesma sensação.
- **Ordem de desenho** (`depth` do GameMaker) virou `z_index = -depth` nos nós de cada camada.
- **Tile 0** do GameMaker é o tile "vazio" e não é desenhado (as células com índice 0 foram omitidas).
- A fonte pixel é a nova (`assets/sprites/arte/fonte.png`, gerada por `tools/arte/fonte.py`), desenhada por `scripts/interface/pixel_font.gd`.
- O jogo exportado abre em **tela cheia** (modo sem borda do sistema, alt-tab funciona); rodando pelo editor abre em janela. Muda em Configurações → TELA.
- **Pausa real:** fora do estado "playing" a árvore é pausada (`get_tree().paused`); `Game` e a UI rodam com `PROCESS_MODE_ALWAYS`.
- `obj_blocoAgua01`, `obj_lago01`, `obj_piso01` e `obj_florVazia01` existem no GameMaker, mas não são
  usados em nenhuma sala, então não foram convertidos. A água da fase é só decoração (tiles).
- Nenhum sprite do GameMaker é usado mais: toda a arte foi refeita em `assets/sprites/arte/`. Os
  originais que os geradores usam como referência ficam em `tools/arte/originais/`; os outros
  continuam no histórico do git e no projeto original.

## Direitos autorais

Copyright (c) 2026 Euzébio Pereira da Silva Filho. Todos os direitos reservados.

Consulte o arquivo [LICENSE](./LICENSE) para conhecer as condições de uso.
