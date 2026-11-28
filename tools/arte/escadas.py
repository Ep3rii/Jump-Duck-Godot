"""Escadas (blocos diagonais): acrescenta a linha 9 nos tilesets de grama e de pedra.
  bloco 36 (coluna 0, linha 9): escada que SOBE PARA A DIREITA  (/)  -> custom data rampa = 1
  bloco 37 (coluna 1, linha 9): escada que SOBE PARA A ESQUERDA (\\) -> custom data rampa = -1
Cada bloco tem 4 degraus de 4 px (a colisao em solids.gd usa os mesmos 4 degraus e o pato sobe
e desce sozinho degraus de ate 4 px, entao anda na diagonal sem pular).
Cores tiradas do proprio tileset (Endesga 32); a terra/pedra de dentro vem do bloco de interior.
Idempotente: usa so as 9 primeiras linhas (144 px) e refaz a linha 9.
Uso: python tools/arte/escadas.py   (grava assets/sprites/arte/tileset_grama.png e tileset_pedra.png)
Se o tileset_novos.py regravar o tileset de grama, rode este de novo."""
import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")


def hexc(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


# faixa do degrau de cima para baixo (d = 0, 1, 2, 3) e a cor da quina vertical
ESTILOS = {
    "tileset_grama": {"faixa": ["265c42", "63c74d", "63c74d", "3e8948"], "baixo": "733e39",
                      "quina": "265c42"},
    "tileset_pedra": {"faixa": ["181425", "c0cbdc", "8b9bb4", "5a6988"], "baixo": None,
                      "quina": "181425"},
}


def degrau_topo(x):
    """Topo do degrau na coluna x (escada que sobe para a direita)."""
    return 12 - 4 * (x // 4)


def bloco_escada(sheet, estilo):
    """Bloco 16x16 da escada que sobe para a direita."""
    out = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    interior = sheet.crop((16, 48, 32, 64))  # bloco 13: interior (terra / pedra)
    for x in range(16):
        yt = degrau_topo(x)
        for y in range(yt, 16):
            d = y - yt
            if d < 4:
                c = hexc(estilo["faixa"][d])
                if x % 4 == 0 and d > 0:
                    c = hexc(estilo["quina"])  # quina do degrau (contorno do espelho)
            elif d == 4 and estilo["baixo"]:
                c = hexc(estilo["baixo"])
            else:
                c = interior.getpixel((x, y))
            out.putpixel((x, y), c)
    return out


def main():
    for nome, estilo in ESTILOS.items():
        path = os.path.join(ARTE, nome + ".png")
        sheet = Image.open(path).convert("RGBA").crop((0, 0, 64, 144))
        novo = Image.new("RGBA", (64, 160), (0, 0, 0, 0))
        novo.paste(sheet, (0, 0))
        sobe_dir = bloco_escada(sheet, estilo)
        novo.paste(sobe_dir, (0, 144))
        novo.paste(sobe_dir.transpose(Image.FLIP_LEFT_RIGHT), (16, 144))
        novo.save(path)
        print("gravado", path)


if __name__ == "__main__":
    main()
