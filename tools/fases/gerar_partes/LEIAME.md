# Pecas comuns dos geradores de fase

Cada fase tem o proprio gerador (`tools/fases/*_longo.py`, `*_longa.py`), que monta o mapa com estas pecas,
confere e grava `scenes/<fase>.tscn`. Aqui ficam as convencoes que valem para todos.

```text
Tiles (tileset de pedra 16x16, auto-tile em level.gd _retile_grass):
  bloco cheio = atlas (1, 3); escada solida que sobe para a direita = (0, 9), para a esquerda
  = (1, 9); laje fina (plataforma de pedra) = linha 8;
  degraus FINOS (linha 10, mao unica, BAIXO + PULO desce): (0, 10) sobe para a direita,
  (1, 10) sobe para a esquerda, (2, 10) patamar fino (laje de 4 px no topo da celula);
  piso com tapete (linha 11, bloco cheio na linha de topo do chao): (0, 11) ponta esquerda,
  (1, 11) meio, (2, 11) ponta direita, (3, 11) meio sem enfeite.
Camadas extras com outro tileset (Fase.camada, ex.: "TerrenoBrejo" com brejo_solida no comeco
da fase4): solidas, no z do Terreno; o auto-tile do level.gd emenda os vizinhos entre elas.
Decoracao da torre (decoracao.gd tipos 24..36): decor() (gerar_partes/colocacao_decor.py) confere a caixa de cada peca (fora
dos tiles, peca de chao em piso reto, de teto pendurada num bloco, sem cobrir item, inimigo,
placa, tocha, vento nem f.sem_enfeite); conferir_desenho repete a conferencia na gravacao. O
espalhamento por regras fica em enfeites_torre.py (chame depois de tochas_auto).
Camadas: "Terreno" (chao, paredes, escadas solidas, patamares finos e tapete) e, para os lances
finos que se cruzam, "EscadasFundo" (atras do pato) e "EscadasFrente" (na frente dele), ambas
filhas do Level no grupo solid_tiles (level.gd poe o z_index; o pato num lance ignora os lances
da outra camada).
Origens dos objetos (ver os scripts): porta, placa, block, plataforma, plataforma_cai,
perigo e vento no canto INFERIOR esquerdo; o resto no pe/centro (pato, caixa, flor,
chave, checkpoint...). A tocha de parede (decoracao tipo 16) fica no meio da placa de ferro.

Fim de fase (saida.gd / level.gd): a saida e a placa com seta (sem portal); a
fase comeca com o pato entrando andando pela borda (entrada_andando); o Fundo recebe o
tema da fase (scripts/cenario/fundo/temas_fundo.gd); o chao do fim
de pedra com pedra e o tapete da linha 11 ate a borda (Mapa.tapete com ponta_dir=False).

ESCADAS VAI-E-VOLTA (vai_e_volta): escada de servico entre duas paredes (colunas lw e rw), uma
camada so (EscadasFundo, degraus finos de mao unica). Um lance sobe para a direita ate o patamar
junto a parede da direita; o seguinte comeca nesse patamar e sobe para a esquerda POR CIMA do
anterior ate o patamar junto a parede da esquerda, e assim por diante. Os lances nunca se cruzam:
a folga entre um lance e o de cima e de 52 px (o pulo simples nao alcanca, a cabeca nao bate).
No patamar o pato anda ate a parede, vira e sobe; BAIXO + PULO desce para o lance de baixo.
As torres tem passagens nos pilares (pilar) nas linhas das passarelas/correntes.
```
