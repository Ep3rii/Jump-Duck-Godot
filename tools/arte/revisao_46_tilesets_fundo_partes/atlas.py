"""Pecas de arte encaixadas em grades de 16x16 (atlas dos TileSets do fundo)."""
from PIL import Image

T = 16


def encaixa(peca: Image.Image, embaixo: int = 0) -> Image.Image:
    """A peca numa grade de 16 px: alinhada embaixo (com 'embaixo' px livres sob ela) e centrada."""
    w = -(-peca.width // T) * T
    h = -(-(peca.height + embaixo) // T) * T
    grade = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    grade.paste(peca, ((w - peca.width) // 2, h - embaixo - peca.height))
    return grade


def tira_animada(tira: Image.Image, quadros: int) -> Image.Image:
    """Os quadros lado a lado, cada um na sua grade."""
    w = tira.width // quadros
    grades = [encaixa(tira.crop((i * w, 0, (i + 1) * w, tira.height))) for i in range(quadros)]
    saida = Image.new("RGBA", (grades[0].width * quadros, grades[0].height), (0, 0, 0, 0))
    for i, grade in enumerate(grades):
        saida.paste(grade, (i * grades[0].width, 0))
    return saida
