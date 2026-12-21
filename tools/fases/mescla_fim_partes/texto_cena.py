"""Edicoes no texto da cena (.tscn) usadas pelo mescla_fim.py: ext_resources e camadas."""
import re

import cena_util as cu
from mescla_fim_partes.config import PEDRA_ID, PEDRA_TRES


def garante_ext(s, tres, ident):
    if 'id="%s"' % ident in s:
        return s
    linha = '[ext_resource type="TileSet" path="%s" id="%s"]\n' % (tres, ident)
    i = s.index("\n\n", s.index("[ext_resource")) + 1  # fim do bloco de ext_resource
    return s[:i] + linha + s[i:]


def garante_ext_pedra(s):
    return garante_ext(s, PEDRA_TRES, PEDRA_ID)


def tira_ext(s, ident):
    """Tira o ext_resource 'ident' se nada mais usa ExtResource("ident")."""
    if 'ExtResource("%s")' % ident in s:
        return s
    return re.sub(r'\[ext_resource [^\n]*id="%s"\]\n' % re.escape(ident), "", s)


def poe_camada(s, nome, depois_de, cabecalho, props):
    """Cria (ou recria) o no TileMapLayer 'nome' logo depois do no 'depois_de'."""
    s = cu.tira_no(s, nome)
    m = cu.corpo(s, depois_de)
    # o corpo do no termina em fim de linha e o texto seguinte comeca com a linha em branco
    bloco = cu.NL + cabecalho + cu.NL + "".join(p + cu.NL for p in props)
    fim = m.end(2)
    return s[:fim] + bloco + s[fim:]
