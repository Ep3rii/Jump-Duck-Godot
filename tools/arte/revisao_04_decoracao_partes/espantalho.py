"""Espantalho ao vento: mastro fixo; mangas, palha das maos, aba e copa do chapeu e barra da
camisa batendo (contorno 3e2731)."""
from fazenda_partes import cores as fz_cores
from fazenda_partes import espantalho as fz_espantalho
from revisao_04_decoracao_partes.movimento import onda, vento
from revisao_04_decoracao_partes.peca import Peca, anima


def _mov_mao(fase, lado):
    def mov(q, lx, ly):
        s = vento(q, fase, 1.0, 1.0, atraso=0.0, h2=0.5)
        dy = round(0.9 * onda(q, fase + 0.25) + 0.4 * onda(q, fase, 2))
        dx = round(s * 0.8) * lado if ly < 2 else round(s) * lado
        return dx, dy
    return mov


def _mov_corpo(q, lx, ly):
    # mangas: as pontas de fora sobem e descem (a de cada lado num tempo), o tronco e fixo
    if 1 <= ly <= 3 and (lx <= 2 or lx >= 9):
        if lx <= 2:
            k = (3 - lx) / 3.0
            dy = round(k * (0.9 * onda(q, 0.25) + 0.4 * onda(q, 0.0, 2)))
        else:
            k = (lx - 8) / 3.0
            dy = round(k * (0.9 * onda(q, 0.75) + 0.4 * onda(q, 0.5, 2)))
        return 0, dy
    if ly >= 6:                        # barra da camisa e palha da cintura batendo
        return round((ly - 5) / 3.0 * vento(q, 0.4, 1.0, 1.2, atraso=0.0)), 0
    return 0, 0


def _mov_cabeca(q, lx, ly):
    if ly in (3, 4):                   # aba do chapeu: as pontas entortam ao contrario
        if lx <= 1:
            return 0, (-1 if onda(q, 0.1) + 0.3 * onda(q, 0.6, 2) > 0.55 else 0)
        if lx >= 10:
            return 0, (1 if onda(q, 0.1) + 0.3 * onda(q, 0.6, 2) > 0.55 else
                       (-1 if onda(q, 0.6) > 0.8 else 0))
    if ly <= 2:                        # copa do chapeu: escorrega 1 px no auge da rajada
        return (1 if onda(q, 0.05) > 0.85 else 0), 0
    return 0, 0


def espantalho():
    W, H = 24, 32
    x0 = 6
    cores = fz_espantalho.ESP_CORES
    camadas = [
        Peca(fz_espantalho.ESP_POSTE, cores, x0 + 5, H - len(fz_espantalho.ESP_POSTE), fz_cores.CONT, base_aberta=True),
        Peca(fz_espantalho.PALHA_MAO_E, cores, x0 - 3, 12, fz_cores.CONT, _mov_mao(0.25, 1)),
        Peca(fz_espantalho.PALHA_MAO_D, cores, x0 + 12, 12, fz_cores.CONT, _mov_mao(0.75, 1)),
        Peca(fz_espantalho.ESP_CORPO, cores, x0, 10, fz_cores.CONT, _mov_corpo),
        Peca(fz_espantalho.ESP_CABECA, cores, x0, 1, fz_cores.CONT, _mov_cabeca),
    ]
    return anima(W, H, camadas)
