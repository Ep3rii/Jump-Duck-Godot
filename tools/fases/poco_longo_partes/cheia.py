"""Trecho 4, a cheia: a agua sobe atras do pato ate a boca do poco. As lajes largas, ora de um lado ora do
outro, prendem quem so se deixa levar boiando."""
from gerar_partes.tiles import meio, px
from poco_longo_partes.medidas import cava, laje, pedra_solta

LAJES = ((83, 20, 22), (80, 25, 27), (74, 35, 41), (68, 18, 29), (62, 18, 20), (59, 23, 25), (56, 28, 41),
         (50, 38, 41), (44, 18, 31), (38, 19, 21), (35, 24, 26), (32, 29, 41), (26, 38, 40), (20, 28, 30),
         (14, 18, 20))
PEDRAS = ((77, 30), (71, 31), (65, 23), (53, 33), (47, 34), (41, 25), (29, 34), (23, 33), (17, 23))


def monta_cheia(f):
    for linha, c0, c1 in LAJES:
        laje(f, linha, c0, c1)
    for linha, coluna in PEDRAS:
        pedra_solta(f, linha, coluna)
    cava(f, 42, 50, 46, 4)
    f.add("vida", meio(45), px(50))
    f.add("flor", meio(19), px(38))
    f.add("checkpoint", meio(22), px(44))
    f.add("corvo", meio(29), px(62), alcance=64.0)
    f.add("corvo", meio(30), px(37), alcance=64.0)
