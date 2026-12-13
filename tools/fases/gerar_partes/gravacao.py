"""Grava scenes/<fase>.tscn depois das conferencias (com erro, nada e gravado)."""
import os
import sys

from gerar_partes.cena_tscn import tscn
from gerar_partes.conferencia import conferir_caminhos, conferir_desenho

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SCENES = os.path.join(ROOT, "scenes")


def erros_da_fase(fase):
    return conferir_caminhos(fase) + conferir_desenho(fase)


def gravar(fase):
    erros = erros_da_fase(fase)
    if erros:
        sys.exit("ERRO em %s, nada gravado:\n  %s" % (fase.level_id, "\n  ".join(erros)))
    path = os.path.join(SCENES, fase.level_id + ".tscn")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(tscn(fase))
    print("gravado", path)
