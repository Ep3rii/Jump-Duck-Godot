"""Desenho das fases da torre feitas por codigo (gerar.py monta as cenas).
  fase4      -> Fase 5  O CORREDOR DO REI: comeca do lado de fora, na beira do brejo (lama com
                lajes de pedra, juncos, nevoa; Parallax com o tema anterior Base da torre a esquerda
                da fachada); o pato entra pelo arco da base da torre e segue um corredor real
                (piso com tapete, estandartes, tochas, escadas) ate a porta da sala do trono.
  fase5      -> Fase 6  A SALA DO TRONO: poucos inimigos; no fim, a arena do trono: fala curta do
                Rei Gaviao, duelo de 5 golpes so com mergulhos; ele desafia o pato, deixa cair a
                chave dourada e voa para o topo. Depois da arena, uma escada curta (3 degraus)
                sobe ate a placa de saida, que so deixa passar com a chave.
  fase6      -> Fase 7  A ESCADARIA: torre vertical (~6 telas) subida por duas torres de escada
                VAI-E-VOLTA lado a lado, ligadas por passarelas com pedras que caem. Cheia de
                enfeites da torre (enfeites_torre.py: estantes, armaduras, barris, quadros,
                tapecarias, escudos, janelas, correntes, teias).
  fase7      -> Fase 8  VENTO FORTE: torre vertical (~7 telas), duas torres vai-e-volta com
                rajadas de vento (forca 0,5) nos lances e correntes de ar na chamine entre elas;
                enfeites nos pisos e paredes fora do vento.
  fase_final -> Fase 10 O TOPO DA TORRE: o pato sai andando de dentro do PORTAO DO TOPO (o mesmo
                que ele abriu com a chave no fim da fase 9, portao_topo.tscn), que fecha atras
                dele; corredor longo ate a porta grande (so abre com a chave dourada; a camera
                nao mostra o outro lado) e uma antessala de 3 blocos ate a grade da arena; o pato
                entra, o Rei fala e a luta final comeca (ressaltos de meio-bloco fino, 3 caixas
                que atordoam o Rei). Depois da vitoria, a placa leva ao final.

Gavioezinhos (voam baixo e devagar, gaviaozinho.gd altura_voo): so patrulham sobre piso reto,
nunca entre plataformas na diagonal (no meio de um lance ou no vao de um pulo entre lances).
Placas (pedido 2026-11-28d): so as de historia/aviso e a da mecanica nova (degraus finos).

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
from gerar import (Fase, PSA, NP, NPA, PV2, R2, V2, meio, px, ESTANTE, BARRIL, PILHA_BARRIS,
                   ARMADURA, TAPECARIA, CAIXOTES, RETRATO, JANELA_GRADE, VELAS, CANDELABRO,
                   ESCUDO)
import enfeites_torre as et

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
# Comeco da fase4 ao ar livre: o fim do brejo (fase3) chega na base da torre. O pato entra
# andando pela borda esquerda na lama do brejo (camada TerrenoBrejo, brejo_solida.tres), com
# lajes de pedra afundadas que somem e voltam ate a soleira, juncos, taboas, arvore morta e
# nevoa baixa; a fachada da torre (colunas FACHADA, 4 blocos de grossura, do teto ate o arco) tem
# o arco de 3 blocos de altura por onde ele passa para dentro. O Parallax mostra o tema anterior
# (Base da torre: brejo com a parede da torre crescendo) a esquerda da face de fora da fachada
# (anterior_ate) e o Corredor a direita dela (parallax.gd tema_anterior).
DX4 = 22  # colunas do comeco ao ar livre (o corredor antigo comecava na coluna 0)
FACHADA = (19, 22)  # colunas da fachada (a ultima e a parede antiga da entrada)
# lajes de pedra na lama: fracao de pedra por coluna (Bayer 4x4 celula a celula). Na borda
# esquerda ainda ha pedra (o fim da fase3 e o calcamento de pedra), depois so lama, depois a
# pedra volta ate a soleira.
BAYER4 = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def _pedra_na_lama(col):
    if col <= 2:
        return (3 - col) / 4.0
    if col <= 9:
        return 0.0
    return min(1.0, (col - 9) / 10.0)


def corredor_do_rei():
    D = DX4
    def c(n):
        return n + D  # coluna do corredor antigo -> coluna nova
    f = Fase("fase4", 170 + D, 18, hora=3, andar=0, tema=6, tema_seguinte=7,
             tema_anterior=5, anterior_ate=px(FACHADA[0]))
    m = f.mapa
    m.moldura()
    Y = px(F)
    # ---- lado de fora: sem teto nem parede ate a fachada; chao de lama com lajes de pedra
    m.vazio(0, 0, FACHADA[0] - 1, m.rows - 1)
    brejo = f.camada("TerrenoBrejo", "brejo_solida")
    for col in range(0, FACHADA[0]):
        for lin in range(F, m.rows):
            if BAYER4[lin % 4][col % 4] / 16.0 < _pedra_na_lama(col):
                m.bloco(col, lin, col, lin)
            else:
                brejo.bloco(col, lin, col, lin)
    # fachada da torre com o arco (linhas F-3..F-1 abertas) e o chao de pedra embaixo dela
    m.bloco(FACHADA[0], 0, FACHADA[1], F - 4)
    m.chao(FACHADA[0], FACHADA[1], F)
    # ---- o corredor (o desenho antigo, deslocado D colunas)
    m.chao(c(1), c(13), F)
    m.escada_sobe(c(14), F, 3)
    m.chao(c(17), c(29), F - 3)
    m.escada_desce(c(30), F - 3, 3)
    m.chao(c(33), c(50), F)
    m.bloco(c(37), 12, c(40), 12)  # ressalto da chave (pulo duplo: 48 px)
    m.bloco(c(45), 2, c(45), 11)  # parede em cima da porta trancada
    # buraco com gaviaozinho
    m.chao(c(54), c(79), F)
    m.bloco(c(76), 2, c(76), 11)  # parede em cima da porta da placa
    # escadaria grande ate o salao de cima
    m.escada_sobe(c(80), F, 5)
    m.chao(c(85), c(99), F - 5)
    m.escada_desce(c(100), F - 5, 5)
    m.chao(c(105), c(108), F)
    # buraco largo com plataforma movel
    m.chao(c(118), c(123), F)
    m.escada_sobe(c(124), F, 2)
    m.chao(c(126), c(129), F - 2)
    m.escada_desce(c(130), F - 2, 2)
    m.chao(c(132), c(168), F)
    f.abertura(m.cols - 1, F)

    # piso com tapete do corredor real (comeca na soleira do arco, por dentro); o ultimo vai ate a
    # borda (emenda com a sala do trono)
    m.tapete(FACHADA[0] + 1, c(13), F)
    for a, b in [(33, 44), (46, 50), (54, 62), (105, 108), (118, 123)]:
        m.tapete(c(a), c(b), F)
    m.tapete(c(18), c(28), F - 3)
    m.tapete(c(86), c(98), F - 5)
    m.tapete(c(132), m.cols - 1, F, ponta_dir=False)
    _estandartes(f, [c(k) for k in [6, 22, 40, 58, 72, 92, 112, 138, 150, 158, 166]])

    # ---- brejo do lado de fora (decoracao.gd: 6 junco, 17 arvore morta, 19 taboa, 20 cogumelos,
    # 21 toco, 23 nevoa); a nevoa baixa vai ate perto da fachada
    for x, tipo in [(24, 19), (104, 6), (150, 17), (126, 20), (200, 19), (236, 6), (268, 21)]:
        f.add("decoracao", x, Y, tipo=tipo)
    f.add("decoracao", 0, Y - 10, tipo=23, tiles_w=11)
    f.add("decoracao", 112, Y - 22, tipo=23, tiles_w=10)
    # luz no arco (a tocha fica dentro da passagem, perto do chao)
    f.tocha(px(FACHADA[0] + 2), Y - 28)

    f.add("player", 72, Y)
    f.add("dica", meio(c(8)), Y, texto="O CORREDOR DO REI LEVA À SALA DO TRONO.|A PATA ESTÁ PRESA LÁ NO ALTO DA TORRE!")
    # chave no ressalto e a porta trancada
    f.add("chave", meio(c(39)), px(12))
    f.add("porta", px(c(45)), Y, trancada=True)
    f.add("checkpoint", meio(c(48)), Y)
    f.add("gaviaozinho", meio(c(24)), 136)
    f.add("gaviaozinho", meio(c(52)), 152)
    f.add("flor", meio(c(57)), Y)
    # caixa na placa segura a porta aberta
    f.add("caixa", meio(c(64)), Y)
    porta = f.add("porta", px(c(76)), Y, nome="PortaPlaca")
    f.add("placa", px(c(70)), Y, alvos=NPA(["../../" + porta]))
    # salao de cima
    f.add("vida", meio(c(88)), px(F - 5))
    f.add("gaviaozinho", meio(c(92)), 104)
    f.add("flor", meio(c(96)), px(F - 5))
    # plataforma movel: 1 bloco acima do chao (o pulo simples de 30 px sobe 16; antes ficava a
    # 32 px, que agora pediria o pulo duplo) e para 1 bloco antes do chao do outro lado
    f.add("checkpoint", meio(c(106)), Y)
    f.add("plataforma", px(c(110)), px(15), tiles_w=3, deslocamento=V2((80, 0)))
    f.add("flor", meio(c(128)), px(F - 2))
    f.add("gaviaozinho", meio(c(140)), 152)
    # fim estendido: a placa da sala do trono
    _saida(f, F)
    # tochas so por dentro (do lado de fora nao ha parede atras delas)
    f.tochas_auto(evita=[(0, 0, px(FACHADA[1] + 1), px(F))])
    return f


# ------------------------------------------------------------------- Fase 6
def sala_do_trono():
    f = Fase("fase5", 118, 18, hora=3, andar=1, tema=7, tema_seguinte=8)
    m = f.mapa
    m.moldura()
    Y = px(F)
    m.chao(1, 15, F)
    m.escada_sobe(16, F, 2)
    m.chao(18, 27, F - 2)
    m.escada_desce(28, F - 2, 2)
    m.chao(30, 35, F)
    # buraco com plataformas que caem
    m.chao(42, 116, F)
    m.bloco(48, 12, 52, 12)  # ressalto alto (flor): 48 px, pulo duplo (64 px ja nao alcanca)
    # arena do trono: colunas 74..97 (384 px), portoes com lintel em cima
    m.bloco(74, 2, 74, 11)
    m.bloco(97, 2, 97, 11)
    # depois do duelo: uma pequena subida (escada de 3 degraus) ate o patamar da placa de saida
    SUBIDA = 100
    m.escada_sobe(SUBIDA, F, 3)
    m.chao(SUBIDA + 3, m.cols - 2, F - 3)
    _aberturas(f, F, F - 3)

    # o tapete do comeco vem da borda (sem ponta): emenda com o fim do corredor (fase4)
    m.tapete(0, 15, F, ponta_esq=False)
    for a, b in [(30, 35), (42, 73), (75, 96)]:
        m.tapete(a, b, F)
    m.tapete(19, 26, F - 2)
    m.tapete(98, SUBIDA - 1, F)
    m.tapete(SUBIDA + 3, m.cols - 1, F - 3, ponta_dir=False)  # ate a borda: emenda com a escadaria
    _estandartes(f, [6, 22, 32, 46, 60, 70, 80, 86, 91, 104, 110])
    f.add("decoracao", meio(93), Y, tipo=13)  # o trono

    f.add("player", 72, Y)
    f.add("dica", meio(8), Y, texto="A SALA DO TRONO DO REI GAVIÃO.|SILÊNCIO... ELE ESTÁ POR PERTO!")
    f.add("gaviaozinho", meio(23), 128)
    f.add("flor", meio(25), px(F - 2))
    # pedra que cai 1 bloco acima do chao (a 32 px pediria o pulo duplo com o pulo novo)
    f.add("plataforma_cai", px(38), px(15), tiles_w=2)
    f.add("checkpoint", meio(45), Y)
    f.add("flor", meio(50), px(12))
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
    # fim estendido: a placa da escadaria no alto da subida (so com a chave dourada na mao)
    _saida(f, F - 3, exige_chave_rei=True)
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
    (soleira entre o patamar da torre e a passarela). A passagem (com 1 bloco de cada lado) fica
    sem enfeite de chao/parede (f.sem_enfeite)."""
    abertas = {L - k for L in passagens for k in (1, 2, 3)}
    for L in passagens:
        f.sem_enfeite.append((px(col - 1), px(L - 3), px(col + 2), px(L)))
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
    # comeco: o tapete da sala do trono (fase5 termina com ele ate a borda) entra pela porta e
    # acaba no salao de entrada, antes da escada
    m.tapete(0, 14, 76, ponta_esq=False)
    f.abertura(39, 16)

    f.add("player", 56, px(76))
    # menos placas (pedido 2026-11-28d): so a da mecanica nova (os degraus finos aparecem aqui
    # pela primeira vez); a de historia do comeco saiu
    f.add("dica", meio(38), px(71), nome="Dica2", texto="BAIXO + PULO DESCE|PELOS DEGRAUS FINOS")
    # flores: no chao do salao, num degrau, no ressalto de fora e num patamar do alto
    f.add("flor", meio(20), px(76))
    f.add("flor", *no_degrau((4, 48), 1, 1))  # 3o degrau do 2o lance da torre E
    f.add("flor", meio(6), px(43))
    f.add("flor", meio(38), px(31))
    f.add("vida", meio(19), px(43))
    f.add("checkpoint", meio(26), px(56))
    f.add("checkpoint", meio(13), px(46))
    f.add("checkpoint", meio(26), px(26))
    # gavioezinhos (voam baixo e devagar, 20 px acima do piso): so sobre piso reto, sem lance na
    # faixa da patrulha, mascara de +-8 px incluida (nunca entre plataformas na diagonal; o
    # gerador confere em conferir_gavioezinhos); o 2 patrulha o vao sobre as pedras.
    # Patamares 46 e 16 da torre E: o lance chega na coluna 6, o piso reto vai de x 112 em
    # diante; G3/G5 em meio(10) com alcance 32 -> corpo em 128..208 (mascara 120..216)
    f.add("gaviaozinho", meio(26), px(76) - 20, alcance=40.0)  # salao de baixo
    f.add("gaviaozinho", meio(20), px(56) - 36, alcance=48.0)  # vao da passarela 56
    f.add("gaviaozinho", meio(10), px(46) - 20, alcance=32.0)  # patamar 46 da torre E
    f.add("aguia", meio(20), px(46) - 96)
    f.add("gaviaozinho", meio(26), px(46) - 20, alcance=40.0)  # passarela 46
    f.add("gaviaozinho", meio(10), px(16) - 20, alcance=32.0)  # patamar 16 (topo da torre E)
    _saida(f, 16)
    f.tochas_auto(dist_min=160.0)
    _enfeita_escadaria(f)
    return f


def _enfeita_escadaria(f):
    """Enfeites da torre na escadaria: salao de baixo e do topo cheios (estantes, armaduras,
    barris, velas, candelabro), quadros/tapecarias/escudos/janelas nas paredes das torres e do
    vao, correntes penduradas das passarelas no vao do meio e teias nos cantos."""
    W, H = f.mapa.cols * 16, f.mapa.rows * 16
    # chao: saloes e passarelas (as grandes), patamares junto da parede (as pequenas)
    et.pecas_de_chao(f, (0, px(57), W, H), [ESTANTE, ARMADURA, PILHA_BARRIS, VELAS, CAIXOTES, BARRIL])
    et.pecas_de_chao(f, (0, 0, W, px(18)), [ARMADURA, CANDELABRO, ESTANTE, BARRIL, PILHA_BARRIS], deslocar=1)
    et.pecas_de_chao(f, (px(12), px(18), px(28), px(57)), [ARMADURA, BARRIL, CAIXOTES, ESTANTE], passo=72)
    et.pecas_de_chao(f, (0, px(18), W, px(57)), [BARRIL, VELAS], passo=200)
    # paredes
    et.pecas_de_parede(f, (0, 0, W, H), [TAPECARIA, RETRATO, ESCUDO, JANELA_GRADE])
    # correntes no vao do meio (debaixo das passarelas) e teias nos cantos
    et.correntes(f, [(meio(13), px(57)), (meio(25), px(57)), (meio(13), px(47)), (meio(26), px(47)),
                     (meio(14), px(27)), (meio(24), px(27)), (meio(20), px(2)), (meio(6), px(2))])
    et.teias(f, (0, 0, W, H), dist=200)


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
    Pedras em 3 patamares, 4 gavioezinhos e 2 aguias. Embaixo da torre D fica um salao opcional com a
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
    f.add("vento", px(5), px(90), nome="Rajada1", tiles_w=10, tiles_h=15, direcao=1, forca=0.5,
          rajada=True)
    # corrente 1: do ressalto 75 ao patamar 62 da torre D
    m.bloco(16, 75, 18, 75)
    f.add("vento", px(16), px(75), nome="Corrente1", tiles_w=3, tiles_h=15, direcao=2, forca=0.5)
    # D: do patamar 62 (esquerda) ao 38 (esquerda)
    vai_e_volta(f, 19, 31, 62, 4, 1, pedras_em=(1, 2), patamar_base=True)
    f.add("vento", px(20), px(62), nome="Rajada2", tiles_w=11, tiles_h=12, direcao=0, forca=0.5,
          rajada=True, atraso=60)
    f.add("vento", px(20), px(50), nome="Rajada3", tiles_w=11, tiles_h=12, direcao=1, forca=0.5,
          rajada=True, atraso=120)
    # corrente 2: do ressalto 38 ao patamar 25 da torre E
    m.bloco(16, 38, 18, 38)
    f.add("vento", px(16), px(38), nome="Corrente2", tiles_w=3, tiles_h=15, direcao=2, forca=0.5)
    # E2: do patamar 25 (direita) ao 15 (direita, emenda com o salao do topo)
    vai_e_volta(f, 4, 15, 25, 2, -1, patamar_base=True)
    f.add("vento", px(5), px(25), nome="Rajada4", tiles_w=10, tiles_h=10, direcao=0, forca=0.5,
          rajada=True, tempo_ligado=120, tempo_desligado=150)
    # topo: piso ate a placa e o tapete do fim ate a borda (emenda com o poco alto)
    m.bloco(15, 15, 30, 16)
    m.tapete(22, 31, 15, ponta_dir=False)
    # comeco: o tapete do topo da escadaria (fase6 termina com ele ate a borda) entra pela porta
    # e acaba no pe da escada (a primeira subida comeca na coluna 6)
    m.tapete(0, 5, 90, ponta_esq=False)
    f.abertura(31, 15)

    f.add("player", 56, px(90))
    # menos placas (pedido 2026-11-28d): so o aviso da pedra solta (a de historia saiu)
    f.add("dica", meio(23), px(50), nome="Dica2", texto="PEDRA SOLTA LÁ EM CIMA!|ESPERE A RAJADA PASSAR")
    f.add("flor", meio(27), px(90))  # salao de baixo da torre D
    f.add("flor", *no_degrau((23, 59), 1, 1))  # 3o degrau do 1o lance da torre D
    f.add("flor", meio(5), px(80))
    f.add("flor", meio(5), px(20))
    f.add("vida", meio(21), px(90))
    f.add("checkpoint", meio(13), px(75))
    f.add("checkpoint", meio(22), px(62))
    f.add("checkpoint", meio(21), px(38))
    f.add("checkpoint", meio(17), px(15))
    # gavioezinhos (voam baixo e devagar): so sobre piso reto, sem lance na faixa da patrulha
    # (nunca entre plataformas na diagonal). O antigo Gaviaozinho2 (no meio dos lances da torre D)
    # saiu: ali nao ha patamar nivelado sem lance; o 4 patrulha a chamine sobre o vao.
    # Faixas com a mascara de +-8 px (conferir_gavioezinhos): G3 no patamar fino 38 (x 320..384,
    # o lance desce na coluna 24) com alcance 24 -> mascara 320..384; G5 no patamar 15 (o lance
    # chega na coluna 10) em meio(14) com alcance 32 -> mascara 192..272.
    f.add("gaviaozinho", meio(12), px(90) - 20, nome="Gaviaozinho1", alcance=40.0)  # chao de baixo
    f.add("aguia", meio(24), px(56) - 80)
    f.add("gaviaozinho", meio(21) + 8, px(38) - 20, nome="Gaviaozinho3", alcance=24.0)  # patamar 38
    f.add("gaviaozinho", meio(17), px(30), nome="Gaviaozinho4", alcance=16.0)
    f.add("aguia", meio(9), px(32))
    f.add("gaviaozinho", meio(14), px(15) - 20, nome="Gaviaozinho5", alcance=32.0)  # patamar 15
    _saida(f, 15)
    f.tochas_auto(dist_min=160.0)
    _enfeita_vento(f)
    return f


def _enfeita_vento(f):
    """Enfeites da torre no vento forte: armaduras, estantes e barris nos pisos sem rajada (chao
    de baixo, salao embaixo da torre D, patamar 38 e salao do topo), quadros, tapecarias, escudos
    e janelas nas paredes fora das listras do vento (decor_erro nao deixa peca de parede no
    vento), correntes no poco da torre E e no alto da torre D, teias nos cantos."""
    W, H = f.mapa.cols * 16, f.mapa.rows * 16
    f.sem_enfeite.append((px(16), px(17), px(19), px(76)))  # chamine das correntes
    # armaduras e estante nos pisos sem rajada: o salao embaixo da torre D e o salao do topo (os
    # patamares das torres sao estreitos, com tocha e o lance de cima colados)
    for x, y, tipo in [(300, px(90), ARMADURA), (476, px(90), ESTANTE), (300, px(15), ARMADURA),
                       (452, px(15), ARMADURA)]:
        et._tenta(f, x, y, tipo)
    et.pecas_de_chao(f, (0, px(63), W, H), [ARMADURA, ESTANTE, PILHA_BARRIS, VELAS, BARRIL])
    et.pecas_de_chao(f, (0, px(17), W, px(63)), [ARMADURA, BARRIL, VELAS], passo=64, deslocar=0)
    et.pecas_de_chao(f, (0, 0, W, px(17)), [ESTANTE, CANDELABRO, ARMADURA, BARRIL, CAIXOTES], deslocar=1)
    et.pecas_de_parede(f, (0, 0, W, H), [TAPECARIA, ESCUDO, RETRATO, JANELA_GRADE], dist=96,
                       acima=(28, 36, 44, 56, 72, 96, 128))
    # poco da torre E (entre a rajada 4 e a rajada 1 nao ha lance): quadros pendurados em alturas
    # diferentes, sem piso perto (pecas_de_parede so olha acima dos pisos)
    for x, y, tipo in [(meio(7), px(33), TAPECARIA), (meio(12), px(42), RETRATO),
                       (meio(8), px(52), ESCUDO), (meio(12), px(60), TAPECARIA),
                       (meio(7), px(67), JANELA_GRADE)]:
        et._tenta(f, x, y, tipo)
    et.correntes(f, [(meio(10), px(26)), (meio(13), px(26)), (meio(23), px(17)), (meio(28), px(17)),
                     (meio(6), px(2)), (meio(26), px(2))], maximo=7)
    et.teias(f, (0, 0, W, H), dist=200)


# ------------------------------------------------------------------- Fase 10
PORTAO_F10 = (1, 3)  # colunas do portao do topo no comeco da fase 10


def topo_da_torre():
    G = 12  # chao (y = 192) numa sala de 14 linhas
    # A arena e a mesma da luta final de antes, deslocada (OX, OY): 320 px de largura entre as
    # grades (o resto da tela vira parede escura, arena_chefe.gd), ressaltos e caixas iguais.
    # Pedido 2026-11-28d: a arena andou 3 blocos para a direita (OX 1280 -> 1328): entre a porta
    # grande e a grade da entrada fica uma antessala de 3 blocos com teto (a passagem da porta
    # para a arena), e os ressaltos viraram MEIO-BLOCOS finos (patamar fino da linha 10: sobe por
    # baixo, BAIXO + PULO desce; o Rei despencando e as caixas pousam neles, o mergulho atravessa).
    OX, OY = 1328, 32
    AC = 3  # colunas que a arena andou
    f = Fase("fase_final", 128, 14, hora=4, andar=4, tema=11)
    m = f.mapa
    m.moldura()
    Y = px(G)
    m.chao(1, 14, G)
    # o portao do topo (colunas 1..3, 48x64 em cima do chao) com a parede ate o teto em cima: o
    # pato entra pela abertura da borda e sai de dentro dele (fim da fase 9 = o mesmo portao). O
    # muro da frente (portao_topo.gd, muro_frente padrao) cobre a coluna 0 entre a ombreira e a
    # borda na altura do portao; em cima dele a parede de tiles fecha ate o teto.
    m.bloco(PORTAO_F10[0], 2, PORTAO_F10[1], G - 5)
    m.escada_sobe(15, G, 2)
    m.chao(17, 24, G - 2)
    m.escada_desce(25, G - 2, 2)
    m.chao(27, 30, G)
    m.chao(35, 55, G)
    # bloco para pular por cima (2 blocos) com um degrau de 1 bloco antes: o pulo simples novo
    # (30 px) nao sobe 32 px de uma vez
    m.bloco(50, 10, 52, 11)
    m.bloco(49, 11, 49, 11)
    m.chao(61, m.cols - 2, G)
    # a porta grande (colunas 88..91) e a parede em cima dela, que segue pela antessala ate a grade
    m.bloco(88, 2, 91 + AC, 5)
    # arena: grades nas colunas 95 e 114, com lintel; ressaltos finos (meio-bloco)
    m.bloco(92 + AC, 2, 92 + AC, 8)
    m.bloco(111 + AC, 2, 111 + AC, 8)
    m.patamar(95 + AC, 97 + AC, 9)
    m.patamar(106 + AC, 108 + AC, 9)
    _aberturas(f, G, G)

    # o tapete vem do fim da fase 9 pela soleira do portao (sem ponta na borda esquerda)
    m.tapete(0, 14, G, ponta_esq=False)  # da coluna 0: o fim da fase8 tem tapete ate a borda
    for a, b in [(27, 30), (35, 48), (53, 55), (61, 91 + AC), (112 + AC, m.cols - 2)]:
        m.tapete(a, b, G)
    m.tapete(18, 23, G - 2)
    _estandartes(f, [5, 20, 40, 64, 72, 80, 86] + [k + AC for k in (98, 104, 116, 122)], y=40)

    f.add("portao_topo", px(PORTAO_F10[0]) + 24, Y, nome="PortaoTopo", modo=1, direcao=1)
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
    # entrar_ate: o pato entra sozinho ate 64 px dentro da arena (a antessala tem 3 blocos)
    f.add("porta_trono", px(90), Y, nome="PortaGrande", entrar_ate=144.0)
    # caixas: uma em cada ressalto fino (pousam nele: caixa.gd usa hits_pe) e uma de reserva no
    # chao, junto da grade da saida (fora do meio da arena, onde o pato desvia); arremessada no
    # Rei ela o atordoa (gaviao_chefe.gd acerto_de_caixa), quica e fica no chao para pegar de novo
    # (nao quebra; fora do mapa volta ao lugar)
    f.add("caixa", 264 + OX, 112 + OY)
    f.add("caixa", 440 + OX, 112 + OY)
    f.add("caixa", 480 + OX, 160 + OY)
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
    f.tochas_auto(evita=[(px(88), 0, px(m.cols), px(G))])
    return f


FASES = {"fase4": corredor_do_rei, "fase5": sala_do_trono, "fase6": escadaria,
         "fase7": vento_forte, "fase_final": topo_da_torre}
