"""Texto da cena (.tscn) da fase 1 longa: a lista de linhas (Cena) e a formatacao dos valores."""
import re


def fmt(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, str):
        return '"%s"' % v
    raise TypeError(v)


class Cena:
    def __init__(self, uids):
        self.linhas = []
        self.uids = uids

    def no(self, nome, tipo=None, pai=None, inst=None, extra_cab="", props=()):
        cab = '[node name="%s"' % nome
        if tipo:
            cab += ' type="%s"' % tipo
        if pai is not None:
            cab += ' parent="%s"' % pai
        if nome in self.uids:
            cab += " unique_id=%s" % self.uids[nome]
        cab += extra_cab
        if inst:
            cab += ' instance=ExtResource("%s")' % inst
        cab += "]"
        self.linhas.append("")
        self.linhas.append(cab)
        for k, v in props:
            self.linhas.append("%s = %s" % (k, v))


def uids_atuais(s):
    return {m.group(1): m.group(2) for m in re.finditer(r'\[node name="([^"]+)"[^\]]*unique_id=(\d+)', s)}


def pos(x, y):
    return "Vector2(%d, %d)" % (x, y)
