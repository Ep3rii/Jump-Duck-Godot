"""Conferencia do lote 40: 16 desenhos distintos por bloco (tambem descontando deslocamento), so
cores da Endesga 32 com alfa cheio, e o verifica_arte com a entrada de catalogo de cada peca
injetada em memoria (o arquivo do catalogo nao muda)."""
import os

from pixelkit.paleta import ENDESGA32
from revisao_02_inimigos_partes.conferencia import confere
from revisao_02_inimigos_partes.grade import pixels, salva_png, tira
from verifica_arte_partes.catalogo import CATALOGO as CATALOGO_VERIFICADOR
from verifica_arte_partes.verificacao import verifica

PALETA = set(ENDESGA32)


def confere_paleta(nome, quadros) -> bool:
    fora = set()
    for q in quadros:
        fora |= {q.px[y][x] for y, x in pixels(q)
                 if q.px[y][x] is not None and (tuple(q.px[y][x][:3]) not in PALETA or q.px[y][x][3] != 255)}
    if fora:
        print("  %-12s cores fora da Endesga 32 ou alfa parcial: %s <<<" % (nome, sorted(fora)[:6]))
    return not fora


def _confere_no_verificador(nome, quadros, spec, pasta) -> bool:
    caminho = os.path.join(pasta, nome + ".png")
    salva_png(tira(quadros), caminho)
    CATALOGO_VERIFICADOR[nome] = spec
    try:
        r = verifica(nome + ".png", caminho)
    finally:
        del CATALOGO_VERIFICADOR[nome]
    if r["problemas"]:
        print("  %-12s VERIFICADOR reprovou: %s <<<" % (nome, r["problemas"]))
        return False
    print("  %-12s verificador ok (%s)" % (nome, "; ".join(r["info"][-2:])))
    return True


def confere_tudo(quadros_por_peca, specs, blocos, pasta) -> bool:
    """Devolve True se todas as pecas passaram em todas as conferencias."""
    os.makedirs(pasta, exist_ok=True)
    ok = True
    for nome, quadros in quadros_por_peca.items():
        if blocos[nome]:
            ok = confere(nome, quadros, blocos[nome]) and ok
        ok = confere_paleta(nome, quadros) and ok
        ok = _confere_no_verificador(nome, quadros, specs[nome], pasta) and ok
    return ok
