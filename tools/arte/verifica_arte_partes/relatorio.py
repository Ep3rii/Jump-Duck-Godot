"""Lista dos PNGs a conferir e o relatorio impresso (por peca e resumo por regra)."""
import os

ORDEM_DAS_REGRAS = ("paleta", "alfa", "estrutura", "tamanho", "poente", "quadros", "contorno")


def lista_pecas(arte, filtros):
    """(caminho relativo a arte, caminho) de todo PNG da arvore, filtrado pelo texto do caminho."""
    achados = [(os.path.relpath(os.path.join(d, f), arte).replace("\\", "/"), os.path.join(d, f))
               for d, _, fs in os.walk(arte) for f in fs if f.lower().endswith(".png")]
    pecas = [(rel, path) for rel, path in achados if not filtros or any(t in rel for t in filtros)]
    pecas.sort()
    return pecas


def imprime_peca(r, ok, detalhe):
    print("%s %s  [%s]" % ("OK  " if ok else "FALHA", r["rel"], "; ".join(r["info"][:2])))
    for p in r["problemas"]:
        print("      x " + p)
    for a in r["avisos"]:
        print("      ! " + a)
    if not detalhe:
        return
    for i in r["info"][2:]:
        print("      . " + i)


def imprime_por_regra(reprovados):
    """Pecas reprovadas agrupadas pela regra (texto antes do ':' do problema)."""
    por_item = {}
    for rel, probs in reprovados.items():
        for p in probs:
            lst = por_item.setdefault(p.split(":")[0], [])
            lst += [] if rel in lst else [rel]
    for item in ORDEM_DAS_REGRAS:
        if item in por_item:
            print("  %-9s (%d): %s" % (item, len(por_item[item]), ", ".join(por_item[item])))
