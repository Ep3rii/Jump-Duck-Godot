"""Os estados do gaviao chefe (voo, grito, mergulho, investida e atordoado), 16 quadros cada."""
import math

from chefes_partes.desenho import amplia2, estrela
from chefes_partes.gaviao_cores import G_CONT, G_PIVO
from chefes_partes.gaviao_pose import gaviao_pose
from inimigos_partes.desenho_16 import desloca

# mergulho: a asa fecha por etapas (aberta no alto -> colada nas costas) e o corpo vai
# inclinando ate a diagonal; 12..15 = asa fechada, so as pontas tremendo com o vento (o jogo
# toca 0..11 uma vez no comeco do mergulho e repete 12..15)
G_MERG_ASA = [64, 58, 51, 44, 37, 30, 24, 18, 13, 9, 6, 4, 4, 7, 3, 6]
G_MERG_ROT = [18, 21, 24, 27, 30, 33, 36, 39, 41, 43, 44, 45, 45, 46, 45, 46]


def gaviao_voo(ang, dy, nivel, grito=False, dx=0, cabeca=(35, 18)):
    """Pose de voo (ou grito) em 48x48. ang = angulo da asa (graus)."""
    return gaviao_pose(nivel, ang, dy=dy, dx=dx, grito=grito, cabeca=cabeca)


def gaviao_mergulho(i, nivel):
    t = min(i, 11) / 11.0
    treme = (0, 1, 1, 0)[i % 4] if i >= 12 else 0
    return gaviao_pose(nivel, G_MERG_ASA[i], k_asa=1.0 - 0.2 * t, k_longe=0.85 - 0.13 * t,
                       patas="nenhuma", rot=G_MERG_ROT[i], giro=(-2, -2 + treme))


def gaviao_investida(i, nivel):
    """Rasante rente ao chao: o corpo gordo um pouco inclinado para a frente, asas batendo curto
    e rapido (2 batidas em 16 quadros), o corpo avancando e recuando ate 3 px no ciclo e as
    garras esticadas a frente. A linha mais baixa (garras) fica em G_PIVO[1] + 8: na investida o
    centro anda em chao - 9."""
    ang = 26 + 30 * math.cos(2 * math.pi * i / 8.0)
    avanco = (0, 0, 1, 2, 3, 3, 2, 1)[i // 2] - 1  # 1 avanco por ciclo de 16 (2 batidas)
    cv = gaviao_pose(nivel, ang, dx=avanco, patas="garras", rot=8, k_longe=0.8)
    fundo = max((y for y in range(cv.h) for x in range(cv.w) if cv.px[y][x] is not None
                 and cv.part[y][x] == "pata"), default=G_PIVO[1] + 8)
    return desloca(cv, 0, G_PIVO[1] + 8 - fundo)


def gaviao_atordoado(ang0, nivel, i=0):
    """Caido de brucos no chao: o mesmo corpo redondo, achatado embaixo pelo piso, a cabeca
    deitada com olho em X, a asa de perto largada no chao, a de longe mole nas costas, o peito
    respirando (sobe e desce 1 px) e 3 estrelas em "+" girando acima da cabeca (ang0)."""
    resp = (0, 0, 1, 1)[(i // 2) % 4]
    ang = -12 + 3 * math.sin(2 * math.pi * i / 16.0)
    cv = gaviao_pose(nivel, ang, dy=7 + resp, k_asa=0.9, ang_longe=14 + 4 * math.sin(2 * math.pi * i / 16.0 + 1.0),
                     k_longe=0.75, patas="nenhuma", cabeca=(36, 18 + (1 - resp)), rot=4, chao=41,
                     tonto=True, bico_aberto=(i // 4) % 2 == 1)
    for k in range(3):
        a = ang0 + k * 2.094
        estrela(cv, 35 + int(round(9 * math.cos(a))), 10 + int(round(4.4 * math.sin(a))), contorno=G_CONT)
    return cv


def gaviao(q, nivel=0):
    """80 quadros de 48x48 (grade de 96), 16 por estado: 0..15 voo; 16..31 grito (asa no
    alto batendo, bico aberto, cabeca e corpo tremendo); 32..47 mergulho (0..11 a asa fecha
    por etapas, 12..15 repetem); 48..63 investida (asas batendo, corpo avancando); 64..79
    atordoado. Todas as poses usam o mesmo corpo gordo do voo (gaviao_pose).
    nivel = dano acumulado (0 = inteiro ... 4 = muito machucado), cada estagio soma algo novo:
    1 topete arrepiado, tres penas faltando na asa, pena de cima da cauda arrancada, peito e
    bico sem brilho; 2 olho roxo inchado e a pena do meio da asa arrancada; 3 todas as cores
    apagadas, peito arrepiado e bico lascado; 4 ponta da asa e cauda depenadas, topete maior e
    falha de pele no pescoco."""
    bloco, i = divmod(q, 16)
    if bloco == 0:
        ang = 18 + 54 * math.cos(2 * math.pi * i / 16.0)
        dy = int(round(math.cos(2 * math.pi * (i - 3) / 16.0)))
        cv = gaviao_voo(ang, dy, nivel)
    elif bloco == 1:
        ang = 58 + 16 * math.cos(2 * math.pi * i * 3 / 16.0)
        cv = gaviao_voo(ang, (0, 0, -1, -1)[(i // 4) % 4], nivel, grito=True,
                        dx=(0, 1, 0, -1)[(i // 2) % 4], cabeca=(35, 18 - (i % 2)))
    elif bloco == 2:
        cv = gaviao_mergulho(i, nivel)
    elif bloco == 3:
        cv = gaviao_investida(i, nivel)
    else:
        cv = gaviao_atordoado(i * 2 * math.pi / 16.0, nivel, i)
    return amplia2(cv)
