"""Trecho 4, a chamine: dois tubos de vento que ligam e desligam um depois do outro. Cada lance sobe por
um tubo e cruza um patamar de pedras soltas ate o outro. No alto, o salao da saida."""
from fases_torre_partes.comum import saida
from gerar_partes.tiles import meio, px
from gerar_partes.valores_godot import R2I
from vento_longo_partes.medidas import (ALTURA_DO_LANCE, COLUNAS, LANCES_DA_CHAMINE, PISO_DA_CHAMINE,
                                        PISO_DO_SALAO)

TUBO = 4  # colunas
ESQUERDA, DIREITA = 19, 37  # coluna em que comeca cada tubo
FIM = DIREITA + TUBO - 1
PEDRAS = (27, 31)  # colunas das pedras soltas (2 blocos cada) de um patamar
SOPRANDO = 140
NICHO = 5  # colunas para dentro da parede


def _lance(f, numero):
    """Lances pares pelo tubo da esquerda, impares pelo da direita."""
    base = PISO_DA_CHAMINE - ALTURA_DO_LANCE * numero
    tubo = ESQUERDA if numero % 2 == 0 else DIREITA
    f.add("vento", px(tubo), px(base), nome="Tubo%d" % (numero + 1), tiles_w=TUBO, tiles_h=ALTURA_DO_LANCE + 2,
          direcao=2, forca=0.5, rajada=True, tempo_ligado=SOPRANDO, tempo_desligado=SOPRANDO,
          atraso=SOPRANDO * (numero % 2))
    f.add("veneziana", px(tubo) + 32, px(base) + 8, nome="Respiro%d" % (numero + 1), aparencia="respiro")
    return base - ALTURA_DO_LANCE, tubo


def _patamar(f, linha, tubo):
    m = f.mapa
    m.bloco(ESQUERDA, linha, FIM, linha)
    m.vazio(tubo, linha, tubo + TUBO - 1, linha)
    for coluna in PEDRAS:
        m.vazio(coluna, linha, coluna + 1, linha)
        f.add("plataforma_cai", px(coluna), px(linha + 1), nome="PedraChamine%d" % f.proximo_numero("PedraChamine"),
              tiles_w=2)


def _nicho(f, linha, lado, tipo):
    """Sala de 5 blocos na parede, ao pe do tubo, com um premio no fundo."""
    primeira = ESQUERDA - NICHO if lado < 0 else FIM + 1
    f.mapa.vazio(primeira, linha - 3, primeira + NICHO - 1, linha - 1)
    f.add(tipo, meio(primeira + 1 if lado < 0 else primeira + NICHO - 2), px(linha))


def _pena(f, linha):
    """Duas celulas falsas na parede ao pe do tubo da esquerda."""
    celulas = (ESQUERDA - 2, linha - 2, 2, 2)
    f.add("parede_falsa", 0, 0, nome="ParedeFalsa", celulas=R2I(celulas))
    f.add("pena_dourada", px(ESQUERDA - 1), px(linha), nome="PenaDourada")


def poe_paredes(f):
    """O macico em volta: so o corredor da chegada e a chamine sao ocos."""
    m = f.mapa
    m.bloco(1, PISO_DO_SALAO, COLUNAS - 2, PISO_DA_CHAMINE + 1)
    m.vazio(1, PISO_DA_CHAMINE - 6, ESQUERDA - 1, PISO_DA_CHAMINE - 1)
    m.vazio(ESQUERDA, PISO_DO_SALAO + 1, FIM, PISO_DA_CHAMINE - 1)


def monta_chamine(f):
    f.add("checkpoint", meio(12), px(PISO_DA_CHAMINE))
    f.add("gaviaozinho", meio(28), px(PISO_DA_CHAMINE) - 20, alcance=40.0)
    linhas = []
    for numero in range(LANCES_DA_CHAMINE):
        linha, tubo = _lance(f, numero)
        linhas.append(linha)
        if numero < LANCES_DA_CHAMINE - 1:
            _patamar(f, linha, tubo)
        else:
            f.mapa.vazio(tubo, linha, tubo + TUBO - 1, linha)
    _nicho(f, linhas[1], -1, "flor")
    _nicho(f, linhas[2], 1, "vida")
    _pena(f, linhas[3])
    f.add("corvo", meio(28), px(linhas[2] - 5), alcance=48.0)
    _salao(f)


def _salao(f):
    piso = PISO_DO_SALAO
    f.mapa.tapete(FIM + 6, COLUNAS - 1, piso, ponta_dir=False)  # emenda com o poco alto
    f.abertura(COLUNAS - 1, piso)
    f.add("gaviaozinho", meio(24), px(piso) - 20, alcance=48.0)
    saida(f, piso)
