"""OBSOLETO para a grama: a escada do tileset de grama (linha 9, blocos 36/37) agora e desenhada
pelo revisao_11_fundos.py; este script so refaz a linha 9 do tileset de PEDRA.
  bloco 36 (coluna 0, linha 9): escada que SOBE PARA A DIREITA  (/)  -> custom data rampa = 1
  bloco 37 (coluna 1, linha 9): escada que SOBE PARA A ESQUERDA (\\) -> custom data rampa = -1
Cada bloco tem 4 degraus de 4 px (a colisao em solids.gd usa os mesmos 4 degraus e o pato sobe
e desce sozinho degraus de ate 4 px, entao anda na diagonal sem pular).
Cores tiradas do proprio tileset (Endesga 32); a pedra de dentro vem do bloco de interior.
Idempotente: usa so as 9 primeiras linhas (144 px) e refaz a linha 9.
Uso: python tools/arte/escadas.py --salvar   (grava so assets/sprites/arte/tileset_pedra.png)
Sem --salvar nao grava nada. Para a grama, rode o revisao_11_fundos.py."""
import os
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")


def hexc(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


# faixa do degrau de cima para baixo (d = 0, 1, 2, 3) e a cor da quina vertical
# (a grama saiu daqui: a escada dela e do revisao_11_fundos.py e este script a regravaria velha)
ESTILOS = {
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
            out.putpixel((x, y), _cor_escada(interior, estilo, x, y, y - yt))
    return out


def _cor_escada(interior, estilo, x, y, d):
    """Cor do pixel (x, y), d px abaixo do topo do degrau: faixa, quina, baixo ou interior."""
    if d < 4:
        if x % 4 == 0 and d > 0:
            return hexc(estilo["quina"])  # quina do degrau (contorno do espelho)
        return hexc(estilo["faixa"][d])
    if d == 4 and estilo["baixo"]:
        return hexc(estilo["baixo"])
    return interior.getpixel((x, y))


def main():
    if "--salvar" not in sys.argv:
        print("nada gravado (use --salvar para regravar a escada do tileset_pedra.png)")
        return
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
