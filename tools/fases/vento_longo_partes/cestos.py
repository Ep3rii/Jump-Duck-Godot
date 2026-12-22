"""Trecho 3, o vao dos cestos: 28 blocos sem chao. O vento sopra para um lado, para e sopra de volta; os
cestos so andam enquanto ele sopra e se encontram no meio do vao, onde o pato troca de um para o outro."""
from gerar_partes.andar import bloco, premio, reserva_trecho, sobe_escada
from gerar_partes.tiles import px
from gerar_partes.valores_godot import NP
from vento_longo_partes.medidas import ALTURA_MURALHA
from vento_longo_partes.muralha import FIM_DO_CAMINHO, poe_arcos, poe_escada_curta, poe_telhado

BORDA = 21  # u em que o chao acaba
VAO = FIM_DO_CAMINHO - BORDA
SOPRANDO, CALMARIA = 180, 80
ALTURA_DO_CABO = 64
# do comeco do vao ao meio do cesto, quanto anda, velocidade e se vai pelo cabo de volta
DOIS_CESTOS = ((24, 156, 1.0, False), (424, -156, 1.0, True))
TRES_CESTOS = ((24, 80, 0.5, False), (264, -80, 0.5, True), (344, 80, 0.5, False))


def _ventos(f, alto, numero):
    """Uma rajada para cada lado, em meio ciclo de atraso: nunca sopram juntas. Comecam 1 bloco para
    dentro do vao: quem espera na beirada nao pode ser empurrado."""
    nomes = []
    for i, nome in enumerate(("Ida", "Volta")):
        para_direita = alto.para_direita == (i == 0)
        caminho = f.add("vento", px(alto.coluna(BORDA + 1, VAO - 2)), alto.y() + 32, nome="%s%d" % (nome, numero),
                        tiles_w=VAO - 2, tiles_h=8, direcao=0 if para_direita else 1, forca=0.5, rajada=True,
                        tempo_ligado=SOPRANDO, tempo_desligado=SOPRANDO + 2 * CALMARIA,
                        atraso=i * (SOPRANDO + CALMARIA))
        nomes.append(NP("../../" + caminho))
    return nomes if alto.para_direita else nomes[::-1]


def _vao(f, indice, cestos):
    baixo, alto = poe_telhado(f, indice)
    numero = indice - 7
    bloco(f, alto, 0, BORDA, 0)
    bloco(f, alto, FIM_DO_CAMINHO, 58 - FIM_DO_CAMINHO, 0)
    poe_escada_curta(f, baixo, alto, 1)
    poe_arcos(f, alto, [(BORDA, VAO)], 1)
    direita, esquerda = _ventos(f, alto, numero)
    f.add("cabo_da_ponte", px(alto.coluna(BORDA - 1, VAO + 2)), alto.y() - ALTURA_DO_CABO, nome="Cabo%d" % numero,
          vao_tiles=VAO + 2, poste_tiles=ALTURA_DO_CABO // 16)
    borda = px(alto.coluna(BORDA)) + (0 if alto.para_direita else 16)
    for meio, curso, velocidade, volta in cestos:
        f.add("cesto_vento", borda + alto.sentido * meio, alto.y(),
              nome="Cesto%d" % f.proximo_numero("Cesto"), curso=float(curso * alto.sentido), velocidade=velocidade,
              cabo_de_volta=volta, altura_do_cabo=float(ALTURA_DO_CABO), vento_direita=direita,
              vento_esquerda=esquerda)
    reserva_trecho(f, alto, BORDA - 1, VAO + 2)
    return baixo, alto


def monta_cestos(f):
    baixo, primeiro = _vao(f, 8, DOIS_CESTOS)
    premio(f, primeiro, "flor", u=4)
    f.add("vida", baixo.x(52), baixo.y())
    sobe_escada(f, primeiro)
    baixo, segundo = _vao(f, 9, TRES_CESTOS)
    f.add("flor", baixo.x(52), baixo.y())
    f.add("corvo", segundo.x(34), segundo.y(3), alcance=64.0)
    sobe_escada(f, segundo, grossura=2)


assert ALTURA_DO_CABO < 16 * (ALTURA_MURALHA - 1), "o cabo tem de passar por baixo do telhado de cima"
