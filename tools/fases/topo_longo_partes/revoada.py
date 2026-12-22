"""Trecho 4, a revoada: dois bandos lado a lado levam o pato pelo ceu, de torre em torre. O Rei marca um
deles e mergulha; o pato pula para o outro. Cada travessia sobe mais e da menos descanso."""
from gerar_partes.tiles import meio, px
from gerar_partes.valores_godot import NP
from topo_longo_partes.medidas import ARENA, ARENA_LINHA, AVE, F, REVOADA, VIVEIRO, bando, cacada

QUANTAS = 4
ENTRE_OS_DOIS = 48  # px de vao: um pulo simples
FOLGA = 24  # px entre a beira da torre e o primeiro bando
ROTA = 34  # colunas que o bando leva o pato
MARGEM = 334
TORRINHAS = [(383, 389, F - 2), (438, 444, F - 4)]  # colunas e linha do topo
NINHO = (px(sum(VIVEIRO) // 2), px(8))
DESCANSOS = [90, 75, 60]  # quadros entre dois mergulhos, por travessia


def _par(f, travessia, borda, linha, sobe):
    """Dois bandos que voam juntos; 'borda' = x px da beira de onde se parte."""
    largura = QUANTAS * AVE
    nomes = ["Revoada%d" % (travessia * 2 + i) for i in (1, 2)]
    caminhos = []
    for i, nome in enumerate(nomes):
        pouso = (borda + FOLGA + largura // 2 + i * (largura + ENTRE_OS_DOIS), px(linha))
        caminhos.append(bando(f, nome, NINHO, pouso, QUANTAS, por=[(NINHO[0] + 300, px(4))],
                              rota=(px(ROTA), -px(sobe)), par=NP("../" + nomes[1 - i])))
    return caminhos


def _travessias(f):
    beiras = [(MARGEM, F)] + [(ate, linha) for _, ate, linha in TORRINHAS]
    chegadas = [(de, linha) for de, _, linha in TORRINHAS] + [(ARENA[0], ARENA_LINHA)]
    soltos = []
    for i, ((sai, linha), (chega, linha_da_chegada)) in enumerate(zip(beiras, chegadas)):
        soltos += _par(f, i, px(sai + 1), linha, linha - linha_da_chegada)
        cacada(f, "CacadaNoCeu%d" % (i + 1), sai + 1, chega - 1, 5, F, descanso=DESCANSOS[i])
    return soltos


def monta_revoada(f):
    """Devolve os caminhos dos bandos, que as trancas do viveiro soltam."""
    f.mapa.chao(REVOADA[0], MARGEM, F)
    f.add("checkpoint", meio(327), px(F))
    for de, ate, linha in TORRINHAS:
        f.mapa.chao(de, ate, linha)
        f.add("checkpoint", meio(de + 2), px(linha))
    f.add("flor", meio(TORRINHAS[0][0] + 4), px(TORRINHAS[0][2]))
    f.add("gaviaozinho", meio(329), px(F) - 40, alcance=48.0)
    f.add("corvo", meio(412), px(13), alcance=64.0)
    f.add("corvo", meio(468), px(11), alcance=64.0)
    return _travessias(f)
