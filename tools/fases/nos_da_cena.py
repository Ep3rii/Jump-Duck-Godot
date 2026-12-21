"""Edicoes no texto da cena (.tscn) : ext_resources, filhos e nos (guardas_caixa.py e pena_secreta.py)."""
import re

import cena_util as cu


def garante_ext(s, tipo, caminho, ident):
    """Garante o ext_resource; devolve (s, id em uso)."""
    m = re.search(r'\[ext_resource type="%s" path="%s" id="([^"]+)"\]' % (tipo, re.escape(caminho)), s)
    if m:
        return s, m.group(1)
    linha = '[ext_resource type="%s" path="%s" id="%s"]\n' % (tipo, caminho, ident)
    i = s.index("\n\n", s.index("[ext_resource")) + 1
    return s[:i] + linha + s[i:], ident


def limpa_ext(s):
    """Tira os ext_resource que ninguem mais usa."""
    for ident in re.findall(r'\[ext_resource [^\n]*id="([^"]+)"\]', s):
        if 'ExtResource("%s")' % ident not in s:
            s = re.sub(r'\[ext_resource [^\n]*id="%s"\]\n' % re.escape(ident), "", s)
    return s


def filhos(s, pai):
    return re.findall(r'\[node name="([^"]+)"[^\n]*parent="%s"[^\n]*\]' % re.escape(pai), s)


def tira_filhos(s, pai):
    for n in filhos(s, pai):
        s = cu.tira_no(s, n)
    return s


def fmt(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, float):
        return ("%.2f" % v).rstrip("0").rstrip(".") if v != int(v) else "%.1f" % v
    if isinstance(v, str):
        return v
    return str(v)


def _ultimo_descendente(s, pai):
    """No depois do qual entra um filho novo de 'pai': o ultimo descendente do ultimo filho."""
    irmaos = filhos(s, pai)
    if pai == ".":
        ancora = irmaos[-1] if irmaos else None
        # o ultimo no da raiz pode ter filhos: insere depois do ultimo descendente dele
        while ancora is not None and filhos(s, ancora):
            ancora = filhos(s, ancora)[-1]
        return ancora
    ancora = irmaos[-1] if irmaos else pai
    while ancora != pai and filhos(s, ancora):
        ancora = filhos(s, ancora)[-1]
    return ancora


def poe_no(s, nome, pai, inst=None, tipo=None, props=()):
    """Cria (ou recria) o no 'nome' como ULTIMO filho de 'pai' ("." = raiz)."""
    s = cu.tira_no(s, nome)
    cab = '[node name="%s"' % nome
    if tipo:
        cab += ' type="%s"' % tipo
    cab += ' parent="%s"' % pai
    if inst:
        cab += ' instance=ExtResource("%s")' % inst
    cab += "]"
    bloco = cab + "\n" + "".join("%s = %s\n" % (k, fmt(v)) for k, v in props)
    m = cu.corpo(s, _ultimo_descendente(s, pai))
    fim = m.end(2)
    return s[:fim] + "\n" + bloco + s[fim:]


def pos(x, y):
    num = lambda v: str(int(v)) if v == int(v) else repr(float(v))  # noqa: E731
    return "Vector2(%s, %s)" % (num(x), num(y))
