"""Trechos 2 e 3, do lado de fora: cada passeio corre 7 linhas acima de um telhado inteiro. Quem cai
perde 1 coracao, volta pelo telhado e sobe pela escada curta do comeco (decisao do dono)."""
from gerar_partes.andar import abre, bloco, premio, sobe_escada
from gerar_partes.tiles import px
from gerar_partes.valores_godot import PI
from vento_longo_partes.medidas import ALTURA_MURALHA, passeio, telhado

PE_DA_ESCADA = 12
FIM_DO_CAMINHO = 49  # u em que comeca o patio da escada do fim
GROSSURA = 2
AMEIAS = (22, 30, 38, 46)  # os 2 blocos antes de cada uma sao firmes: e ali que se espera
VENDAVAL = (20, 29)  # u, largura
FORCA = 2.6
SOPRANDO, CALMARIA = 110, 150


def poe_telhado(f, indice):
    """O telhado, com o checkpoint de quem chega, e a escada curta ate o passeio."""
    baixo = telhado(indice)
    f.add("telhado_torre", px(1), baixo.y(), tiles_w=58)
    f.add("checkpoint", baixo.x(PE_DA_ESCADA - 1), baixo.y())
    return baixo, passeio(indice)


def poe_escada_curta(f, baixo, alto, grossura):
    abre(f, alto, PE_DA_ESCADA + 2, ALTURA_MURALHA - 2, 0, grossura)
    f.fundo.lance(baixo.coluna(PE_DA_ESCADA), baixo.piso, ALTURA_MURALHA, baixo.sentido)


def poe_arcos(f, alto, fossos, grossura):
    """Pilares sob o passeio, fora dos fossos e das escadas."""
    livres = [u for u in range(3, 56, 9) if not any(a - 2 <= u <= a + n + 1 for a, n in fossos + [(PE_DA_ESCADA, ALTURA_MURALHA)])]
    colunas = sorted(alto.coluna(u) for u in livres)
    f.add("arcada_muralha", 0, alto.y() + grossura * 16, pilares=PI(colunas), tiles_h=ALTURA_MURALHA - grossura)


def _passeio(f, indice, fossos, atraso):
    baixo, alto = poe_telhado(f, indice)
    bloco(f, alto, 0, 58, 0, GROSSURA)
    poe_escada_curta(f, baixo, alto, GROSSURA)
    for u, largura in fossos:
        abre(f, alto, u, largura, 0, GROSSURA)
    for u in AMEIAS:
        f.add("ameia_abrigo", px(alto.coluna(u)), alto.y())
    poe_arcos(f, alto, fossos, GROSSURA)
    f.add("vento", px(alto.coluna(*VENDAVAL)), alto.y(), nome="Vendaval%d" % (indice - 4), tiles_w=VENDAVAL[1],
          tiles_h=ALTURA_MURALHA - 1, direcao=1 if alto.para_direita else 0, forca=FORCA, aceleracao=0.2,
          vendaval=True, rajada=True, tempo_ligado=SOPRANDO, tempo_desligado=CALMARIA, atraso=atraso)
    return baixo, alto


def monta_muralha(f):
    """Tres passeios: poucos fossos, um fosso por corrida e, no ultimo, pedras soltas no meio deles."""
    _, primeiro = _passeio(f, 5, [(33, 2), (41, 2)], atraso=0)
    premio(f, primeiro, "flor", u=4)
    sobe_escada(f, primeiro)
    baixo, segundo = _passeio(f, 6, [(25, 2), (33, 2), (41, 2)], atraso=60)
    f.add("flor", baixo.x(52), baixo.y())
    f.add("corvo", segundo.x(33), segundo.y(5), alcance=64.0)
    sobe_escada(f, segundo)
    largos = [(24, 4), (32, 4), (40, 4)]
    baixo, terceiro = _passeio(f, 7, largos, atraso=120)
    for u, _ in largos:
        f.add("plataforma_cai", px(terceiro.coluna(u + 1, 2)), terceiro.y() + 16,
              nome="PedraSolta%d" % f.proximo_numero("PedraSolta"), tiles_w=2)
    f.add("gaviaozinho", baixo.x(34), baixo.y() - 20, alcance=48.0)
    premio(f, terceiro, "flor", u=4)
    sobe_escada(f, terceiro)


assert VENDAVAL[0] + VENDAVAL[1] == FIM_DO_CAMINHO
