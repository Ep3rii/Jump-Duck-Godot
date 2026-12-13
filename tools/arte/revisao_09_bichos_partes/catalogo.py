"""As 14 tiras do lote 9 (nome, cores, tracos sem contorno, gerador dos 16 quadros) e o
tamanho de quadro de cada uma para o verificador."""
from revisao_09_bichos_partes.balao import BAL_CORES, balao_quadros
from revisao_09_bichos_partes.galinha import GAL_CORES
from revisao_09_bichos_partes.galinha_tiras import gal_corre, gal_fala, gal_parado, gal_susto
from revisao_09_bichos_partes.grade import desenha
from revisao_09_bichos_partes.ovelha import OVE_CORES
from revisao_09_bichos_partes.ovelha_tiras import ove_fala, ove_parado, ove_susto
from revisao_09_bichos_partes.porco import POR_CORES
from revisao_09_bichos_partes.porco_tiras import por_fala, por_parado, por_susto
from revisao_09_bichos_partes.vaca import VAC_CORES
from revisao_09_bichos_partes.vaca_tiras import vac_fala, vac_parado, vac_susto

N = 16

TIRAS = [
    ("galinha", GAL_CORES, "", gal_parado),
    ("galinha_fala", GAL_CORES, "", gal_fala),
    ("galinha_susto", GAL_CORES, "", gal_susto),
    ("galinha_corre", GAL_CORES, "", gal_corre),
    ("porco", POR_CORES, "c", por_parado),
    ("porco_fala", POR_CORES, "c", por_fala),
    ("porco_susto", POR_CORES, "c", por_susto),
    ("ovelha", OVE_CORES, "", ove_parado),
    ("ovelha_fala", OVE_CORES, "", ove_fala),
    ("ovelha_susto", OVE_CORES, "", ove_susto),
    ("vaca", VAC_CORES, "ct", vac_parado),
    ("vaca_fala", VAC_CORES, "ct", vac_fala),
    ("vaca_susto", VAC_CORES, "ct", vac_susto),
    ("balao_fala", BAL_CORES, "", balao_quadros),
]
# tamanho do quadro e familia de cada tira (para conferir com verifica_arte.verifica)
CATALOGO = {nome: ((16, 16) if nome.startswith(("galinha", "balao")) else (32, 24) if nome.startswith("vaca")
                   else (24, 16)) for nome, _, _, _ in TIRAS}


def pecas():
    out = {}
    for nome, cores, linhas, f in TIRAS:
        grades = f()
        assert len(grades) == N, (nome, len(grades))
        out[nome] = [desenha(g, cores, linhas) for g in grades]
    return out
