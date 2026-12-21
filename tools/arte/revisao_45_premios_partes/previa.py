"""Previas ampliadas do lote 45: os chapeus no pato e as tiras da interface nos fundos do jogo."""
import os

from PIL import Image
from pixelkit.paleta import hexc

from revisao_45_premios_partes.chapeus import DESLOCAMENTO, PES_DO_PATO

FUNDOS_DA_INTERFACE = ("3e2731", "181425", "c0cbdc")
FUNDO_DOS_CHAPEUS = "0099db"
QUADRO_PATO = 16
CELULA = (20, 24)
PATO_NA_CELULA = (2, 7)     # sobra em cima para o chapeu, que sai do quadro do pato
ANIMACOES = (("pato_parado", (0, 4, 10)), ("pato_correndo", (0, 3, 6, 10)))


def previa_dos_chapeus(pecas: dict[str, Image.Image], pasta_arte: str, escala: int = 8) -> Image.Image:
    """Uma linha por chapeu: parado e correndo, sempre com o mesmo deslocamento do jogo."""
    poses = [(nome, q) for nome, quadros in ANIMACOES for q in quadros]
    folha = Image.new("RGBA", (CELULA[0] * len(poses), CELULA[1] * len(pecas)), hexc(FUNDO_DOS_CHAPEUS))
    for linha, chapeu in enumerate(pecas.values()):
        for coluna, (nome, q) in enumerate(poses):
            celula = _pato_de_chapeu(os.path.join(pasta_arte, nome + ".png"), q, chapeu)
            folha.alpha_composite(celula, (coluna * CELULA[0], linha * CELULA[1]))
    return _ampliada(folha, escala)


def _pato_de_chapeu(caminho: str, q: int, chapeu: Image.Image) -> Image.Image:
    with Image.open(caminho) as arquivo:
        pato = arquivo.convert("RGBA").crop((q * QUADRO_PATO, 0, (q + 1) * QUADRO_PATO, QUADRO_PATO))
    celula = Image.new("RGBA", CELULA, (0, 0, 0, 0))
    celula.alpha_composite(pato, PATO_NA_CELULA)
    canto = tuple(PATO_NA_CELULA[i] + PES_DO_PATO[i] + DESLOCAMENTO[i] for i in range(2))
    celula.alpha_composite(chapeu, canto)
    return celula


def previa_da_tira(tira: Image.Image, escala: int) -> Image.Image:
    """A tira repetida sobre cada fundo em que a interface pode mostrar a peca."""
    altura = tira.height + 2
    folha = Image.new("RGBA", (tira.width, altura * len(FUNDOS_DA_INTERFACE)))
    for i, fundo in enumerate(FUNDOS_DA_INTERFACE):
        folha.paste(hexc(fundo), (0, i * altura, tira.width, (i + 1) * altura))
        folha.alpha_composite(tira, (0, i * altura + 1))
    return _ampliada(folha, escala)


def _ampliada(img: Image.Image, escala: int) -> Image.Image:
    return img.resize((img.width * escala, img.height * escala), Image.NEAREST)
