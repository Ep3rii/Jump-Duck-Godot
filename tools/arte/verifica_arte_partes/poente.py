"""Regra 5: <nome>_poente.png (6 degraus de luz empilhados) tem o MESMO alfa de <nome>.png."""
import os

from PIL import Image

from verifica_arte_partes.catalogo import SUFIXO_POENTE


def confere_alfa_poente(img, path, res):
    """Cada faixa de <nome>_poente.png tem de ter o alfa de <nome>.png (mesma pasta)."""
    base_path = path[:-len(SUFIXO_POENTE + ".png")] + ".png"
    if not os.path.exists(base_path):
        return
    base = Image.open(base_path)
    if base.mode != "RGBA":
        base = base.convert("RGBA")
    largura, altura = base.size
    if img.size[0] != largura or img.size[1] % altura:
        res["problemas"].append("poente: %dx%d nao e a base %dx%d empilhada" % (
            img.size[0], img.size[1], largura, altura))
        return
    alfa = base.getchannel("A").tobytes()
    ruins = [k for k in range(img.size[1] // altura)
             if img.crop((0, k * altura, largura, (k + 1) * altura)).getchannel("A").tobytes() != alfa]
    if ruins:
        res["problemas"].append("poente: alfa das faixas %s difere de %s (rode de novo o script"
                                " que gera o _poente)" % (ruins, os.path.basename(base_path)))
    else:
        res["info"].append("poente: %d faixas com o alfa da base" % (img.size[1] // altura))
