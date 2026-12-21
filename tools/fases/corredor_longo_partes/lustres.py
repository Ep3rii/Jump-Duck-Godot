"""Trecho 3, o salao dos lustres em ida e volta: por baixo ate a outra margem, por cima de volta ate a
alavanca, e por baixo de novo com a grade aberta. Depois, a placa com a grade de 4 segundos."""
from corredor_longo_partes.medidas import ANDAR, F, GRADE_SEGURA, LUSTRES, Y, alvo
from gerar_partes.tiles import meio, px
from gerar_partes.valores_godot import V2

ALTO = F - ANDAR - 1  # o andar de cima do salao
TETO = F - 20
FOSSO = (208, 259)
PENDURA = px(TETO + 1)
# (coluna da pendura, linha do topo do aro, ponto do balanco): fora de compasso com o vizinho
LUSTRES_DE_BAIXO = [(212, F - 1, 0.0), (220, F - 2, 0.5), (228, F - 1, 0.0), (246, F - 2, 0.25), (254, F - 1, 0.75)]
LUSTRES_DE_CIMA = [(250, ALTO - 1, 0.5), (242, ALTO - 2, 0.0), (234, ALTO - 1, 0.5), (226, ALTO - 2, 0.0),
                   (218, ALTO - 1, 0.5)]
RITMO_DE_CIMA = {"periodo": 130, "amplitude": 28.0}  # mais depressa e mais largo que os de baixo
GRADE_DA_ALAVANCA, GRADE_DA_PLACA = 271, 284


def monta_lustres(f):
    m = f.mapa
    m.bloco(LUSTRES[0], 2, LUSTRES[1], TETO)
    m.chao(LUSTRES[0], FOSSO[0] - 1, F)
    m.chao(FOSSO[1] + 1, LUSTRES[1], F)
    m.bloco(204, ALTO, 211, ALTO)  # a margem da alavanca; a esquerda dela se desce ao terreo
    f.fundo.patamar(201, 203, ALTO + 5)
    m.bloco(256, ALTO, 260, ALTO)
    f.fundo.lance(269, F, ANDAR + 1, -1)
    m.bloco(236, F - 4, 238, F - 4)  # ressalto da flor sobre a plataforma movel
    for coluna in (GRADE_DA_ALAVANCA, GRADE_DA_PLACA):  # parede em cima das grades
        m.bloco(coluna, TETO + 1, coluna, F - 4)
    m.tapete(FOSSO[1] + 1, LUSTRES[1], F)


def objetos_dos_lustres(f):
    f.add("checkpoint", meio(205), Y)
    for coluna, linha, ponto in LUSTRES_DE_BAIXO:
        f.add("lustre", px(coluna), PENDURA, comprimento=float(px(linha) - PENDURA), fase_inicial=ponto)
    for coluna, linha, ponto in LUSTRES_DE_CIMA:
        f.add("lustre", px(coluna), PENDURA, comprimento=float(px(linha) - PENDURA), fase_inicial=ponto,
              **RITMO_DE_CIMA)
    f.add("plataforma", px(233), Y, tiles_w=3, deslocamento=V2((80, 0)))
    f.add("flor", meio(237), px(F - 4))
    f.add("checkpoint", meio(263), Y)
    grade = f.add("porta", px(GRADE_DA_ALAVANCA), Y, nome="GradeAlavanca", estilo_grade=True)
    f.add("acionador_toque", meio(207), px(ALTO), nome="Alavanca", aparencia="alavanca", so_liga=True, alvos=alvo(grade))
    grade = f.add("porta", px(GRADE_DA_PLACA), Y, nome="Grade1", estilo_grade=True, fecha_depois=GRADE_SEGURA)
    f.add("placa", px(276), Y, nome="PlacaGrade1", tiles_w=2, alvos=alvo(grade))
    f.add("vida", meio(287), Y)
