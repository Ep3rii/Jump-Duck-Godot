"""As pecas do lote 2 (nome do arquivo -> quadros) e os blocos de 16 quadros de cada uma."""
from revisao_02_inimigos_partes.jacare import jacare_derrota, jacare_mordida, jacare_nado
from revisao_02_inimigos_partes.montagem import gaviaozinho_tira
from revisao_02_inimigos_partes.raposa import raposa_derrota, raposa_trote
from revisao_02_inimigos_partes.tontura import tontura

BLOCOS = {
    "raposa": [(0, "trote"), (16, "derrota")],
    "jacare": [(0, "nado"), (16, "mordida"), (32, "derrota")],
    "gaviaozinho": [(0, "voo"), (16, "rasante"), (32, "grito"), (48, "derrota")],
    "tontura": [(0, "giro")],
}


def pecas():
    gav, gtam, gpiv = gaviaozinho_tira()
    print("  gaviaozinho: quadro %dx%d, %s" % (gtam + (gpiv,)))
    return {
        "raposa": [raposa_trote(i) for i in range(16)] + [raposa_derrota(i) for i in range(16)],
        "jacare": ([jacare_nado(i) for i in range(16)] + [jacare_mordida(i) for i in range(16)]
                   + [jacare_derrota(i) for i in range(16)]),
        "gaviaozinho": gav,
        "tontura": [tontura(i) for i in range(16)],
    }
