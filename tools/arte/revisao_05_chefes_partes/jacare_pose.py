"""jac_pose: o corpo do jacare gigante de chefes_partes com tudo parametrizado, base de todos
os estados do lote 5 (e dos blocos novos do lote 14)."""
import math

from chefes_partes.jacare_boca import boca_aberta, dentes
from chefes_partes.jacare_corpo import bochecha, contorno_do_corpo
from chefes_partes.jacare_cores import BOCA, BOCA_ESC, DENTE
from chefes_partes.jacare_dano import marcas_dano
from chefes_partes.jacare_gigante import dor_de_dente, tons
from estilo import Desenho
from revisao_05_chefes_partes import jacare_corpo as corpo
from revisao_05_chefes_partes.cores import JB, JH, JH_CABECA, JV_ESC, JV_L, JW
from revisao_05_chefes_partes.jacare_olho import olho_jac, olho_roxo


def _boca_fechada(cv, Bh, dor, sem_dentes, dentes_cima, lingua):
    """Linha da boca e presas de 2 px; lingua para fora (nocaute), pendurada da linha da boca."""
    H = JH_CABECA
    for x in range(H + 7 if dor else H + 4, JW - 1):
        cv.px[Bh - 8][x] = JV_ESC
    if not dor and not sem_dentes:
        for x in dentes_cima:
            cv.set(x, Bh - 7, DENTE)
            cv.set(x, Bh - 6, DENTE)
    for t in range(lingua):
        cv.set(JW - 6, JB - 7 + t, BOCA)
        cv.set(JW - 5, JB - 7 + t, BOCA_ESC if t == lingua - 1 else BOCA)


def _corpo(dano, cauda, pt, pf, patas_salto, achata, cristas_up, x_lombo, cauda_dx):
    d = Desenho(JW, JH)
    ac = 1 if achata >= 2 else 0
    corpo.cauda_e_tronco(d, cauda, cauda_dx, ac)
    vale_x = corpo.lombo(d, x_lombo)
    corpo.cristas(d, dano, cauda, ac, achata, cristas_up or {}, vale_x)
    corpo.patas(d, pt, pf, patas_salto)
    return d


def jac_pose(dano, cauda=(0, 0, 0, 0), pt=(0, 0), pf=(0, 0), patas_salto=False, k=0, j=0,
             mordida=False, achata=0, dor=False, fase=0.0, olho="normal", giro_olho=0,
             lingua=0, sem_dentes=False, dy_cab=0, cristas_up=None, lombo=None,
             cauda_dx=(0, 0)):
    """cauda = deslocamento vertical dos 4 segmentos da cauda (ponta .. base); pt/pf = (dx, dy) das
    patas de tras e da frente; k = maxila aberta; j = queda da ponta da mandibula; achata = px
    que o cranio perde (pisao); dy_cab = px que a cabeca sobe (respiracao no nado, o queixo fica
    no lugar); cristas_up = {x da crista: px a mais de altura} (onda passando pelo dorso)."""
    H = JH_CABECA
    d = _corpo(dano, cauda, pt, pf, patas_salto, achata, cristas_up, lombo, cauda_dx)
    Bh = JB - (min(3, k) if mordida else 0) - dy_cab
    corpo.cabeca(d, Bh, k, j, achata)
    d.luz("corpo", JV_L, dx=0, dy=2)
    d.luz("cabeca", JV_L, dx=0, dy=2)
    i8 = int(round(fase / (2 * math.pi) * 16)) % 16 if dor else 0
    if dor:
        bx0, by0 = bochecha(d, i8)
    contorno_do_corpo(d)
    cv = d.cv
    tons(cv, H, Bh, k, mordida, dano)
    ox, ey = H + 3, Bh - 15 - k + achata
    olho_jac(cv, ox, ey, olho, giro_olho)
    if dano >= 3 and olho in ("normal", "tonto", "fechado"):
        olho_roxo(cv, ox, ey)
    dentes_cima, dentes_baixo = dentes(H, dano)
    if k == 0 and j == 0:
        _boca_fechada(cv, Bh, dor, sem_dentes, dentes_cima, lingua)
    else:
        boca_aberta(cv, H, Bh, k, dentes_cima, dentes_baixo, j)
    if dor:
        dor_de_dente(cv, H, bx0, by0, fase)
    marcas_dano(cv, dano, H, Bh, k - achata, i8)
    return cv
