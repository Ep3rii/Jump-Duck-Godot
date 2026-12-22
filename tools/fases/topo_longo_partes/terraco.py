"""Trecho 1, o terraco: a primeira gaiola, num lugar em que cair so custa subir de volta, e a segunda, no
alto, que solta o bando que leva o pato por cima do vazio."""
from gerar_partes.tiles import meio, px
from topo_longo_partes.medidas import F, alvo, bando, comodo, guarda

CASINHA_ATE = 10
PEDESTAL = (35, 36)
VAO_SEGURO = (40, 49)
FUNDO_DO_VAO = F + 4
MIRANTE = (63, 68)  # o alto da segunda gaiola
MIRANTE_LINHA = F - 6
VAZIO = (69, 88)


def _casinha(f):
    m = f.mapa
    m.bloco(0, F - 9, CASINHA_ATE, F - 4)
    comodo(f, 0, F - 3, CASINHA_ATE - 1, F - 1)
    m.tapete(0, 14, F, ponta_esq=False)
    f.add("porta", px(CASINHA_ATE), px(F), nome="PortaCasinha", abre_com_sinal=False)
    f.add("player", 40, px(F))
    f.tocha(px(6), px(F) - 28)


def _primeira_gaiola(f):
    m = f.mapa
    m.escada_sobe(16, F, 2)
    m.chao(18, 24, F - 2)
    m.escada_desce(25, F - 2, 2)
    m.chao(27, VAO_SEGURO[0] - 1, F)
    m.chao(*VAO_SEGURO, FUNDO_DO_VAO)
    m.bloco(PEDESTAL[0], F - 1, PEDESTAL[1], F - 1)
    f.fundo.lance(VAO_SEGURO[0] + 3, FUNDO_DO_VAO, 4, -1)
    caixa = f.add("caixa", meio(22), px(F - 2), nome="CaixaDoTerraco")
    guarda(f, "GuardaTerraco", caixa, (11, 0, VAO_SEGURO[1], FUNDO_DO_VAO))
    gaiola = (px(PEDESTAL[1]), px(F - 1) - 20)
    pouso = (px(sum(VAO_SEGURO) + 1) // 2, px(F))
    solto = bando(f, "Bando1", gaiola, pouso, quantas=6, por=[(gaiola[0] + 40, gaiola[1] - 60)])
    f.add("gaiola_presa", gaiola[0], px(F - 1), nome="Gaiola1", alvos=alvo(solto))


def _segunda_gaiola(f):
    m = f.mapa
    m.chao(VAO_SEGURO[1] + 1, MIRANTE[1], F)
    m.bloco(*(MIRANTE[0], MIRANTE_LINHA, MIRANTE[1], MIRANTE_LINHA))
    f.fundo.lance(MIRANTE[0] - 6, F, 6, 1)
    m.bloco(53, F - 3, 54, F - 3)
    f.add("flor", meio(53), px(F - 3))
    f.add("checkpoint", meio(51), px(F))
    caixa = f.add("caixa", meio(55), px(F), nome="CaixaDoMirante")
    guarda(f, "GuardaMirante", caixa, (VAO_SEGURO[1] + 1, 0, MIRANTE[1], F))
    f.add("gaviaozinho", meio(95), px(F) - 40, alcance=48.0)
    gaiola = (px(MIRANTE[1]), px(MIRANTE_LINHA) - 20)
    solto = bando(f, "Bando2", gaiola, (px(72), px(F)), quantas=5, por=[(gaiola[0] + 60, gaiola[1] - 30)],
                  rota=(px(13), 0))
    f.add("gaiola_presa", gaiola[0], px(MIRANTE_LINHA), nome="Gaiola2", alvos=alvo(solto))
    m.chao(VAZIO[1] + 1, 99, F)
    f.add("checkpoint", meio(91), px(F))


def monta_terraco(f):
    f.mapa.chao(1, 15, F)
    f.mapa.chao(0, 0, F)
    _casinha(f)
    _primeira_gaiola(f)
    _segunda_gaiola(f)
