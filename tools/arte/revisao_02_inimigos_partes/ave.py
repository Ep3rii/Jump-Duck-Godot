"""Boneco de ave (gaviaozinho e aguia): um "boneco" de poligonos (corpo, cabeca, cauda, duas asas
de dois segmentos com penas na borda de tras). Cada quadro tem os angulos proprios, entao nada e
repetido e da para girar o boneco inteiro (rasante, mergulho, presa, rodopio da derrota) sem
girar pixels."""
from estilo import Desenho
from pixelkit.contorno import contorna
from revisao_02_inimigos_partes.ave_acabamento import juntas_em_meio_tom, luz_de_cima, ponta_da_cauda
from revisao_02_inimigos_partes.ave_cabeca import cabeca, pinta_bico, pinta_olho
from revisao_02_inimigos_partes.cores import (AMARELO, AREIA, BRANCO, CINZA, COBRE, CREME, ESC,
                                              LARANJA, MARROM, PELE)
from revisao_02_inimigos_partes.geometria import asa_poligono, oval
from revisao_02_inimigos_partes.molde_ave import MoldeAve

ESP_GAV = dict(
    k=1.0, W=23, H=19, piv=(10, 10), cauda_len=9.2,
    corpo=AREIA, asa=AREIA, asa_longe=COBRE, peito=CREME, cabeca=AREIA, cauda=AREIA,
    luz={AREIA: PELE}, junta=MARROM, ponta=CREME, rosto=PELE, sobrancelha=MARROM,
)
ESP_AGU = dict(
    k=1.4, W=31, H=26, piv=(14, 13), cauda_len=9.6,
    corpo=MARROM, asa=COBRE, asa_longe=MARROM, peito=None, cabeca=BRANCO, cauda=BRANCO,
    luz={COBRE: PELE, MARROM: COBRE}, junta=MARROM, ponta=None, rosto=BRANCO, sobrancelha=CINZA,
)


def _corpo_e_cauda(d, m, esp, fa1, fa2, env, cauda_abre, cauda_len):
    """Asa de longe (atras do corpo, um pouco a frente e acima, mais escura), cauda em leque
    (abre mais no freio, com um corte entre duas penas na ponta), corpo e peito."""
    poli, _ = asa_poligono((0.8, -2.6), fa1 + 6, fa2, 4.6 * env, 5.4 * env, 3.6, 2.6, 5)
    d.poli(m.pontos(poli), esp["asa_longe"], "asa_longe")
    ab = 1.0 + cauda_abre
    cl = esp["cauda_len"] if cauda_len is None else cauda_len
    d.poli(m.pontos([(-4.0, -1.6), (-cl + 0.5, -3.0 * ab), (-cl, 0.2), (-cl + 0.6, 2.2 * ab), (-4.0, 2.0)]),
           esp["cauda"], "cauda")
    d.poli(m.pontos(oval(0.0, 0.0, 6.4, 3.1)), esp["corpo"], "corpo")
    if esp["peito"] is not None:
        d.poli(m.pontos(oval(2.6, 1.6, 3.6, 1.4)), esp["peito"], None, so=["corpo"])


def _perna_esticada(bx, pernas, garra):
    comp = 1.0 + 3.2 * pernas
    pts = [(bx + 0.35 * s, 2.6 + s, LARANJA) for s in range(int(comp) + 1)]
    fy = 2.6 + int(comp) + 1
    fx = bx + 0.35 * (int(comp) + 1)
    pts.append((fx, fy, AMARELO))
    if garra >= 1:
        pts.append((fx + 1, fy, AMARELO))
    if garra >= 2:
        pts.append((fx - 1, fy, AMARELO))
        pts.append((fx + 1.6, fy + 0.9, ESC))
    return pts


def _pernas(pernas, garra, k):
    """Recolhidas (traco laranja) ou esticadas com os dedos abertos."""
    if pernas > 0.05:
        return [p for bx in (0.8, 3.0) for p in _perna_esticada(bx, pernas, garra)]
    return [(bx, 3.0, LARANJA) for bx in (0.0, 1.0, 2.0)[:2 if k < 1.2 else 3]]


def _penas_soltas(cv, esp, penas_soltas, ox, oy):
    """Derrota: pedacinhos de 1x2 que voam."""
    for (fx, fy) in penas_soltas:
        q = (fx + ox, fy + oy)
        for j in range(2):
            cv.set(int(q[0]), int(q[1]) + j, esp["asa"] if esp["asa"] != BRANCO else CREME, "pena")


def ave(esp, a1=40.0, a2=-10.0, env=1.0, giro=0.0, dy=0.0, dx=0.0, bico=0, crista=0,
        pernas=0.0, garra=0, cauda_abre=0.0, olho="bravo", penas_soltas=(), cabeca_dy=0.0,
        far_a1=None, far_a2=None, origem=None, pescoco=0.0, cauda_len=None):
    """Desenha a ave de lado, olhando para a direita, num quadro esp['W'] x esp['H'].
    a1/a2 = angulos do braco e da mao da asa de perto (graus; 0 = para tras, + = para cima);
    env = comprimento da asa; giro = gira o boneco inteiro (graus, + = bico para baixo) em volta
    do meio do corpo; bico 0..2 = abertura; crista 0..2 = penas da cabeca arrepiadas;
    pernas 0..1 = esticadas para a frente/baixo; garra 0..2 = dedos abertos; olho:
    bravo/x/fechado. origem = onde o meio do corpo cai no quadro (padrao esp['piv'])."""
    k = esp["k"]
    ox, oy = origem if origem is not None else esp["piv"]
    ox, oy = ox + dx + 0.5, oy + dy + 0.5
    d = Desenho(esp["W"], esp["H"])
    m = MoldeAve(k, giro, ox, oy)
    _corpo_e_cauda(d, m, esp, a1 if far_a1 is None else far_a1, a2 if far_a2 is None else far_a2,
                   env, cauda_abre, cauda_len)
    hx, hy = cabeca(d, m, esp, pescoco, cabeca_dy, crista)
    for x, y, cor in _pernas(pernas, garra, k):
        m.pinta(d.cv, x, y, cor, "pata")
    poli, _ = asa_poligono((-0.6, -1.6), a1, a2, 4.8 * env, 5.8 * env, 4.2, 3.0, 6)  # asa de perto
    d.poli(m.pontos(poli), esp["asa"], "asa")
    cv = d.cv
    _penas_soltas(cv, esp, penas_soltas, ox, oy)
    pinta_bico(cv, m, hx, hy, bico, k)
    pinta_olho(cv, m, esp, hx, hy, olho)
    juntas_em_meio_tom(cv, esp)
    luz_de_cima(cv, esp["luz"])
    if esp["ponta"] is not None:
        ponta_da_cauda(cv, esp)
    contorna(cv, ESC)
    return cv
