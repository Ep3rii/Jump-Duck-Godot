"""Conferencia do lote 45: tamanho esperado de cada peca, so Endesga 32 e alfa 0 ou 255."""
from PIL import Image
from pixelkit.paleta import ENDESGA32

PALETA = {tuple(cor[:3]) for cor in ENDESGA32}


def problemas_da_peca(nome: str, img: Image.Image, tamanho: tuple[int, int]) -> list[str]:
    problemas = []
    if img.size != tamanho:
        problemas.append("%s com %dx%d (esperado %dx%d)" % ((nome,) + img.size + tamanho))
    cores = {cor for _, cor in img.getcolors(img.width * img.height)}
    alfa_parcial = sorted(cor for cor in cores if cor[3] not in (0, 255))
    fora = sorted(cor for cor in cores if cor[3] and cor[:3] not in PALETA)
    if alfa_parcial:
        problemas.append("%s com alfa parcial: %s (esperado 0 ou 255)" % (nome, alfa_parcial))
    if fora:
        problemas.append("%s com cores fora da Endesga 32: %s" % (nome, fora))
    return problemas
