"""Previa do mangue montado como scripts/objetos/raizes_mangue.gd, numa agua do brejo."""
import os

from PIL import Image
from revisao_22_brejo_mangue_partes.cores import AGUA

LARGURA_CENA = 160
CENA_X = 56


def _agua_do_brejo(out, f, sup_y, arte):
    agua = os.path.join(arte, "agua_brejo.png")
    corpo = os.path.join(arte, "agua_brejo_corpo.png")
    if not os.path.exists(agua):
        return
    sa = Image.open(agua).convert("RGBA")
    co = Image.open(corpo).convert("RGBA")
    for i in range(out.width // 16):
        for j in range(1, (out.height - sup_y) // 16 + 1):
            q = co.crop((((f + i * 5 + j * 3) % 16) * 16, 0, ((f + i * 5 + j * 3) % 16) * 16 + 16, 16))
            out.paste(q, (i * 16, sup_y + j * 16))
        q = sa.crop((((f + i * 4) % 16) * 16, 0, ((f + i * 4) % 16) * 16 + 16, 16))
        out.alpha_composite(q, (i * 16, sup_y))


def _tronco_ate_o_topo(out, t, y):
    tw = t.width // 2
    k = 0
    yy = y - 16
    while yy > -16:
        q = t.crop(((k % 2) * tw, 0, (k % 2) * tw + tw, 16))
        out.alpha_composite(q, (CENA_X, yy))
        yy -= 16
        k += 1


def montagem(t, b, r, p, f, arte, acima=4, fundo_px=48, vao=32):
    """O mangue como scripts/objetos/raizes_mangue.gd monta: tronco ate o topo, base na linha d'agua,
    emaranhado ate fundo_px abaixo da superficie e as pontas logo embaixo, numa agua do brejo
    (lida da pasta de arte)."""
    sup_y = acima * 16 + 16
    H = sup_y + fundo_px + vao + 16
    out = Image.new("RGBA", (LARGURA_CENA, H), (90, 105, 136, 255))
    _agua_do_brejo(out, f, sup_y, arte)
    y = sup_y - AGUA
    _tronco_ate_o_topo(out, t, y)
    bw = b.width // 16
    out.alpha_composite(b.crop((f * bw, 0, f * bw + bw, 32)), (CENA_X, y))
    yy = sup_y + 16
    while yy < sup_y + fundo_px:
        out.alpha_composite(r, (CENA_X, yy))
        yy += 16
    pw = p.width // 16
    out.alpha_composite(p.crop((f * pw, 0, f * pw + pw, 16)), (CENA_X, sup_y + fundo_px))
    return out
