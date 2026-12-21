"""Objetos do Corredor do Rei longo: itens, inimigos e os mecanismos de cada trecho."""
from corredor_longo_partes.medidas import F, GRADE_SEGURA, TETO_LUSTRES, Y
from fases_torre_partes.comum import saida
from gerar_partes.tiles import meio, px
from gerar_partes.valores_godot import NPA, R2, V2

TETO_DOS_LUSTRES = px(TETO_LUSTRES + 1)
# (coluna da pendura, linha do topo do aro, ponto do balanco): fora de compasso com o vizinho
LUSTRES = [(212, F - 1, 0.0), (220, F - 2, 0.5), (228, F - 1, 0.0), (246, F - 2, 0.25), (254, F - 1, 0.75)]
# (coluna, linha do chao em que ele patrulha)
GAVIOEZINHOS = [(45, F - 3), (91, F), (112, F), (149, F - 9), (150, F), (281, F), (316, F - 5), (350, F)]


def _retangulo(x0, y0, x1, y1):
    """Rect2 do Godot (x, y, largura, altura) a partir dos cantos."""
    return R2((x0, y0, x1 - x0, y1 - y0))


def _portaria(f):
    f.add("player", 72, Y)
    f.add("dica", meio(30), Y, texto="O CORREDOR DO REI LEVA À SALA DO TRONO.|A PATA ESTÁ PRESA LÁ NO ALTO DA TORRE!")
    f.add("chave", meio(61), px(F - 3))
    f.add("porta", px(67), Y, trancada=True)
    f.add("checkpoint", meio(70), Y)
    f.add("flor", meio(85), px(F - 5))
    f.add("chave", meio(78), px(F - 10))
    f.add("porta", px(97), Y, trancada=True)
    f.add("checkpoint", meio(99), Y)


def _biblioteca(f):
    f.add("flor", meio(120), px(F - 7))
    f.add("vida", meio(129), px(F - 10))
    f.add("checkpoint", meio(136), px(F - 9))
    f.add("flor", meio(159), px(F - 9))
    caixas = [f.add("caixa", meio(col), Y, nome="CaixaEstante%d" % n) for n, col in ((1, 164), (2, 184))]
    f.add("flor", meio(178), px(F - 5))
    # a prateleira alta so serve para a flor: a guarda devolve a caixa que para fora do salao de baixo
    f.add("guarda_caixas", 0, 0, nome="GuardaBiblioteca", caixas=NPA(["../../" + c for c in caixas]),
          alcance=_retangulo(px(138), px(F - 8), px(200), Y + 48),
          lado=_retangulo(px(138), px(F - 8), px(200), Y + 48))


def _lustres(f):
    f.add("checkpoint", meio(203), Y)
    for col, linha, fase in LUSTRES:
        f.add("lustre", px(col), TETO_DOS_LUSTRES, comprimento=float(px(linha) - TETO_DOS_LUSTRES),
              fase_inicial=fase)
    f.add("plataforma", px(233), Y, tiles_w=3, deslocamento=V2((80, 0)))
    f.add("flor", meio(237), px(F - 4))
    f.add("checkpoint", meio(262), Y)
    grade = f.add("porta", px(271), Y, nome="Grade1", estilo_grade=True, fecha_depois=GRADE_SEGURA)
    f.add("placa", px(265), Y, nome="PlacaGrade1", tiles_w=2, alvos=NPA(["../../" + grade]))


def _antecamara(f):
    caixa = f.add("caixa", meio(292), Y, nome="CaixaGrade")
    grade = f.add("porta", px(338), Y, nome="Grade2", estilo_grade=True, fecha_depois=GRADE_SEGURA)
    f.add("placa", px(294), Y, nome="PlacaGrade2", tiles_w=2, alvos=NPA(["../../" + grade]))
    f.add("guarda_caixas", 0, 0, nome="GuardaGrade", caixas=NPA(["../../" + caixa]),
          alcance=_retangulo(px(260), 0, px(338) + 24, Y + 48), lado=_retangulo(px(260), 0, px(338), Y + 48))
    f.add("flor", meio(318), px(F - 5))
    caixa_porta = f.add("caixa", meio(358), Y, nome="Caixa1")
    porta = f.add("porta", px(374), Y, nome="PortaPlaca")
    f.add("placa", px(366), Y, alvos=NPA(["../../" + porta]))
    f.add("guarda_caixas", 0, 0, nome="GuardaPorta", caixas=NPA(["../../" + caixa_porta]),
          alcance=_retangulo(px(339), 0, px(374) + 24, Y + 48), lado=_retangulo(px(339), 0, px(374), Y + 48))
    f.add("checkpoint", meio(378), Y)
    f.add("vida", meio(384), Y)
    saida(f, F)


def monta_objetos(f):
    _portaria(f)
    _biblioteca(f)
    _lustres(f)
    _antecamara(f)
    for col, linha in GAVIOEZINHOS:
        f.add("gaviaozinho", meio(col), px(linha) - 40)
