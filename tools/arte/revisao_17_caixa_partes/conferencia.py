"""Conferencia das pecas: quadros distintos, desenhos distintos e paleta (alfa 0/255, Endesga)."""
from revisao_17_caixa_partes.cores import PAL
from revisao_17_caixa_partes.grade import tira

MINIMO_DISTINTOS = 15


def distintos(quadros):
    vistos, ids = {}, []
    for q in quadros:
        ids.append(vistos.setdefault(q.tobytes(), len(vistos)))
    return len(vistos), ids


def formas(quadros):
    """Desenhos distintos descontando deslocamento (recorta a caixa do alfa)."""
    vistos = set()
    for q in quadros:
        bb = q.getchannel("A").getbbox()
        vistos.add(q.crop(bb).tobytes() if bb else b"")
    return len(vistos)


def checa_paleta(im):
    for p in (im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()):
        if p[3] not in (0, 255) or (p[3] and p[:3] not in PAL):
            return False
    return True


def relatorio(folha, ler, avancar, fonte):
    """Imprime a conferencia de cada peca; devolve True se todas passaram."""
    ok = True
    for nome, qs in (("icone_ler", ler), ("seta_avancar", avancar)):
        n, ids = distintos(qs)
        fm = formas(qs)
        t = tira(qs)
        bom = n >= MINIMO_DISTINTOS and checa_paleta(t)
        ok = ok and bom
        print("%-13s %dx%d  %d distintos %s  (%d sem contar deslocamento)%s" % (
            nome, t.width, t.height, n, ids, fm, "" if bom else "  !! reprovada"))
    for nome, im in (("caixa_texto", folha), ("fonte_pequena", fonte)):
        bom = checa_paleta(im)
        ok = ok and bom
        print("%-13s %dx%d %s" % (nome, im.width, im.height, "ok" if bom else "!! paleta"))
    return ok
