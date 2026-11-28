"""Desenho das fases da torre feitas por codigo (gerar.py monta as cenas).
  fase4      -> Fase 5  O CORREDOR DO REI: o pato entra na torre andando e segue um corredor real
                (piso com tapete, estandartes, tochas, escadas) ate a porta da sala do trono.
  fase5      -> Fase 6  A SALA DO TRONO: poucos inimigos; no fim, a arena do trono: fala curta do
                Rei Gaviao, duelo de 5 golpes so com mergulhos; ele desafia o pato, deixa cair a
                chave dourada e voa para o topo. A placa de saida so deixa passar com a chave.
  fase6      -> Fase 7  A ESCADARIA: torre vertical (~6 telas) subida por duas torres de escada
                VAI-E-VOLTA lado a lado, ligadas por passarelas com pedras que caem.
  fase7      -> Fase 8  VENTO FORTE: torre vertical (~7 telas), duas torres vai-e-volta com
                rajadas de vento nos lances e correntes de ar na chamine entre elas.
  fase_final -> Fase 10 O TOPO DA TORRE: o pato sai andando de dentro do PORTAO DO TOPO (o mesmo
                que ele abriu com a chave no fim da fase 9, portao_topo.tscn), que fecha atras
                dele; corredor longo ate a porta grande (so abre com a chave dourada; a camera
                nao mostra o outro lado); o pato entra, o Rei fala e a luta final comeca. Depois
                da vitoria, a placa leva ao final.

Todas: saida = placa com seta perto da borda direita (o pato sai andando por uma abertura na
parede), entrada andando pela abertura da parede esquerda, Parallax com tema e tema_seguinte
(temas de parallax.gd: 6 Corredor, 7 Trono, 8 Escadaria, 9 Vento, 10 Poco, 11 Topo), chao do fim
com o piso de tapete ate a borda (pedra com pedra) e tochas de parede espalhadas (tochas_auto).

ESCADAS VAI-E-VOLTA (vai_e_volta): escada de servico entre duas paredes (colunas lw e rw), uma
camada so (EscadasFundo, degraus finos de mao unica). Um lance sobe para a direita ate o patamar
junto a parede da direita; o seguinte comeca nesse patamar e sobe para a esquerda POR CIMA do
anterior ate o patamar junto a parede da esquerda, e assim por diante. Os lances nunca se cruzam:
a folga entre um lance e o de cima e de 52 px (o pulo simples nao alcanca, a cabeca nao bate).
No patamar o pato anda ate a parede, vira e sobe; BAIXO + PULO desce para o lance de baixo.
As torres tem passagens nos pilares (pilar) nas linhas das passarelas/correntes."""
from gerar import Fase, PSA, NP, NPA, PV2, R2, V2, meio, px

F = 15  # linha da superficie do chao nas fases de 18 linhas (y = 240)
SAIDA_DA_BORDA = 120  # px da placa ate a borda direita (2-3 s andando ate sair da tela)


def _estandartes(f, cols, y=48):
    for c in cols:
        f.add("decoracao", meio(c), y, tipo=14)


def _aberturas(f, chao_esq, chao_dir):
    """Aberturas nas paredes: o pato entra andando pela esquerda e sai pela direita."""
    f.abertura(0, chao_esq)
    f.abertura(f.mapa.cols - 1, chao_dir)


def _saida(f, chao, **props):
    return f.add("saida", f.mapa.cols * 16 - SAIDA_DA_BORDA, px(chao), nome="Saida", **props)


# ------------------------------------------------------------------- Fase 5
def corredor_do_rei():
    f = Fase("fase4", 170, 18, hora=3, andar=0, tema=6, tema_seguinte=7)
    m = f.mapa
    m.moldura()
    Y = px(F)
    # hall de entrada
    m.chao(1, 13, F)
    # escada para o patamar e de volta
    m.escada_sobe(14, F, 3)
    m.chao(17, 29, F - 3)
    m.escada_desce(30, F - 3, 3)
    m.chao(33, 50, F)
    m.bloco(37, 12, 40, 12)  # ressalto da chave (pulo duplo)
    m.bloco(45, 2, 45, 11)  # parede em cima da porta trancada
    # buraco com gaviaozinho
    m.chao(54, 79, F)
    m.bloco(76, 2, 76, 11)  # parede em cima da porta da placa
    # escadaria grande ate o salao de cima
    m.escada_sobe(80, F, 5)
    m.chao(85, 99, F - 5)
    m.escada_desce(100, F - 5, 5)
    m.chao(105, 108, F)
    # buraco largo com plataforma movel
    m.chao(118, 123, F)
    m.escada_sobe(124, F, 2)
    m.chao(126, 129, F - 2)
    m.escada_desce(130, F - 2, 2)
    m.chao(132, 168, F)
    _aberturas(f, F, F)

    # piso com tapete do corredor real; o ultimo vai ate a borda (emenda com a sala do trono)
    for a, b in [(1, 13), (33, 44), (46, 50), (54, 62), (105, 108), (118, 123)]:
        m.tapete(a, b, F)
    m.tapete(18, 28, F - 3)
    m.tapete(86, 98, F - 5)
    m.tapete(132, 169, F, ponta_dir=False)
    _estandartes(f, [6, 22, 40, 58, 72, 92, 112, 138, 150, 158, 166])

    f.add("player", 72, Y)
    f.add("dica", meio(8), Y, texto="O CORREDOR DO REI LEVA À SALA DO TRONO.|A PATA ESTÁ PRESA LÁ NO ALTO DA TORRE!")
    # chave no ressalto e a porta trancada
    f.add("chave", meio(39), px(12))
    f.add("porta", px(45), Y, trancada=True)
    f.add("checkpoint", meio(48), Y)
    f.add("gaviaozinho", meio(24), 136)
    f.add("gaviaozinho", meio(52), 152)
    f.add("flor", meio(57), Y)
    # caixa na placa segura a porta aberta
    f.add("caixa", meio(64), Y)
    porta = f.add("porta", px(76), Y, nome="PortaPlaca")
    f.add("placa", px(70), Y, alvos=NPA(["../../" + porta]))
    # salao de cima
    f.add("vida", meio(88), px(F - 5))
    f.add("gaviaozinho", meio(92), 104)
    f.add("flor", meio(96), px(F - 5))
    # plataforma movel
    f.add("checkpoint", meio(106), Y)
    f.add("plataforma", px(110), px(14), tiles_w=3, deslocamento=V2((96, 0)))
    f.add("flor", meio(128), px(F - 2))
    f.add("gaviaozinho", meio(140), 152)
    # fim estendido: a placa da sala do trono
    _saida(f, F)
    f.tochas_auto()
    return f


# ------------------------------------------------------------------- Fase 6
def sala_do_trono():
    f = Fase("fase5", 113, 18, hora=3, andar=1, tema=7, tema_seguinte=8)
    m = f.mapa
    m.moldura()
    Y = px(F)
    m.chao(1, 15, F)
    m.escada_sobe(16, F, 2)
    m.chao(18, 27, F - 2)
    m.escada_desce(28, F - 2, 2)
    m.chao(30, 35, F)
    # buraco com plataformas que caem
    m.chao(42, 111, F)
    m.bloco(48, 11, 52, 11)  # ressalto alto (flor)
    # arena do trono: colunas 74..97 (384 px), portoes com lintel em cima
    m.bloco(74, 2, 74, 11)
    m.bloco(97, 2, 97, 11)
    _aberturas(f, F, F)

    for a, b in [(1, 15), (30, 35), (42, 73), (75, 96)]:
        m.tapete(a, b, F)
    m.tapete(19, 26, F - 2)
    m.tapete(98, 112, F, ponta_dir=False)  # ate a borda: emenda com a escadaria
    _estandartes(f, [6, 22, 32, 46, 60, 70, 80, 86, 91, 102, 108])
    f.add("decoracao", meio(93), Y, tipo=13)  # o trono

    f.add("player", 72, Y)
    f.add("dica", meio(8), Y, texto="A SALA DO TRONO DO REI GAVIÃO.|SILÊNCIO... ELE ESTÁ POR PERTO!")
    f.add("gaviaozinho", meio(23), 128)
    f.add("flor", meio(25), px(F - 2))
    f.add("plataforma_cai", px(38), px(14), tiles_w=2)
    f.add("checkpoint", meio(45), Y)
    f.add("flor", meio(50), px(11))
    f.add("gaviaozinho", meio(58), 152)
    f.add("vida", meio(62), Y)
    f.add("checkpoint", meio(68), Y)
    f.add("flor", meio(78), Y)
    arena_x = px(74)
    f.add("gaviao_chefe", 1504, 200, nome="Gaviao", duelo=True, limite_esq=float(arena_x + 16),
          limite_dir=float(px(97)), chao=float(Y), altura_voo=122.0,
          falas_inicio=PSA(["REI GAVIÃO: ORA, ORA... O PATINHO DA FAZENDA!",
                            "VEIO BUSCAR A PATA? ANTES TERÁ QUE ME VENCER!"]),
          falas_fim=PSA(["REI GAVIÃO: HUNF! VOCÊ É MAIS FORTE DO QUE PARECE...",
                         "SE QUER SUA AMADA, SUBA ATÉ O TOPO DA TORRE!",
                         "ISSO SE TIVER CORAGEM! HA HA HA!"]))
    f.add("arena_chefe", 0, 0, nome="ArenaChefe", retangulo=R2((arena_x, 32, 384, 224)),
          tipo_portao="torre", portoes_entrada=PV2([(arena_x, Y)]),
          portoes_saida=PV2([(px(97), Y)]), chefe=NP("../../Entidades/Gaviao"),
          espera_saida=600)
    # fim estendido: a placa da escadaria (so com a chave dourada na mao)
    _saida(f, F, exige_chave_rei=True)
    # nada de tocha dentro da arena (as grades e o trono ja enchem a tela)
    f.tochas_auto(evita=[(px(74), 0, px(98), px(F))])
    return f


# ------------------------------------------------------- escadas vai-e-volta
def vai_e_volta(f, lw, rw, base, lances, primeiro, pedras_em=(), patamar_base=False):
    """Torre de escada de servico (vai-e-volta) entre as paredes das colunas lw e rw: lances
    finos (camada EscadasFundo) de n = rw - lw - 6 degraus, alternando o lado. O lance que sobe
    para a direita (sobe = 1) tem o pe na coluna lw + 2 e chega ao patamar da direita (colunas
    rw - 4 .. rw - 1, junto a parede); o que sobe para a esquerda tem o pe em rw - 2 e chega ao
    patamar da esquerda (lw + 1 .. lw + 4). Cada lance comeca no patamar onde o anterior chegou
    e passa POR CIMA dele: a folga entre o degrau de um lance e o do lance de cima e de pelo
    menos 52 px (4 linhas menos o degrau de 12 px), entao o pulo simples (~32 px) nao leva de
    um lance ao outro e o pato nunca bate a cabeca. No patamar o pato anda ate a parede, vira
    e sobe o lance seguinte; BAIXO + PULO desce para o lance (ou patamar) de baixo.
    primeiro = 1/-1 (sentido do primeiro lance, com o pe na linha 'base'); pedras_em = indices
    dos lances cujo patamar de chegada tem pedras que caem no meio (as pontas ficam finas);
    patamar_base = poe o patamar de partida (quem chega por uma passarela ou corrente; no chao
    da sala nao precisa). Devolve as linhas dos patamares de chegada."""
    n = rw - lw - 6
    assert n >= 3, "torre estreita demais"
    esq, dir_ = (lw + 1, lw + 4), (rw - 4, rw - 1)
    if patamar_base:
        a, b = esq if primeiro > 0 else dir_
        f.mapa.patamar(a, b, base)
    y, d, linhas = base, primeiro, []
    for i in range(lances):
        if d > 0:
            f.fundo.lance(lw + 2, y, n, 1)
        else:
            f.fundo.lance(rw - 2, y, n, -1)
        y -= n
        a, b = dir_ if d > 0 else esq
        if i in pedras_em:
            patamar_com_pedras(f, a, b, y, a + 1)
        else:
            f.mapa.patamar(a, b, y)
        linhas.append(y)
        d = -d
    return linhas


def pilar(f, col, y0, y1, passagens=()):
    """Parede de 1 coluna das linhas y0 a y1 com passagens: para cada linha de piso L em
    'passagens' ficam abertas as 3 linhas de cima (L - 3 .. L - 1); a celula L continua solida
    (soleira entre o patamar da torre e a passarela)."""
    abertas = {L - k for L in passagens for k in (1, 2, 3)}
    for y in range(y0, y1 + 1):
        if y not in abertas:
            f.mapa.bloco(col, y, col, y)


def no_degrau(cel, sub, sobe):
    """Ponto (x, y) em pe no degrau 'sub' (0..3, da esquerda para a direita) da celula de lance
    fino 'cel' (sobe = 1 para a direita, -1 para a esquerda): para flores em cima de degrau."""
    cx, cy = cel
    topo = cy * 16 + (12 - 4 * sub if sobe > 0 else 4 * sub)
    return cx * 16 + 4 * sub + 2, topo


def pedras(f, x0, linha, w=2):
    """Pedras que caem no lugar das celulas x0..x0+w-1 da linha (o topo fica na borda de cima
    da linha, a mesma altura do patamar)."""
    f._n["Pedra"] = f._n.get("Pedra", 0) + 1
    f.add("plataforma_cai", px(x0), px(linha + 1), nome="Pedra%d" % f._n["Pedra"], tiles_w=w)


def patamar_com_pedras(f, x0, x1, linha, p0, w=2):
    """Patamar fino de x0 a x1 com pedras que caem em p0..p0+w-1."""
    for x in range(x0, x1 + 1):
        if not p0 <= x < p0 + w:
            f.mapa.patamar(x, x, linha)
    pedras(f, p0, linha, w)


def passarela(f, x0, x1, linha, vao=None):
    """Passarela de pedra (1 bloco de altura) de x0 a x1. vao = [(coluna, largura), ...] de
    pedras que caem no lugar dos blocos (as colunas entre elas ficam vazias)."""
    tira = set()
    if vao:
        a = min(c for c, w in vao)
        b = max(c + w - 1 for c, w in vao)
        tira = set(range(a, b + 1))
        for c, w in vao:
            pedras(f, c, linha, w)
    for x in range(x0, x1 + 1):
        if x not in tira:
            f.mapa.bloco(x, linha, x, linha)


# ------------------------------------------------------------------- Fase 7
def escadaria():
    """40 x 81 (640 x 1296 px, ~6 telas). Duas torres de escada vai-e-volta lado a lado (E nas
    colunas 1..10, parede/pilar na 11; D nas colunas 29..38, pilar na 28; lances de 5 degraus)
    ligadas por passarelas com pedras que caem no vao do meio (colunas 12..27):
      chao 76 (o pato entra pela esquerda e atravessa o salao de baixo) -> D, 4 lances ate o
      patamar 56 (esquerda) -> passarela 56 para a esquerda -> E, 2 lances ate o patamar 46
      (direita) -> passarela 46 para a direita -> D, 4 lances ate o patamar 26 -> passarela 26
      para a esquerda -> E, 2 lances ate o patamar 16 -> salao do topo (16) e a placa na direita.
    Os pilares tem passagens nas linhas das passarelas. Pedras em 4 patamares; vida e uma flor
    em ressaltos finos (linha 43) fora do caminho, alcancados com pulo duplo."""
    f = Fase("fase6", 40, 81, hora=4, andar=2, tema=8, tema_seguinte=9, transicao=400)
    m = f.mapa
    m.moldura()
    m.chao(1, 38, 76)
    f.abertura(0, 76)

    # pilares: o da torre E desce so ate a passarela 56 (embaixo e o salao de entrada); o da
    # torre D vai ate o chao, com a passagem de baixo aberta (linhas 73..75)
    pilar(f, 11, 18, 56, passagens=(26, 46, 56))
    pilar(f, 28, 18, 72, passagens=(26, 46, 56))
    # D1: do chao 76 ao patamar 56 (esquerda)
    vai_e_volta(f, 28, 39, 76, 4, 1, pedras_em=(2,))
    passarela(f, 12, 27, 56, vao=[(16, 2), (20, 2)])
    # E1: do patamar 56 (direita) ao 46 (direita)
    vai_e_volta(f, 0, 11, 56, 2, -1, pedras_em=(0,), patamar_base=True)
    passarela(f, 12, 27, 46, vao=[(15, 2), (19, 2)])
    # D2: do patamar 46 (esquerda) ao 26 (esquerda)
    vai_e_volta(f, 28, 39, 46, 4, 1, pedras_em=(1,), patamar_base=True)
    passarela(f, 12, 27, 26, vao=[(17, 2), (21, 2)])
    # E2: do patamar 26 (direita) ao 16 (direita, emenda com o salao do topo)
    vai_e_volta(f, 0, 11, 26, 2, -1, pedras_em=(0,), patamar_base=True)
    # ressaltos fora do caminho: vida no meio, flor na torre E (pulo duplo, 48 px)
    m.patamar(18, 20, 43)
    m.patamar(5, 7, 43)
    # topo: piso ate a placa e o tapete do fim ate a borda (emenda com o vento forte)
    m.bloco(11, 16, 38, 17)
    m.tapete(28, 39, 16, ponta_dir=False)
    f.abertura(39, 16)

    f.add("player", 56, px(76))
    f.add("dica", meio(5), px(76), texto="CADA DEGRAU LEVA O PATO|MAIS PERTO DA PATA")
    f.add("dica", meio(38), px(71), texto="BAIXO + PULO DESCE|PELOS DEGRAUS FINOS")
    # flores: no chao do salao, num degrau, no ressalto de fora e num patamar do alto
    f.add("flor", meio(20), px(76))
    f.add("flor", *no_degrau((4, 48), 1, 1))  # 3o degrau do 2o lance da torre E
    f.add("flor", meio(6), px(43))
    f.add("flor", meio(38), px(31))
    f.add("vida", meio(19), px(43))
    f.add("checkpoint", meio(26), px(56))
    f.add("checkpoint", meio(13), px(46))
    f.add("checkpoint", meio(26), px(26))
    f.add("gaviaozinho", meio(33), px(69) + 8, alcance=40.0)
    f.add("gaviaozinho", meio(20), px(56) - 36, alcance=48.0)
    f.add("gaviaozinho", meio(6), px(49) + 8, alcance=32.0)
    f.add("aguia", meio(20), px(46) - 96)
    f.add("gaviaozinho", meio(33), px(39) + 8, alcance=40.0)
    f.add("gaviaozinho", meio(6), px(19) + 8, alcance=32.0)
    _saida(f, 16)
    f.tochas_auto(dist_min=160.0)
    return f


# ------------------------------------------------------------------- Fase 8
def vento_forte():
    """32 x 95 (512 x 1520 px, ~7 telas). Duas torres de escada vai-e-volta: E (colunas 5..14,
    lances de 5, pilares 4 e 15) e D (colunas 20..30, lances de 6, pilar 19), com a chamine das
    correntes de ar entre elas (colunas 16..18). Rajadas sopram nos lances:
      chao 90 (entra pela esquerda, por baixo do pilar 4) -> E, 3 lances com rajada para a
      esquerda ate o patamar 75 (direita) -> corrente 1 na chamine ate o patamar 62 da D ->
      D, 4 lances (rajada para a direita nos dois de baixo, para a esquerda nos de cima) ate o
      patamar 38 (esquerda) -> corrente 2 ate o patamar 25 da E -> E, 2 lances com rajada para
      a direita ate o patamar 15 -> salao do topo e a placa na direita.
    Pedras em 3 patamares, 5 gavioes e 2 aguias. Embaixo da torre D fica um salao opcional com a
    vida e uma flor, ligado ao chao da torre E pela passagem no pe do pilar 15 (linhas 87..89):
    do comeco, BAIXO + PULO no 1o lance (ou caindo de qualquer ponto da D) e andar pelo chao
    para a direita, por baixo do 1o lance. No patamar 44 a Rajada3 sopra contra quem vai ate a
    parede: atravessando as pedras durante a rajada (~47 quadros) elas caem (~160 px, com dano);
    a dica do patamar 50 avisa para esperar a calmaria (as listras avisam 40 quadros antes) ou
    pular direto para o lance de cima (pulo duplo)."""
    f = Fase("fase7", 32, 95, hora=4, andar=3, tema=9, tema_seguinte=10, transicao=400)
    m = f.mapa
    m.moldura()
    m.chao(1, 30, 90)
    m.bloco(1, 2, 3, 86)  # parede grossa da esquerda (o corredor de entrada fica embaixo)
    f.abertura(0, 90)

    pilar(f, 4, 2, 90, passagens=(90,))
    pilar(f, 15, 17, 90, passagens=(25, 75, 90))
    pilar(f, 19, 17, 62, passagens=(38, 62))
    # E1: do chao 90 ao patamar 75 (direita)
    vai_e_volta(f, 4, 15, 90, 3, 1, pedras_em=(0,))
    f.add("vento", px(5), px(90), nome="Rajada1", tiles_w=10, tiles_h=15, direcao=1, forca=1.0,
          rajada=True)
    # corrente 1: do ressalto 75 ao patamar 62 da torre D
    m.bloco(16, 75, 18, 75)
    f.add("vento", px(16), px(75), nome="Corrente1", tiles_w=3, tiles_h=15, direcao=2, forca=0.5)
    # D: do patamar 62 (esquerda) ao 38 (esquerda)
    vai_e_volta(f, 19, 31, 62, 4, 1, pedras_em=(1, 2), patamar_base=True)
    f.add("vento", px(20), px(62), nome="Rajada2", tiles_w=11, tiles_h=12, direcao=0, forca=1.0,
          rajada=True, atraso=60)
    f.add("vento", px(20), px(50), nome="Rajada3", tiles_w=11, tiles_h=12, direcao=1, forca=1.0,
          rajada=True, atraso=120)
    # corrente 2: do ressalto 38 ao patamar 25 da torre E
    m.bloco(16, 38, 18, 38)
    f.add("vento", px(16), px(38), nome="Corrente2", tiles_w=3, tiles_h=15, direcao=2, forca=0.5)
    # E2: do patamar 25 (direita) ao 15 (direita, emenda com o salao do topo)
    vai_e_volta(f, 4, 15, 25, 2, -1, patamar_base=True)
    f.add("vento", px(5), px(25), nome="Rajada4", tiles_w=10, tiles_h=10, direcao=0, forca=1.0,
          rajada=True, tempo_ligado=120, tempo_desligado=150)
    # topo: piso ate a placa e o tapete do fim ate a borda (emenda com o poco alto)
    m.bloco(15, 15, 30, 16)
    m.tapete(22, 31, 15, ponta_dir=False)
    f.abertura(31, 15)

    f.add("player", 56, px(90))
    f.add("dica", meio(4), px(90), texto="O VENTO UIVA NA TORRE,|MAS O PATO NÃO DESISTE")
    f.add("dica", meio(23), px(50), texto="PEDRA SOLTA LÁ EM CIMA!|ESPERE A RAJADA PASSAR")
    f.add("flor", meio(27), px(90))  # salao de baixo da torre D
    f.add("flor", *no_degrau((23, 59), 1, 1))  # 3o degrau do 1o lance da torre D
    f.add("flor", meio(5), px(80))
    f.add("flor", meio(5), px(20))
    f.add("vida", meio(21), px(90))
    f.add("checkpoint", meio(13), px(75))
    f.add("checkpoint", meio(22), px(62))
    f.add("checkpoint", meio(21), px(38))
    f.add("checkpoint", meio(17), px(15))
    f.add("gaviaozinho", meio(10), px(82), alcance=40.0)
    f.add("gaviaozinho", meio(25), px(54) + 8, alcance=40.0)
    f.add("aguia", meio(24), px(56) - 80)
    f.add("gaviaozinho", meio(25), px(42) + 8, alcance=40.0)
    f.add("gaviaozinho", meio(17), px(30), alcance=16.0)
    f.add("aguia", meio(9), px(32))
    f.add("gaviaozinho", meio(8), px(17) + 8, alcance=40.0)
    _saida(f, 15)
    f.tochas_auto(dist_min=160.0)
    return f


# ------------------------------------------------------------------- Fase 10
PORTAO_F10 = (1, 3)  # colunas do portao do topo no comeco da fase 10


def topo_da_torre():
    G = 12  # chao (y = 192) numa sala de 14 linhas
    # A arena e a mesma da luta final de antes, deslocada (OX, OY): 320 px de largura entre as
    # grades (o resto da tela vira parede escura, arena_chefe.gd), ressaltos e caixas iguais.
    OX, OY = 1280, 32
    f = Fase("fase_final", 125, 14, hora=4, andar=4, tema=11)
    m = f.mapa
    m.moldura()
    Y = px(G)
    m.chao(1, 14, G)
    # o portao do topo (colunas 1..3, 48x64 em cima do chao) com a parede ate o teto em cima: o
    # pato entra pela abertura da borda e sai de dentro dele (fim da fase 9 = o mesmo portao)
    m.bloco(PORTAO_F10[0], 2, PORTAO_F10[1], G - 5)
    m.escada_sobe(15, G, 2)
    m.chao(17, 24, G - 2)
    m.escada_desce(25, G - 2, 2)
    m.chao(27, 30, G)
    m.chao(35, 55, G)
    m.bloco(50, 10, 52, 11)  # bloco para pular por cima
    m.chao(61, 124, G)
    # a porta grande (colunas 88..91) e a parede em cima dela
    m.bloco(88, 2, 91, 5)
    # arena: grades nas colunas 92 e 111, com lintel; ressaltos como os de antes
    m.bloco(92, 2, 92, 8)
    m.bloco(111, 2, 111, 8)
    m.bloco(95, 9, 97, 9)
    m.bloco(106, 9, 108, 9)
    _aberturas(f, G, G)

    # o tapete vem do fim da fase 9 pela soleira do portao (sem ponta na borda esquerda)
    m.tapete(1, 14, G, ponta_esq=False)
    for a, b in [(27, 30), (35, 49), (53, 55), (61, 86), (112, 123)]:
        m.tapete(a, b, G)
    m.tapete(18, 23, G - 2)
    _estandartes(f, [5, 20, 40, 64, 72, 80, 86, 98, 104, 116, 122], y=40)

    f.add("portao_topo", px(PORTAO_F10[0]) + 24, Y, nome="PortaoTopo", modo=1)
    f.add("player", 104, Y)
    f.add("dica", meio(10), Y, texto="O TOPO DA TORRE!|A PATA ESTÁ ATRÁS DA PORTA GRANDE!")
    f.add("gaviaozinho", meio(21), 88)
    f.add("gaviaozinho", meio(33), 104)
    f.add("checkpoint", meio(38), Y)
    f.add("flor", meio(44), Y)
    f.add("aguia", meio(46), 72)
    f.add("flor", meio(51), px(10))
    f.add("plataforma", px(57), px(12), tiles_w=2, deslocamento=V2((32, 0)))
    f.add("gaviaozinho", meio(66), 104)
    f.add("vida", meio(70), Y)
    f.add("checkpoint", meio(74), Y)
    f.add("porta_trono", px(90), Y, nome="PortaGrande")
    f.add("caixa", 264 + OX, 112 + OY)
    f.add("caixa", 440 + OX, 112 + OY)
    f.add("flor", 456 + OX, 112 + OY)
    f.add("gaviao_chefe", 352 + OX, 66 + OY, nome="Gaviao", limite_esq=208.0 + OX,
          limite_dir=496.0 + OX, chao=float(Y), altura_voo=66.0 + OY,
          falas_inicio=PSA(["REI GAVIÃO: VOCÊ CHEGOU ATÉ AQUI?!",
                            "A PATA É MINHA! DESTA VEZ EU NÃO VOU FUGIR!"]))
    f.add("arena_chefe", 0, 0, nome="ArenaChefe", retangulo=R2((192 + OX, -24 + OY, 320, 216)),
          tipo_portao="torre", portoes_entrada=PV2([(192 + OX, Y)]),
          portoes_saida=PV2([(496 + OX, Y)]), chefe=NP("../../Entidades/Gaviao"),
          reabrir_entrada=True)
    _saida(f, G)
    # nada de tocha alem da porta grande (a arena tem as proprias grades e a parede escura)
    f.tochas_auto(evita=[(px(88), 0, px(125), px(G))])
    return f


FASES = {"fase4": corredor_do_rei, "fase5": sala_do_trono, "fase6": escadaria,
         "fase7": vento_forte, "fase_final": topo_da_torre}
