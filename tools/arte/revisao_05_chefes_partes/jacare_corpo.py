"""Corpo do jacare gigante do lote 5 antes do contorno: o mesmo de chefes_partes, com tudo
parametrizado (cauda em 4 segmentos, onda no dorso, cristas, patas e cabeca achatavel)."""
from chefes_partes.jacare_cores import BARRIGA
from revisao_05_chefes_partes.cores import JB, JH_CABECA, JV, JW

CRISTAS = (6, 12, 18, 24, 30, 36, 42, 48)


def cauda_e_tronco(d, cauda, cauda_dx, ac):
    """cauda = deslocamento vertical dos 4 segmentos (ponta .. base); cauda_dx = recolhimento da
    ponta e do 2o segmento na horizontal; ac = 1 com o corpo achatado."""
    B, H = JB, JH_CABECA
    o0, o1, o2, o3 = cauda
    d.rect(cauda_dx[0], B - 6 + o0, 7, 3, JV, "corpo")
    d.rect(5 + cauda_dx[1], B - 8 + o1, 8 - cauda_dx[1], 6, JV, "corpo")
    d.rect(11, B - 10 + o2, 8, 9, JV, "corpo")
    d.rect(17, B - 12 + o3, 8, 11, JV, "corpo")
    d.rect(22, B - 13 + ac, H + 3 - 22, 13 - ac, JV, "corpo")
    d.apaga([(22, B - 13 + ac), (22, B - 1)])


def lombo(d, x_lombo):
    """Corcova de 1 px da onda correndo pelo dorso e o vale logo atras dela (lado da cabeca):
    o dorso baixa 1 px. Devolve as colunas do vale."""
    B, H = JB, JH_CABECA
    if x_lombo is None:
        return set()
    x0 = max(23, x_lombo)
    x1 = min(H, x_lombo + 9)
    if x1 > x0:
        d.rect(x0, B - 14, x1 - x0, 1, JV, "corpo")
    vale = [(x, B - 13) for x in range(max(23, x_lombo + 11), min(H - 1, x_lombo + 17))]
    d.apaga(vale)
    return {x for x, _ in vale}


def _crista(d, cx, y0, up, vale_x, achata, inteira):
    baixo = 1 if cx + 1 in vale_x else 0  # crista no vale desce junto (sem buraco)
    d.rect(cx, y0 - up + baixo + (1 if achata >= 2 else 0), 3,
           2 + up - (1 if achata >= 2 else 0), JV, "corpo")
    for x in [x for x in range(cx, cx + 3) if baixo and x not in vale_x]:
        d.rect(x, JB - 13, 1, 1, JV, "corpo")
    if inteira and achata < 2:
        d.rect(cx + 1, y0 - 1 - up + baixo, 1, 1, JV, "corpo")


def cristas(d, dano, cauda, ac, achata, cristas_up, vale_x):
    """cristas_up = {x da crista: px a mais de altura} (onda passando pelo dorso)."""
    B = JB
    _, o1, o2, o3 = cauda
    quebradas = (24, 36) if dano >= 4 else ()
    for cx in CRISTAS:
        y0 = {6: B - 10 + o1, 12: B - 12 + o2, 18: B - 14 + o3}.get(cx, B - 15 + ac)
        if cx == 12 and dano >= 2:
            d.rect(cx, y0 + 1, 2, 1, JV, "corpo")
            continue
        _crista(d, cx, y0, cristas_up.get(cx, 0), vale_x, achata, cx not in quebradas)


def patas(d, pt, pf, patas_salto):
    """pt/pf = (dx, dy) das patas de tras e da frente; 3o valor opcional: largura da pata (6
    aberta empurrando a agua, 4 recolhida voltando). No salto esticadas."""
    B, H = JB, JH_CABECA
    if patas_salto:
        d.rect(16 + pt[0], B - 3 + pt[1], 7, 3, JV, "pata")
        d.rect(H - 1 + pf[0], B - 2 + pf[1], 7, 3, JV, "pata")
        return
    wt = pt[2] if len(pt) > 2 else 6
    wf = pf[2] if len(pf) > 2 else 6
    d.rect(24 + pt[0] + (6 - wt) // 2, B - 2 + pt[1], wt, 4 - max(0, (6 - wt) // 2), JV, "pata")
    d.rect(H - 7 + pf[0] + (6 - wf) // 2, B - 2 + pf[1], wf, 4 - max(0, (6 - wf) // 2), JV, "pata")


def cabeca(d, Bh, k, j, a):
    """Cranio (perde a px no pisao, a bossa do olho tambem amassa), focinho, narina, nuca e a
    mandibula (com a ponta caida j px) e a barriga creme."""
    B, H = JB, JH_CABECA
    d.rect(H, Bh - 15 - k + a, 10, 8 - a, JV, "cabeca")
    hb = max(1, 3 - a)
    d.rect(H + 2 - (1 if a >= 2 else 0), Bh - 15 - k + a - hb, 6 + (2 if a >= 2 else 0), hb, JV, "cabeca")
    d.rect(H + 9, Bh - 12 - k, JW - H - 9, 4, JV, "cabeca")
    d.rect(JW - 5, Bh - 13 - k, 3, 1, JV, "cabeca")
    d.rect(H, Bh - 8 - k, 4, k + 2, JV, "cabeca")
    if j:
        d.rect(H, Bh - 7, 11, 6 + B - Bh, JV, "cabeca")
        d.rect(H + 11, Bh - 7 + j, JW - H - 11, 6 + B - Bh, JV, "cabeca")
    else:
        d.rect(H, Bh - 7, JW - H, 6 + B - Bh, JV, "cabeca")
    d.rect(23, B - 4, H + 1 - 23, 3, BARRIGA, None, so=["corpo"])
    d.rect(H + 1, B - 4, 10, 2, BARRIGA, None, so=["cabeca"])
    d.rect(H + 11, B - 4 + j, JW - H - 12, 2, BARRIGA, None, so=["cabeca"])
