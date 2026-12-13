"""Tira de quadros de cada peca e a conferencia (paleta, alfa, 16 quadros distintos)."""
from PIL import Image

from revisao_34_torre_decor_partes.cores import N, PAL


def tira(gs, linhas=1):
    w, h = gs[0].w, gs[0].h
    por = len(gs) // linhas
    out = Image.new("RGBA", (w * por, h * linhas), (0, 0, 0, 0))
    for i, g in enumerate(gs):
        out.paste(g.img(), ((i % por) * w, (i // por) * h))
    return out


def distintos(gs):
    return len({g.chave() for g in gs})


def checa_paleta(im):
    for p in (im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()):
        if p[3] not in (0, 255) or (p[3] and p[:3] not in PAL):
            return False
    return True


def confere_peca(nome, gs, linhas, anim, im):
    """(passou?, linha do relatorio) de uma peca ja montada na tira im."""
    ok = True
    msg = ""
    if anim:
        por = len(gs) // linhas
        ds = [distintos(gs[i * por:(i + 1) * por]) for i in range(linhas)]
        msg = " distintos %s" % ds
        if min(ds) < N:
            ok = False
            msg += "  !! menos de 16"
    if not checa_paleta(im):
        ok = False
        msg += "  !! paleta/alfa"
    texto = "%-24s %3dx%-3d quadro %dx%d x%d%s" % (nome, im.width, im.height, gs[0].w, gs[0].h,
                                                   len(gs), msg)
    return ok, texto
