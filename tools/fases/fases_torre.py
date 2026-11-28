"""Desenho das fases da torre feitas por codigo (gerar.py monta as cenas).
  fase4      -> Fase 5  O CORREDOR DO REI: o pato entra na torre andando e segue um corredor real
                (piso com tapete, estandartes, tochas, escadas) ate a porta da sala do trono.
  fase5      -> Fase 6  A SALA DO TRONO: poucos inimigos; no fim, a arena do trono: fala curta do
                Rei Gaviao, duelo de 5 golpes so com mergulhos; ele desafia o pato, deixa cair a
                chave dourada e voa para o topo. A placa de saida so deixa passar com a chave.
  fase6      -> Fase 7  A ESCADARIA: torre vertical (~6 telas) subida por torres de ESCADAS
                CRUZADAS em X (degraus finos) ligadas por passarelas com pedras que caem.
  fase7      -> Fase 8  VENTO FORTE: torre vertical (~7 telas), as mesmas escadas em X com
                rajadas de vento empurrando nos lances e correntes de ar entre as passarelas.
  fase_final -> Fase 10 O TOPO DA TORRE: corredor longo ate a porta grande (so abre com a chave
                dourada; a camera nao mostra o outro lado); o pato entra, o Rei fala e a luta final
                comeca. Depois da vitoria, a placa leva ao final.

Todas: saida = placa com seta perto da borda direita (o pato sai andando por uma abertura na
parede), entrada andando pela abertura da parede esquerda, Parallax com tema e tema_seguinte
(temas de parallax.gd: 6 Corredor, 7 Trono, 8 Escadaria, 9 Vento, 10 Poco, 11 Topo), chao do fim
com o piso de tapete ate a borda (pedra com pedra) e tochas de parede espalhadas (tochas_auto).

ESCADAS EM X (torre_x): numa torre de escadas com o pe na coluna x0 e lances de n degraus, cada
andar tem DOIS lances finos que se cruzam no meio: o lance A sobe para a direita (camada
EscadasFundo, atras do pato), do patamar esquerdo (coluna x0) ao patamar direito do andar de cima
(coluna x0 + n); o lance B sobe para a esquerda (camada EscadasFrente, na frente do pato), do
patamar direito (x0 + n) ao esquerdo do andar de cima (x0). Subindo em zigue-zague o pato usa
um lance de cada andar, alternando o lado (A, B, A...): cada lance que ele pega cruza o outro
do mesmo andar. Os patamares dos lados (finos, linha 10) ficam empilhados de n em n linhas; no
cruzamento o pato num lance ignora o outro; BAIXO + PULO desce atraves dos degraus e patamares."""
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


# ---------------------------------------------------------- escadas em X
def torre_x(f, x0, base, n, andares):
    """Torre de escadas cruzadas: 'andares' andares de lances finos de n degraus, o primeiro
    com o pe na linha 'base'. Lance A (EscadasFundo) sobe para a direita do patamar esquerdo
    (coluna x0) ao direito (x0 + n); lance B (EscadasFrente) sobe para a esquerda de x0 + n a
    x0. Devolve as linhas dos patamares (base, base - n, ...). Os patamares (chao, patamar fino
    ou passarela) nas colunas x0 e x0 + n de cada linha ficam por conta de quem chama."""
    linhas = [base]
    for j in range(andares):
        y = base - j * n
        f.fundo.lance(x0, y, n, 1)
        f.frente.lance(x0 + n, y, n, -1)
        linhas.append(y - n)
    return linhas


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
    """40 x 81 (640 x 1296 px, ~6 telas). Cinco torres de escadas em X (T1..T5), ligadas por
    passarelas com pedras que caem, em zigue-zague de um lado ao outro da sala:
      chao 76 -> T1 (x0 10, 3 andares de 5) -> passarela 61 para a direita -> T2 (x0 27, 2 de 5)
      -> passarela 51 para a esquerda -> T3 (x0 6, 2 de 6) -> passarela 39 para a direita ->
      T4 (x0 24, 2 de 6) -> passarela 27 para a esquerda -> T5 (x0 5, 2 de 6) -> topo 15 e a
      placa na direita.
    Os patamares de fora do caminho guardam flores e a vida (pulo sobre as pontas dos lances)."""
    f = Fase("fase6", 40, 81, hora=4, andar=2, tema=8, tema_seguinte=9, transicao=400)
    m = f.mapa
    m.moldura()
    m.chao(1, 38, 76)
    f.abertura(0, 76)

    # T1: do chao ate a passarela 61 (sai pela direita)
    torre_x(f, 10, 76, 5, 3)
    m.patamar(6, 10, 71)
    patamar_com_pedras(f, 15, 19, 71, 16)
    m.patamar(6, 10, 66)
    m.patamar(15, 19, 66)
    m.patamar(5, 10, 61)
    passarela(f, 15, 38, 61, vao=[(19, 2), (22, 2)])
    # T2: da passarela 61 a 51 (sai pela esquerda)
    torre_x(f, 27, 61, 5, 2)
    m.patamar(23, 27, 56)
    patamar_com_pedras(f, 32, 36, 56, 33)
    m.patamar(32, 36, 51)  # fora do caminho: flor
    passarela(f, 1, 27, 51, vao=[(16, 2), (20, 2)])
    # T3: da passarela 51 (pe direito) a 39 (sai pela direita)
    torre_x(f, 6, 51, 6, 2)
    patamar_com_pedras(f, 2, 6, 45, 4)
    m.patamar(12, 16, 45)
    m.patamar(1, 6, 39)
    passarela(f, 12, 38, 39, vao=[(16, 2), (20, 2)])
    # T4: da passarela 39 a 27 (sai pela esquerda)
    torre_x(f, 24, 39, 6, 2)
    m.patamar(20, 24, 33)
    patamar_com_pedras(f, 30, 34, 33, 31)
    m.patamar(30, 35, 27)  # fora do caminho: vida
    passarela(f, 1, 24, 27, vao=[(14, 2), (18, 2)])
    # T5: da passarela 27 (pe direito) ao topo 15 (sai pela direita)
    torre_x(f, 5, 27, 6, 2)
    patamar_com_pedras(f, 1, 5, 21, 3)
    m.patamar(11, 15, 21)
    m.patamar(1, 5, 15)  # fora do caminho: flor
    # topo: piso ate a placa e o tapete do fim ate a borda (emenda com o vento forte)
    m.bloco(11, 15, 38, 16)
    m.tapete(28, 39, 15, ponta_dir=False)
    f.abertura(39, 15)

    f.add("player", 56, px(76))
    f.add("dica", meio(5), px(76), texto="CADA DEGRAU LEVA O PATO|MAIS PERTO DA PATA")
    f.add("dica", meio(19), px(71), texto="BAIXO + PULO DESCE|PELOS DEGRAUS FINOS")
    # flores: no chao (passando por baixo do X), num patamar de fora, num degrau e no alto
    f.add("flor", meio(30), px(76))
    f.add("flor", meio(35), px(51))
    f.add("flor", 170, px(48) + 8)  # 3o degrau do lance B de baixo da T3
    f.add("flor", meio(2), px(15))
    f.add("vida", meio(33), px(27))
    f.add("checkpoint", meio(16), px(61))
    f.add("checkpoint", meio(25), px(51))
    f.add("checkpoint", meio(13), px(39))
    f.add("checkpoint", meio(22), px(27))
    f.add("gaviaozinho", meio(12), px(68), alcance=40.0)
    f.add("gaviaozinho", meio(21), px(61) - 36, alcance=48.0)
    f.add("gaviaozinho", meio(9), px(47), alcance=40.0)
    f.add("aguia", meio(19), px(51) - 88)
    f.add("gaviaozinho", meio(18), px(39) - 36, alcance=48.0)
    f.add("gaviaozinho", meio(27), px(30), alcance=40.0)
    _saida(f, 15)
    f.tochas_auto(dist_min=160.0)
    return f


# ------------------------------------------------------------------- Fase 8
def vento_forte():
    """32 x 95 (512 x 1520 px, ~7 telas). Tres torres de escadas em X com rajadas de vento
    soprando nos lances e duas correntes de ar entre as passarelas:
      chao 90 -> T1 (x0 7, 3 andares de 5; rajada para a esquerda) -> passarela 75 com pedras
      -> corrente 1 na direita ate o ressalto 60 -> T2 (pe direito, x0 17, 3 de 5; rajada para
      a direita) -> passarela 45 para a esquerda com pedras -> corrente 2 na esquerda (no alto,
      a rajada da T3 empurra contra a parede) -> ressalto 30 -> T3 (x0 7, 3 de 5; rajada para a
      esquerda) -> topo 15 e a placa na direita.
    Mais pedras nos patamares do caminho, 5 gavioes e 2 aguias."""
    f = Fase("fase7", 32, 95, hora=4, andar=3, tema=9, tema_seguinte=10, transicao=400)
    m = f.mapa
    m.moldura()
    m.chao(1, 30, 90)
    f.abertura(0, 90)

    # T1: chao 90 ate a passarela 75 (sai pela direita)
    torre_x(f, 7, 90, 5, 3)
    m.patamar(2, 7, 85)
    patamar_com_pedras(f, 12, 16, 85, 13)
    patamar_com_pedras(f, 2, 7, 80, 5)
    m.patamar(12, 16, 80)
    m.patamar(2, 7, 75)  # fora do caminho: flor
    passarela(f, 12, 30, 75, vao=[(16, 2), (20, 2)])
    f.add("vento", px(1), px(90), nome="Rajada1", tiles_w=18, tiles_h=14, direcao=1, forca=1.0,
          rajada=True)
    # corrente 1: da passarela 75 ao ressalto 60
    f.add("vento", px(27), px(75), nome="Corrente1", tiles_w=3, tiles_h=17, direcao=2, forca=0.5)
    m.bloco(14, 60, 26, 60)
    # T2: do ressalto 60 (pe direito) a passarela 45 (sai pela esquerda)
    torre_x(f, 17, 60, 5, 3)
    patamar_com_pedras(f, 13, 17, 55, 15)
    m.patamar(22, 26, 55)
    m.patamar(13, 17, 50)
    patamar_com_pedras(f, 22, 26, 50, 23)
    m.patamar(22, 26, 45)  # fora do caminho: flor
    f.add("vento", px(11), px(60), nome="Rajada2", tiles_w=16, tiles_h=14, direcao=0, forca=1.0,
          rajada=True, atraso=60)
    passarela(f, 1, 17, 45, vao=[(6, 2), (10, 2)])
    # corrente 2: da passarela 45 ao ressalto 30
    f.add("vento", px(1), px(45), nome="Corrente2", tiles_w=3, tiles_h=17, direcao=2, forca=0.5)
    m.bloco(4, 30, 16, 30)
    # T3: do ressalto 30 ao topo 15 (sai pela direita)
    torre_x(f, 7, 30, 5, 3)
    m.patamar(3, 7, 25)
    patamar_com_pedras(f, 12, 16, 25, 13)
    patamar_com_pedras(f, 3, 7, 20, 5)
    m.patamar(12, 16, 20)
    m.patamar(2, 7, 15)  # fora do caminho: flor
    f.add("vento", px(1), px(30), nome="Rajada3", tiles_w=18, tiles_h=14, direcao=1, forca=1.0,
          rajada=True, tempo_ligado=120, tempo_desligado=150)
    # topo: piso ate a placa e o tapete do fim ate a borda (emenda com o poco alto)
    m.bloco(12, 15, 30, 16)
    m.tapete(22, 31, 15, ponta_dir=False)
    f.abertura(31, 15)

    f.add("player", 56, px(90))
    f.add("dica", meio(5), px(90), texto="O VENTO UIVA NA TORRE,|MAS O PATO NÃO DESISTE")
    f.add("flor", meio(3), px(75))
    f.add("flor", 326, px(57) + 4)  # 3o degrau do lance B de baixo da T2
    f.add("flor", meio(25), px(45))
    f.add("flor", meio(3), px(15))
    f.add("vida", meio(14), px(60))
    f.add("checkpoint", meio(14), px(75))
    f.add("checkpoint", meio(25), px(60))
    f.add("checkpoint", meio(5), px(30))
    f.add("gaviaozinho", meio(9), px(82), alcance=40.0)
    f.add("gaviaozinho", meio(20), px(75) - 36, alcance=48.0)
    f.add("aguia", meio(22), px(60) - 96)
    f.add("gaviaozinho", meio(19), px(52), alcance=40.0)
    f.add("gaviaozinho", meio(8), px(45) - 36, alcance=48.0)
    f.add("aguia", meio(22), px(22))
    f.add("gaviaozinho", meio(9), px(17), alcance=40.0)
    _saida(f, 15)
    f.tochas_auto(dist_min=160.0)
    return f


# ------------------------------------------------------------------- Fase 10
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

    for a, b in [(1, 14), (27, 30), (35, 49), (53, 55), (61, 86), (112, 123)]:
        m.tapete(a, b, G)
    m.tapete(18, 23, G - 2)
    _estandartes(f, [5, 20, 40, 64, 72, 80, 86, 98, 104, 116, 122], y=40)

    f.add("player", 56, Y)
    f.add("dica", meio(7), Y, texto="O TOPO DA TORRE!|A PATA ESTÁ ATRÁS DA PORTA GRANDE!")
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
