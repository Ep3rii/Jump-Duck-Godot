"""O corpo redondo e gordo do gaviao chefe: todas as poses saem dele, so mudando asa, cabeca,
patas e o giro do corpo inteiro (mergulho e investida)."""
from itertools import product

from chefes_partes.desenho import gira, vazio
from chefes_partes.gaviao_asa import asa_detalhe, asa_pts
from chefes_partes.gaviao_cabeca import apaga_cores, cabeca as desenha_cabeca, falha, olho, olho_x
from chefes_partes.gaviao_cauda import cauda_det, cauda_det_girada, cauda_leque
from chefes_partes.gaviao_cores import (G_ASA, G_ASA_LONGE, G_BARRIGA, G_CONT, G_CONT_DENTRO,
                                        G_CORPO, G_LADO, G_LUZ, G_PATA, G_PATA_CONT)
from chefes_partes.gaviao_giro import GiroDoCorpo
from estilo import Desenho

G_JUNTAS = [("asa", "corpo"), ("asa", "cabeca"), ("asa", "cauda"), ("cabeca", "corpo"), ("bico", "cabeca"),
            ("asa_longe", "corpo"), ("asa_longe", "cabeca"), ("asa_longe", "cauda"), ("cauda", "corpo"),
            ("boca", "bico")]
MARCAS_DO_PEITO = ((25, 31), (26, 31), (30, 33), (31, 33), (26, 35), (27, 35))
FALHA_NO_PESCOCO = ((30, 22), (31, 22), (29, 23), (30, 23), (31, 23))
CAUDA_Y = 21


def acabamento(d, juntas):
    """Contorno de 1 px; as linhas de dentro no marrom escuro, so a borda de fora no mais escuro
    (o bico fica todo no escuro)."""
    d.contorno({"corpo": G_CONT, "cabeca": G_CONT, "asa": G_CONT, "asa_longe": G_CONT, "cauda": G_CONT,
                "bico": G_CONT, "pata": G_PATA_CONT, "boca": G_CONT}, juntas=juntas)
    cv = d.cv
    for y, x in product(range(cv.h), range(cv.w)):
        if cv.px[y][x] != G_CONT or cv.part[y][x] == "bico":
            continue
        if not any(vazio(cv, x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            cv.px[y][x] = G_CONT_DENTRO
    return cv


def _corpo_gordo(d, nivel, dx, dy, rot):
    """Corpo gordo e peito cheio; com 5+ golpes as penas do peito arrepiadas (no mergulho girado
    viram fiapos soltos, entao so com o corpo quase reto)."""
    d.elipse(22 + dx, 28 + dy, 13.0, 10.0, G_CORPO, "corpo")
    d.elipse(28 + dx, 30 + dy, 8.0, 7.0, G_CORPO, "corpo")
    d.elipse(28 + dx, 32 + dy, 7.0, 5.5, G_BARRIGA, None, so=["corpo"])
    if nivel >= 3 and abs(rot) <= 10:
        for px_, h in ((22, 2), (26, 3), (31, 2)):
            d.rect(px_ + dx, 38 + dy, 1, h, G_BARRIGA, "corpo")


def _patas(d, patas, dx, dy):
    """recolhidas = sob a barriga; garras = esticadas para a frente, garras abertas."""
    if patas == "recolhidas":
        d.rect(23 + dx, 37 + dy, 4, 3, G_PATA, "pata")
        d.rect(29 + dx, 37 + dy, 4, 3, G_PATA, "pata")
        return
    if patas != "garras":
        return
    for lx in (29, 34):
        d.rect(lx + dx, 36 + dy, 2, 2, G_PATA, "pata")
        d.rect(lx + dx, 37 + dy, 4, 2, G_PATA, "pata")


def _detalhes(cv, giro, nivel, dx, dy, tonto, olho_origem):
    """Marquinhas do peito (barrado), o olho (em X se tonto) e a falha de pele no pescoco."""
    for x, y in MARCAS_DO_PEITO:
        qx, qy = giro.px_ida(x + dx, y + dy)
        if cv.inside(qx, qy) and cv.px[qy][qx] == G_BARRIGA:
            cv.px[qy][qx] = G_LUZ
    ox, oy = giro.px_ida(*olho_origem)
    (olho_x if tonto else olho)(cv, ox, oy, nivel)
    if nivel >= 4:
        falha(cv, [giro.px_ida(x + dx, y + dy) for x, y in FALHA_NO_PESCOCO])


def gaviao_pose(nivel, ang, dy=0, dx=0, grito=False, bico_aberto=None, k_asa=1.0, ang_longe=None,
                k_longe=0.85, patas="recolhidas", cabeca=(35, 18), rot=0.0, giro=(0, 0), chao=None,
                tonto=False, lado=G_LADO):
    """ang = angulo da asa (graus: 90 = para cima, 0 = para tras, negativo = para baixo).
    rot = giro do corpo em volta de G_PIVO (positivo = bico para baixo); chao = linha a partir da
    qual tudo e cortado (deitado no chao, a barriga achata). lado = quadro maior (o rodopio da
    derrota desenha em 64 para nao cortar nada no giro)."""
    d = Desenho(lado, lado)
    sx, sy = 21 + dx, 23 + dy
    # asa de longe (atras de tudo): a mesma asa, menor, 4 px a frente e 2 acima, atrasada
    pl, _, _ = asa_pts(sx + 4, sy - 2, ang + 8 if ang_longe is None else ang_longe, k_longe, nivel)
    d.poli(pl, G_ASA_LONGE, "asa_longe")
    cauda_leque(d, 0 + dx, CAUDA_Y + dy, nivel, compr=14)
    _corpo_gordo(d, nivel, dx, dy, rot)
    _patas(d, patas, dx, dy)
    hx, hy = cabeca[0] + dx, cabeca[1] + dy - (2 if grito else 0)
    olho_origem = desenha_cabeca(d, hx, hy, nivel, bico_aberto=grito if bico_aberto is None else bico_aberto)
    pn, Dn, Nn = asa_pts(sx, sy, ang, k_asa, nivel)  # asa de perto por cima do corpo
    d.poli(pn, G_ASA, "asa")
    corpo = GiroDoCorpo(rot, giro)
    if corpo.girado:
        d.cv = gira(d.cv, rot, corpo.cx, corpo.cy, giro[0], giro[1])
    if chao is not None:
        d.apaga([(x, y) for y in range(chao, lado) for x in range(lado)])
    d.luz("cabeca", G_LUZ, dx=0, dy=2)
    d.luz("corpo", G_LUZ, dx=0, dy=2)
    cv = acabamento(d, G_JUNTAS)
    s2 = corpo.ida(sx, sy)
    asa_detalhe(cv, "asa", s2[0], s2[1], corpo.vetor(Dn), corpo.vetor(Nn), k_asa, 24.0 if nivel < 4 else 22.0)
    if corpo.girado:
        cauda_det_girada(cv, corpo.volta, 0 + dx, CAUDA_Y + dy, nivel)
    else:
        cauda_det(cv, 0 + dx, CAUDA_Y + dy, 14)
    _detalhes(cv, corpo, nivel, dx, dy, tonto, olho_origem)
    apaga_cores(cv, nivel)
    return cv
