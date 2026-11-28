# Jump Duck — versão Godot 4

Conversão do projeto GameMaker `Jump Duck` para **Godot 4.4+** (renderer Compatibility).
Abra a pasta no Godot (`project.godot`) e rode com F5. Na primeira abertura o editor importa
os PNGs e o MP3 sozinho.

## Controles

| Ação | Teclas |
|---|---|
| Mover | Setas ou A / D |
| Pular (pulo duplo) | Espaço |
| Pegar / arremessar caixa | X ou J |
| Pousar caixa na frente | Baixo + X/J |
| Escalar cipó | Cima / Baixo (Espaço solta) |
| Nadar | boia sozinho; Baixo mergulha (fôlego de 5 s, bolhas no HUD); Espaço sai da água |
| Pausar | Esc |
| Menus | Setas/W/S, Enter ou Espaço, mouse |

### Teclas de depuração (só rodando pelo editor / build de debug)

| Tecla | Efeito |
|---|---|
| F1 | Liga/desliga invencível (aparece "DEBUG: INVENCÍVEL" no canto) |
| F2 | +1 vida |
| F3 | Recomeça a fase |
| F4 | Conclui a fase na hora |

## Regras do jogo

- A fase termina ao encostar na **saída**: um portal com a arte do próximo cenário (a entrada do
  lago, do pântano, da torre, a porta da sala do trono...). O pato para de obedecer, caminha
  sozinho até ele e some (~3 s, o relógio para). A fase seguinte começa com ele saindo do mesmo
  portal. **Escadas** (blocos diagonais, linha 9 dos tilesets) sobem e descem andando. As flores valem pontos (até 50);
  o tempo vale o resto (até 50). 90+ = 3 estrelas, 60+ = 2.
- Encostar num inimigo tira 1 coração; pular em cima derrota (inimigos com `stompable`).
- Perigos (`perigo.tscn`) e cair para fora do mapa tiram 1 coração e levam ao último
  **checkpoint** (bandeirinha que fica verde) ou ao início da fase.
- Sem corações: FIM DE JOGO, e TENTAR NOVAMENTE recomeça **a mesma fase** com vidas cheias.
- Recorde e estrelas de cada fase e as fases liberadas ficam em `user://jump_duck_save.cfg`
  (menu CONTINUAR e FASES).
- **Caixas:** o pato empurra andando contra elas, sobe nelas, pega (X/J) e arremessa. A caixa
  arremessada derrota inimigos. Caixa que cai para fora do mapa volta ao lugar inicial.
- **Placa de pressão:** fica apertada com o pato ou uma caixa em cima e liga seus `alvos`
  (portas e plataformas móveis).
- **Chave e porta trancada:** a chave vai para o bolso (aparece no HUD, embaixo dos corações);
  encostar numa porta com fechadura gasta 1 chave e abre a porta para sempre.
- **Aves de rapina:** o gaviãozinho patrulha no alto e dá um rasante em arco onde o pato estava
  quando ele gritou (correr depois do grito escapa); a águia circula, grita, mergulha em
  diagonal e, se bate no chão, fica com o bico preso (2 golpes). Pisão ou caixa arremessada.
- **Vento:** áreas com listras empurram o pato (e caixas paradas) para o lado; as rajadas
  ligam e desligam, e as listras voltam um pouco antes de cada rajada. A **corrente de ar** para
  cima levanta o pato até o andar de cima, e dentro dela cair não machuca.
- **Pedra rachada:** treme quando o pato (ou uma caixa) pisa, cai depois de meio segundo e volta
  para o lugar uns 3 segundos depois.
- **Chefe gavião (Fase Final):** paira no alto e ataca em sequências de mergulhos; no fim de
  cada sequência desce até uma parede e atravessa a arena rente ao chão (pule por cima ou suba
  num ressalto) até bater na parede do outro lado e ficar **atordoado**. Só então leva golpe
  (pisão ou caixa arremessada; 2 por vez). São 2 etapas de 5 golpes; na segunda ele fica mais
  rápido, mergulha mais vezes e deixa cair um coração. A câmera fica presa na arena durante a luta.

## Fases

| Fase | Cena | Conteúdo |
|---|---|---|
| Tutorial | `scenes/tutorial.tscn` | fazenda e moinho; placas de dica ensinam andar, pular, flores, pulo duplo, queda alta + cipó, empurrar o feno, checkpoint e, no fim, a raposa |
| Fase 1 | `scenes/fase1.tscn` | caminho até a torre (torre ao fundo): raposa entre buracos, caixa empurrada do ressalto para subir o paredão, placa + porta, arremesso na raposa do patamar, plataforma móvel |
| Fase 2 | `scenes/fase2.tscn` | o lago: nadar e mergulhar (flor no fundo), caixa que boia empurrada pelo lago até virar degrau, jacarés, parede que só se passa mergulhando |
| Fase 3 | `scenes/fase3.tscn` | lago com jacarés e túnel submerso, depois a arena do **jacaré gigante** (mini-chefe): bolhas avisam o salto contra as plataformas, mordida forte e "dor de dente", a hora do pisão; 5 pisões abrem a porta da saída |
| Fase 5 (O Corredor do Rei) | `scenes/fase4.tscn` | gerada por `tools/fases/gerar.py`: o pato entra na torre e segue o corredor real (tapete, estandartes) até a porta da sala do trono: escadas, chave num ressalto e porta trancada, caixa na placa segurando a porta, plataforma móvel sobre um vão, gaviõezinhos |
| Fase 6 (A Sala do Trono) | `scenes/fase5.tscn` | gerada: entra pela porta do trono, poucos inimigos; no fim o Rei Gavião fala (legendas automáticas) e começa um **duelo breve**: só mergulhos, tonto depois de cada um, 5 pisões. Ele desafia o pato, deixa cair a **chave dourada** (fica no save) e voa para o topo; a saída (escadaria) só leva adiante com a chave |
| Fase 7 (A Escadaria) | `scenes/fase6.tscn` | torre: apresenta as pedras que caem (sobre um poço sem fundo), a rajada de vento contra (esperar acalmar para pular o vão) e a corrente de ar que sobe; depois pedras sobre vãos, rajadas e gaviões em 4 andares |
| Fase 8 (Vento Forte) | `scenes/fase7.tscn` | torre, um poço estreito e alto: escada de pedras que caem, corrente de ar, travessia com vento a favor e gavião, cipó, pedras com rajada contra e a águia, e a última corrente até a saída |
| Fase 9 (O Poço Alto) | `scenes/fase8.tscn` | torre, tudo junto: rajada com vãos sem fundo, duas chaves e portas trancadas, pedras sobre poços, correntes de ar, águia e gaviões; vento a favor sobre um vão enorme no fim |
| Fase 10 (O Topo da Torre) | `scenes/fase_final.tscn` | gerada: corredor longo com gaviões, águia e plataforma até a **porta grande**, que só abre com a chave dourada (a câmera não passa dela antes); o pato entra sozinho, o Rei fala e começa a luta final na arena do **gavião** (dois ressaltos com caixas) |
| Cutscene | `scenes/cutscene_final.tscn` | botão VER O FINAL na tela de vitória da Fase Final: no topo da torre o pato encontra a Pata e os dois olham o pôr do sol; termina em "FIM" e nos créditos (Enter, Espaço ou Esc pulam) |

O roteiro das fases seguintes está em [ROTEIRO_FASES.md](ROTEIRO_FASES.md). Toda a decoração
(moinho, celeiro, cerca, árvores, placas, caixa/feno) é provisória, desenhada em código, até
existir a arte definitiva.

## Arte

A arte nova fica em `assets/sprites/arte/`, em PNG **1:1** (dá para editar à mão em qualquer
editor de pixel art; veja "Editar a arte à mão" no [ROTEIRO_FASES.md](ROTEIRO_FASES.md#arte)).
A regra é **pixel art 16x16** (1 pixel do arquivo = 1 pixel do jogo) na paleta **Endesga 32**:
blocos e entidades pequenas em **16x16**, chefes maiores (jacaré 72x32, gavião 48x48), e
toda animação com 16 quadros **realmente diferentes**. Contorno de 1 px por família: `262b44`
pato e Pata, `3e2731` bichos/inimigos/itens/objetos, `193c3e` vegetação, `181425` pedra da
torre e molduras (constantes `CONTORNO_*` em `tools/arte/pixelkit.py`). A janela desenha em
alta resolução (`stretch mode` = `canvas_items`).

**Revisão de arte (fonte atual):** as peças refeitas na revisão saem dos scripts
`tools/arte/revisao_01_pato.py` … `revisao_12_ambiente.py` (pato, inimigos, itens, decoração,
chefes, mecanismos, água, cutscenes, bichos, UI, fundos, ambiente) — rode `python
tools/arte/revisao_NN_*.py --salvar` para regravar. Os scripts antigos (`pato16.py`,
`inimigos.py`, `itens.py`, `objetos.py`, `cenario.py`, `fundos.py`, `lote_base.py`,
`chefes.py`, `cutscene_arte.py`…) ainda gravam as versões velhas dessas peças: **não rode
eles com `--salvar`** sem conferir. Para conferir tudo: `python tools/arte/verifica_arte.py`
(paleta, alfa, quadros distintos e contorno de cada PNG; `--so-reprovados`).

## Laboratório de mecânicas

`scenes/laboratorio.tscn` tem uma de cada mecânica (caixa, placa e porta, raposa, cipó,
plataforma móvel, água, checkpoint, vida extra, saída). Abra e rode com F6, ou entre por
FASES → LABORATÓRIO (só aparece rodando pelo editor). Ele não grava recorde nem progresso.

## Testes automáticos

Jogam sozinhos, sem abrir janela: a fase de testes `scenes/testes/fase_teste.tscn` (o tutorial
original do GameMaker, mantido só para os testes), o laboratório e trechos de cada fase
do jogo (cada pulo, paredão, puzzle e inimigo que precisa ser possível, ou impossível, de passar):

```
godot --headless --path . res://tests/test_runner.tscn
```

O código de saída é o número de falhas. Rode depois de cada mudança na jogabilidade.
Os testes usam arquivos de save próprios e não mexem no seu progresso.

Para revisar o visual das telas sem jogar, este comando abre uma janela por alguns segundos e
salva uma captura de cada tela em `%APPDATA%\Godot\app_userdata\Jump Duck\screenshots\`:

```
godot --path . res://tests/screenshots.tscn
```

## Criando uma fase nova

1. Duplique `scenes/fase_base.tscn` (modelo vazio 640x360 com moldura, chão, jogador, câmera,
   paralaxe, saída e uma camada `TilesChao` com o TileSet `assets/tilesets/grama_solida.tres`,
   já marcado como sólido: é só pintar).
2. No nó raiz ajuste `room_size`; `level_id` pode ficar vazio (usa o nome do arquivo).
3. Acrescente a fase em `Game.levels` (`scripts/game.gd`), na ordem em que deve ser jogada,
   com o nome que aparece nas telas. A seleção de fases, o CONTINUAR e o botão PRÓXIMA FASE
   saem dessa lista.
4. Chão: nós `Block` **ou** um `TileMapLayer` no grupo `solid_tiles` cujo TileSet tenha a
   camada de *custom data* `solid` (bool) marcada nos tiles que são chão/parede.
5. Objetos prontos em `scenes/`: `saida` (obrigatória), `checkpoint`, `perigo` (área com
   `tiles_w`/`tiles_h`; invisível ou com aparência de água), `flor`, `vida` (coração extra),
   `raposa`, `caixa`, `placa` (ligue os `alvos`), `porta`, `plataforma` (deslocamento,
   velocidade, espera; desligue `ativa` para só andar com a placa), `escalavel` (cipó;
   alinhe o topo com o chão de cima), `dica` (placa com texto; `|` quebra a linha) e
   `decoracao` (moinho, celeiro, cerca, árvore, arbusto, seta de saída, junco), `agua` (água
   nadável, desenhada translúcida na frente do pato; caixas boiam nela), `chave`, `porta` com
   `trancada` (abre com a chave), `gaviaozinho` (`alcance` da patrulha), `aguia` (circula em
   volta de onde foi posta), `vento` (direção Direita/Esquerda/Cima, `forca`, `rajada` com
   tempos e `atraso`), `plataforma_cai` (pedra rachada; `tempo_tremendo`, `tempo_volta`),
   `gaviao_chefe` (limites da arena, `porta_entrada` que fecha na luta), `jacare_chefe` (use
   `alvos_ao_derrotar` para abrir a porta da arena; todo inimigo tem esse campo) e `jacare` (vive numa
   `agua`; `comeca_mergulhado` alterna o ciclo entre jacarés). A paralaxe tem
   `mostrar_torre` para a torre aparecer ao fundo e `cenario` = "Torre por dentro" (parede de
   tijolos com janelas e tochas). Para as fases da torre use o TileSet
   `assets/tilesets/pedra_solida.tres` (mesma grade do de grama).
   Alturas de referência: pulo simples sobe ~34 px (2 tiles), pulo duplo ~68 px (4 tiles);
   5 tiles só com uma caixa embaixo; queda de 6 tiles (96 px) ou mais machuca.
6. Inimigo novo: script com `extends Enemy` (`scripts/enemy.gd` explica o contrato).
7. A câmera mostra 384x216 do mundo (um pouco mais afastada que os 320x180 do original;
   `ZOOM` em `scripts/camera.gd`). Detalhes do chão, bichinhos e partículas entram sozinhos
   (`scripts/ambiente.gd` e `scripts/particulas.gd`). A câmera olha 50 px para cima do pato (como no original; `camera_offset_y` no nó raiz da fase
   muda isso, as fases de lago usam 0): perigos muito abaixo de uma
   plataforma ficam fora da tela.

## Mapa GameMaker → Godot

| GameMaker | Godot |
|---|---|
| `obj_game_manager` (estado, menus, pontuação, ini) | `scripts/game.gd` (autoload `Game`) |
| `Draw_64` do manager (menus e HUD) | `scripts/ui.gd` (desenha em código, grade 320x180) |
| `obj_player` | `scenes/player.tscn` + `scripts/player.gd` |
| `obj_raposa` | `scenes/raposa.tscn` + `scripts/raposa.gd` (herda de `scripts/enemy.gd`) |
| `obj_flor01` / `obj_efeito` | `scenes/flor.tscn` / `scenes/efeito.tscn` |
| `obj_blocoPiso01` | `scenes/block.tscn` (`tiles_w` / `tiles_h` = image_xscale/yscale) |
| `obj_camera` | `scripts/camera.gd` (Camera2D) |
| `obj_parallax` | `scripts/parallax.gd` |
| rooms `menu`, `tutorial_fase1` | `scenes/menu.tscn`, `scenes/testes/fase_teste.tscn` (o tutorial original; hoje só serve aos testes) |
| `place_meeting` contra sólidos | `scripts/solids.gd` (blocos + tiles com custom data `solid`) |
| sprites | `assets/sprites/arte/*.png` (arte nova em 1:1, tiras horizontais; geradores em `tools/arte/`) |
| tilemaps `Tiles_1` / `Tiles_2` | `scripts/tile_data.gd` → `TileMapLayer` montado em `levels/fase_teste.gd` |
| `ini_*` (jump_duck_settings.ini) | `ConfigFile` em `user://jump_duck_settings.cfg` |

## Decisões da conversão

- **Física idêntica ao GameMaker.** O movimento foi portado passo a passo para `_physics_process`
  (60 Hz): gravidade 0.25, pulo -4, buffer de pulo, dano por queda de 96 px, pisão na raposa.
  A colisão usa retângulos (a máscara dos sprites no GameMaker) contra os blocos, em vez de
  `CharacterBody2D`, para manter a mesma sensação.
- **Ordem de desenho** (`depth` do GameMaker) virou `z_index = -depth` nos nós de cada camada.
- **Tile 0** do GameMaker é o tile "vazio" e não é desenhado (as células com índice 0 foram omitidas).
- A fonte pixel é a nova (`assets/sprites/arte/fonte.png`, gerada por `tools/arte/fonte.py`), desenhada por `scripts/pixel_font.gd`.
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
