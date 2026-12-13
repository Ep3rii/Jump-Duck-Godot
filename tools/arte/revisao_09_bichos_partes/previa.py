"""GIF de previa de cada tira (ritmo de cada animacao)."""
import os

from pixelkit.gif import save_gif


def grava_gif(pasta, nome, qs):
    fps = 14 if nome == "galinha_corre" else 12 if ("fala" in nome or "susto" in nome) else 8
    save_gif(os.path.join(pasta, "revisao_09_%s.gif" % nome), qs, delay_cs=max(2, 100 // fps),
             scale=8, bg=(99, 199, 77))
