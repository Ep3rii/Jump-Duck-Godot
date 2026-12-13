"""Todos os portais por nome (listas de 16 quadros), na ordem das fases."""
from portais_partes.caminho import portal_caminho
from portais_partes.escadaria import portal_escadaria
from portais_partes.lago import portal_lago
from portais_partes.medidas import N
from portais_partes.pantano import portal_pantano
from portais_partes.poco import portal_poco
from portais_partes.topo import portal_topo
from portais_partes.torre import portal_torre
from portais_partes.trono import portal_trono
from portais_partes.vento import portal_vento

PORTAIS = [
    ("portal_caminho", portal_caminho),
    ("portal_lago", portal_lago),
    ("portal_pantano", portal_pantano),
    ("portal_torre", portal_torre),
    ("portal_trono", portal_trono),
    ("portal_escadaria", portal_escadaria),
    ("portal_vento", portal_vento),
    ("portal_poco", portal_poco),
    ("portal_topo", portal_topo),
]


def pecas():
    return {nome: [fn(i) for i in range(N)] for nome, fn in PORTAIS}
