"""Todas as pecas do fundos.py por nome de arquivo (sem .png)."""
from fundos_partes.ceu import NUVENS, lua, nuvem, sol
from fundos_partes.grade import tira
from fundos_partes.interior import bandeira, coluna, janela_torre, parede
from fundos_partes.montanhas import montanhas
from fundos_partes.morros import colinas_longe, colinas_perto
from fundos_partes.tocha import tocha
from fundos_partes.torres_longe import torre


def pecas():
    p = {
        "montanhas": montanhas(),
        "colinas_longe": colinas_longe(),
        "colinas_perto": colinas_perto(),
        "sol": tira([sol(i) for i in range(16)]),
        "lua": lua(),
        "torre_longe": torre("torre_longe"),
        "torre_media": torre("torre_media"),
        "torre_perto": torre("torre_perto"),
        "parede": parede(),
        "janela": janela_torre(),
        "tocha": tira([tocha(i) for i in range(16)]),
        "coluna": coluna(),
        "bandeira": bandeira(),
    }
    for nome in NUVENS:
        p[nome] = nuvem(nome)
    return p
