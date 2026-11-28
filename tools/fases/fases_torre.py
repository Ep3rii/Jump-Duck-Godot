"""Desenho das fases reconstruidas da torre (gerar.py monta as cenas).
  fase4      -> Fase 5  O CORREDOR DO REI: o pato entra na torre (portal_torre) e segue um corredor
                real (tapete, estandartes, escadas) ate a porta da sala do trono (portal_trono).
  fase5      -> Fase 6  A SALA DO TRONO: entra pela porta do trono; poucos inimigos; no fim, a arena
                do trono: fala curta do Rei Gaviao, duelo de 5 golpes so com mergulhos; ele desafia o
                pato, deixa cair a chave dourada e voa para o topo. Saida: portal_escadaria.
  fase_final -> Fase 10 O TOPO DA TORRE: corredor longo ate a porta grande (so abre com a chave
                dourada; a camera nao mostra o outro lado); o pato entra, o Rei fala e a luta final
                comeca. Saida depois da vitoria: portal_vento (a sacada)."""
from gerar import Fase, PSA, NP, NPA, PV2, R2, V2, meio, px

F = 15  # linha da superficie do chao nas fases de 18 linhas (y = 240)


def _tapete(f, c0, c1, chao_px):
    f.add("decoracao", meio(c0), chao_px, tipo=15, tiles_w=c1 - c0 + 1)


def _estandartes(f, cols, y=48):
    for c in cols:
        f.add("decoracao", meio(c), y, tipo=14)


# ------------------------------------------------------------------- Fase 5
def corredor_do_rei():
    f = Fase("fase4", 170, 18, hora=3, andar=0, portal_inicio="portal_torre")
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

    # enfeites do corredor real
    for a, b in [(1, 13), (33, 44), (46, 50), (54, 62), (105, 108), (118, 123), (132, 168)]:
        _tapete(f, a, b, Y)
    _tapete(f, 18, 28, px(F - 3))
    _tapete(f, 86, 98, px(F - 5))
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
    # fim estendido: a porta da sala do trono
    f.add("saida", 2600, Y, nome="Saida", portal="portal_trono")
    return f


# ------------------------------------------------------------------- Fase 6
def sala_do_trono():
    f = Fase("fase5", 113, 18, hora=3, andar=1, portal_inicio="portal_trono")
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

    for a, b in [(1, 15), (30, 35), (42, 73), (75, 96), (98, 111)]:
        _tapete(f, a, b, Y)
    _tapete(f, 19, 26, px(F - 2))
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
    # fim estendido: a escadaria (so com a chave dourada na mao)
    f.add("saida", 1704, Y, nome="Saida", portal="portal_escadaria", exige_chave_rei=True)
    return f


# ------------------------------------------------------------------- Fase 10
def topo_da_torre():
    G = 12  # chao (y = 192) numa sala de 14 linhas
    # A arena e a mesma da luta final de antes, deslocada (OX, OY): 320 px de largura entre as
    # grades (o resto da tela vira parede escura, arena_chefe.gd), ressaltos e caixas iguais.
    OX, OY = 1280, 32
    f = Fase("fase_final", 125, 14, hora=4, andar=4, portal_inicio="portal_topo")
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

    for a, b in [(1, 14), (27, 30), (35, 49), (53, 55), (61, 86), (112, 123)]:
        _tapete(f, a, b, Y)
    _tapete(f, 18, 23, px(G - 2))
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
    f.add("saida", meio(118), Y, nome="Saida", portal="portal_vento")
    return f


FASES = {"fase4": corredor_do_rei, "fase5": sala_do_trono, "fase_final": topo_da_torre}
