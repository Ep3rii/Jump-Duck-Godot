"""As aves que o Rei prendeu, voando de lado com o dorso reto na linha 5: e nele que o pato pisa."""
import math

from revisao_47_palafitas_partes.tinta import bloco, contorna, folha, ponto, tira

CONTORNO = "3e2731"
QUADROS = 16
BICO, OLHO = "feae34", "181425"
# corpo, claro, sombra, asa, ponta da asa
BRANCA = ("ffffff", "ffffff", "c0cbdc", "c0cbdc", "8b9bb4")
AZUL = ("0099db", "2ce8f5", "124e89", "124e89", "0099db")


def _asa(img, abertura, cores):
    """Asa de 7 px presa ao dorso; abertura vai de -1 (embaixo) a 1 (em cima)."""
    asa, ponta = cores[3], cores[4]
    for i in range(6):
        x = 9 - i
        y = round(6 - abertura * i * 0.75)
        bloco(img, x, min(y, 13), x, min(y + 1, 14), ponta if i > 3 else asa)


def _corpo(img, cores, piado):
    corpo, claro, sombra = cores[:3]
    bloco(img, 4, 6, 11, 9, corpo)
    bloco(img, 5, 10, 9, 10, sombra)
    bloco(img, 4, 9, 6, 9, sombra)
    bloco(img, 1, 7, 3, 8, sombra)  # cauda
    bloco(img, 11, 5, 13, 8, corpo)
    ponto(img, 11, 5, claro)
    ponto(img, 13, 6, OLHO)
    ponto(img, 14, 7, BICO)
    if piado:
        ponto(img, 14, 8, BICO)


def _quadro(cores, q):
    img = folha(16, 16)
    _corpo(img, cores, q in (5, 6))
    abertura = math.sin(math.tau * q / QUADROS)
    _asa(img, -0.45 + 0.85 * abertura, cores)
    # as penas da ponta atrasam em relacao a asa: nenhum quadro repete o da volta
    atraso = round(1.4 * math.sin(math.tau * (q - 3) / QUADROS))
    ponto(img, 1, 8 + atraso, cores[4])
    ponto(img, 6 + q % 4, 10, cores[1] if q < 8 else cores[2])
    return contorna(img, CONTORNO)


def ave(cores):
    return tira([_quadro(cores, q) for q in range(QUADROS)])


def ave_branca():
    return ave(BRANCA)


def ave_azul():
    return ave(AZUL)


def passarinho(img, x, y, cores, asa_erguida):
    """Ave pequena de 6x5 dentro da gaiola."""
    bloco(img, x, y + 1, x + 4, y + 3, cores[0])
    bloco(img, x + 3, y, x + 5, y + 2, cores[0])
    ponto(img, x + 5, y + 1, OLHO)
    bloco(img, x + 1, y + (0 if asa_erguida else 2), x + 2, y + (1 if asa_erguida else 3), cores[3])
