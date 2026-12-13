"""Bloco "FONTE GRANDE" de scripts/interface/pixel_font/glifos_fonte_grande.gd: medidas da celula e
largura de cada letra do atlas, reescrito pelo --salvar (o resto do arquivo fica intacto)."""
import re

from revisao_10_ui_partes.fonte_grande import FG_ALT, FG_CH, FG_CW, FG_ESPACO, FG_TOPO


def gd_bloco_fonte(meta):
    linhas = ["# BEGIN FONTE GRANDE (gerado por tools/arte/revisao_10_ui.py --salvar; nao editar)",
              "const BIG_CELL := Vector2i(%d, %d)" % (FG_CW, FG_CH),
              "const BIG_TOP := %d  # linhas da celula acima da letra (contorno + acento + folga)"
              % (FG_TOPO + 1),
              "const BIG_ALT := %d  # altura da letra" % FG_ALT,
              "const BIG_SPACING := %d.0" % FG_ESPACO,
              "## letra: [indice no atlas fonte_grande.png, largura da letra em px (sem contorno)]",
              "const BIG_GLYPHS := {"]
    for ch, i, w in meta:
        key = '"\\""' if ch == '"' else '"%s"' % ch
        linhas.append("\t%s: [%d, %d]," % (key, i, w))
    linhas.append("}")
    linhas.append("# END FONTE GRANDE")
    return "\n".join(linhas)


def grava_meta(meta, caminho_gd):
    txt = open(caminho_gd, encoding="utf-8").read()
    bloco = gd_bloco_fonte(meta)
    if "# BEGIN FONTE GRANDE" in txt:
        txt = re.sub(r"# BEGIN FONTE GRANDE.*?# END FONTE GRANDE", lambda _m: bloco, txt, flags=re.S)
    else:
        txt = txt.rstrip("\n") + "\n\n\n" + bloco + "\n"
    open(caminho_gd, "w", encoding="utf-8", newline="\n").write(txt)
