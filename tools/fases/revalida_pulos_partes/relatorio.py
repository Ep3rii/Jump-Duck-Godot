"""Relatorio de uma fase: busca a partir do pato e o caminho sem dano ate a saida."""
from revalida_pulos_partes.busca import Busca
from revalida_pulos_partes.mundo import Mundo

COMO_PULA = {0: "anda/cai", 1: "pulo simples", 2: "pulo duplo"}


def _trecho_da_saida(busca, saida):
    """Trecho de chao onde fica a placa de saida (ou o que passa por ela), ou None."""
    sx, sy = saida
    fim = None
    for tid, t in enumerate(busca.trechos):
        if not t["agua"] and abs(t["y"] - sy) < 1 and t["x0"] - 8 <= sx <= t["x1"] + 8:
            fim = tid
    if fim is not None:
        return fim
    for tid, t in enumerate(busca.trechos):
        if any(abs(px - sx) < 6 and abs(py - sy) < 1 for px, py in t["pts"]):
            fim = tid
    return fim


def _mostra(fase, mundo, busca, ini, fim, cam):
    print("== %s: %d trechos alcancados" % (fase, len(busca.trechos)))
    if cam is None:
        print("SAIDA NAO ALCANCADA sem dano (saida em %s)" % (mundo.saida,))
        cam2 = busca.caminho(ini, fim, False) if fim is not None else None
        if cam2:
            print("  (so com dano)")
        return
    print("caminho ate a saida (sem dano):")
    for u, v in zip(cam, cam[1:]):
        dano, pul = busca.arestas[(u, v)]
        como = COMO_PULA.get(pul, pul)
        print("  %-28s -> %-28s %s" % (busca.descreve(u), busca.descreve(v), como))


def relatorio(fase, ligacoes=(), texto=None, mostrar=True):
    m = Mundo.da_cena(fase, texto)
    b = Busca(m, ligacoes)
    ini = b.roda()
    fim = _trecho_da_saida(b, m.saida)
    cam = b.caminho(ini, fim) if fim is not None else None
    if mostrar:
        _mostra(fase, m, b, ini, fim, cam)
    return m, b, cam
