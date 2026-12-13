"""Plantacoes da fazenda ao vento: milho, repolho e cenoura (16 quadros cada)."""
from fazenda_partes import cores as fz_cores
from fazenda_partes import horta as fz_horta
from revisao_04_decoracao_partes.movimento import onda, vento
from revisao_04_decoracao_partes.peca import Peca, anima


def _pe_de_milho(x, y, fase, amp, espelha=False, corte=0):
    m = fz_horta.PE_MILHO[corte:]
    if espelha:
        m = [r[::-1].replace("ML", "LM") for r in m]
    n = len(m)
    base = n - 3                       # as 3 linhas de baixo ficam presas na terra

    def mov(q, lx, ly):
        if ly >= base:
            return 0, 0
        h = (base - ly) / base
        dx = vento(q, fase, h, amp)
        if ly < 3:                     # o pendao chicoteia um pouco mais rapido
            dx += 0.5 * onda(q, fase + 0.15, 2)
        dy = 1 if (ly < 4 and onda(q, fase + 0.1) > 0.75) else 0   # a ponta verga
        return round(dx), dy
    return Peca(m, fz_horta.MILHO_CORES, x, y, fz_cores.FOLHA_CONT, mov, base_aberta=True)


def plantacao_milho():
    W, H = 32, 32
    mapa = fz_horta.PE_MILHO
    camadas = [
        _pe_de_milho(11, H - len(mapa) - 3, 0.30, 1.6, espelha=True),     # o de tras, mais alto
        _pe_de_milho(0, H - len(mapa) + 2 + 0, 0.0, 1.4, corte=2),
        _pe_de_milho(19, H - len(mapa) + 2, 0.58, 1.5),
    ]
    return anima(W, H, camadas)


def _mov_folha_do_repolho(fase, lado):
    def mov(q, lx, ly):
        abre = onda(q, fase) + 0.45 * onda(q, fase + 0.2, 2)
        dx = lado * (1 if abre > 0.55 else 0)          # abre para fora
        dy = -1 if abre > 0.95 else (1 if abre < -0.7 else 0)   # levanta / deita
        return dx, dy
    return mov


def _mov_cabeca_do_repolho(fase):
    def mov(q, lx, ly):
        if ly > 2:
            return 0, 0
        s = vento(q, fase, (3 - ly) / 3.0, 1.3, atraso=0.6)
        return round(s), 0
    return mov


def plantacao_repolho():
    W, H = 32, 16
    camadas = [fz_horta.terra_arada]
    for i, x in enumerate((1, 12, 22)):
        f = (0.0, 0.37, 0.71)[i]
        y = H - 5 - len(fz_horta.REPOLHO) + 2
        camadas.append(Peca(fz_horta.FOLHA_SOLTA_E, fz_horta.REPOLHO_CORES, x - 1, y + 2, fz_cores.FOLHA_CONT,
                            _mov_folha_do_repolho(f + 0.1, -1)))
        camadas.append(Peca(fz_horta.FOLHA_SOLTA_D, fz_horta.REPOLHO_CORES, x + 8, y + 2, fz_cores.FOLHA_CONT,
                            _mov_folha_do_repolho(f + 0.6, 1)))
        camadas.append(Peca(fz_horta.REPOLHO, fz_horta.REPOLHO_CORES, x, y, fz_cores.FOLHA_CONT,
                            _mov_cabeca_do_repolho(f), base_aberta=True))
    return anima(W, H, camadas)


def _mov_rama_da_cenoura(q, lx, ly, fase, amp):
    if ly >= 5:                    # o ombro laranja fica parado na terra
        return 0, 0
    h = (5 - ly) / 5.0
    dx = vento(q, fase, h, amp, atraso=0.9)
    if ly == 0 and lx in (1, 5):   # as folhinhas da ponta tremem
        dx += 0.6 * onda(q, fase + 0.4 + lx * 0.1, 2)
    return round(dx), 0


def plantacao_cenoura():
    W, H = 32, 16
    camadas = [fz_horta.terra_arada]
    for i, x in enumerate((1, 9, 17, 25)):
        y = H - 5 - len(fz_horta.CENOURA) + 2
        fase = (0.0, 0.29, 0.55, 0.81)[i]
        amp = (1.5, 1.3, 1.6, 1.4)[i]

        def mov(q, lx, ly, fase=fase, amp=amp):
            return _mov_rama_da_cenoura(q, lx, ly, fase, amp)
        camadas.append(Peca(fz_horta.CENOURA, fz_horta.CENOURA_CORES, x, y, fz_cores.FOLHA_CONT, mov,
                            base_aberta=True))
    return anima(W, H, camadas)
