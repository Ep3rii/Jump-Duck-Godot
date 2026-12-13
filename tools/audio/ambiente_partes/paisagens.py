"""As paisagens sonoras (uma por ambiente) montadas com as fontes: o que soa e quanto."""
from ambiente_partes.fontes import Laco, coaxo, espalha, gota, grilo, piado, vento

SEGUNDOS = 24.0


def fazenda():
    laco = Laco(SEGUNDOS)
    vento(laco, 250.0, 700.0, 2, 0.25, 1)
    espalha(laco, piado, 14, 0.18, 2)
    return laco.buf


def brejo():
    laco = Laco(SEGUNDOS)
    vento(laco, 150.0, 350.0, 1, 0.15, 3)
    espalha(laco, coaxo, 10, 0.20, 4)
    espalha(laco, grilo, 30, 0.06, 5)
    espalha(laco, gota, 6, 0.10, 6)
    return laco.buf


def torre():
    laco = Laco(SEGUNDOS)
    vento(laco, 120.0, 420.0, 3, 0.30, 7)
    espalha(laco, gota, 9, 0.14, 8)
    return laco.buf


def vento_forte():
    laco = Laco(SEGUNDOS)
    vento(laco, 300.0, 1400.0, 4, 0.45, 9)
    vento(laco, 120.0, 300.0, 1, 0.25, 10)
    return laco.buf


PAISAGENS = {"fazenda": fazenda, "brejo": brejo, "torre": torre, "vento": vento_forte}
