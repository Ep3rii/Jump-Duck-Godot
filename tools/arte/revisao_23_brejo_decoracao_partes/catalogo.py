"""Todas as pecas animadas/estaticas do lote 23, na ordem da previa e da gravacao."""
from revisao_23_brejo_decoracao_partes.agua import folhas_agua, vitoria_regia
from revisao_23_brejo_decoracao_partes.arvore_morta import arvore_morta
from revisao_23_brejo_decoracao_partes.cores import N
from revisao_23_brejo_decoracao_partes.plantas import cogumelos, taboa
from revisao_23_brejo_decoracao_partes.toco import toco
from revisao_23_brejo_decoracao_partes.vagalume import vagalume


def pecas():
    return {
        "cenario/arvore_morta": [arvore_morta(f) for f in range(N)],
        "cenario/taboa": [taboa(f) for f in range(N)],
        "cenario/cogumelos": [cogumelos(v) for v in range(3)],
        "cenario/toco": [toco(v) for v in range(2)],
        "cenario/vitoria_regia": [vitoria_regia(f) for f in range(N)],
        "folhas_agua": [folhas_agua(f) for f in range(N)],
        "ambiente/vagalume": [vagalume(f) for f in range(N)],
    }
