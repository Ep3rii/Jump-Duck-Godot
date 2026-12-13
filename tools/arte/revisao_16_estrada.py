"""Revisao de arte, lote 16 (fim de fase): TERRA BATIDA, o topo de estrada do fim das fases ao
ar livre (tutorial, fase1 e fase2: o chao vai virando estrada perto da placa de saida).

Peca (1 px do arquivo = 1 px do jogo, so Endesga 32, alfa 0/255):
  cenario/estrada.png  64x16  4 blocos de 16x16 lado a lado (variacoes, escolhidas pela
                    posicao em level.gd _estrada_do_fim). Bloco de TOPO de terra: a primeira
                    linha e o contorno de 1 px 3e2731 (pixelkit.CONTORNO: familia da terra e da
                    madeira, o mesmo da beira de baixo do tileset de grama), embaixo dele a terra
                    batida clara e lisa (d77643 / e4a672) com sulcos de roda e pedrinhas inteiros
                    DENTRO do bloco (nada cortado na beira), escurecendo ate a terra b86f50 do
                    interior do tileset de grama, que emenda sem costura com o bloco de baixo.
                    Os lados nao tem contorno: o bloco emenda com o vizinho (grama ou estrada) na
                    mesma altura do topo. Opaco inteiro: cobre o bloco de grama embaixo (a camada
                    ChaoSeguinte fica por cima do Terreno).

Uso: python tools/arte/revisao_16_estrada.py [--salvar]
  sem argumento: previa ampliada em tools/arte/saida/revisao_16_estrada.png
  --salvar: grava o PNG acima 1:1 com PIL (so se a paleta passar).
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.contorno import CONTORNO  # noqa: E402
from pixelkit.paleta import ENDESGA32  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)

PAL = set(ENDESGA32)
T = 16
N = 4


def c(h):
    t = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert t in PAL, h
    return t + (255,)


LINHA = c(CONTORNO)
CLARA, LUZ, TERRA, SOMBRA = c("e4a672"), c("d77643"), c("b86f50"), c("733e39")
PEDRA_LUZ, PEDRA = c("c0cbdc"), c("8b9bb4")

# faixas de cima para baixo (linha 0 = contorno)
#   1-2  terra batida clara, 3-5 batida, 6 transicao pontilhada, 7-15 terra do interior
FAIXA = {1: CLARA, 2: CLARA, 3: LUZ, 4: LUZ, 5: LUZ}

# variacoes: sulcos [(x0, x1, y)], pedrinhas [(x, y)], pontos claros [(x, y)]
VARIACOES = [
    {"sulcos": [(2, 7, 3), (10, 14, 4)], "pedras": [(12, 9)], "pontos": [(5, 1), (13, 2)]},
    {"sulcos": [(1, 5, 4), (8, 13, 3)], "pedras": [(3, 11)], "pontos": [(10, 1)]},
    {"sulcos": [(4, 11, 4)], "pedras": [(9, 2), (2, 10)], "pontos": [(1, 2), (14, 1)]},
    {"sulcos": [(0, 3, 3), (6, 9, 4), (12, 15, 3)], "pedras": [(7, 12)], "pontos": [(4, 2)]},
]
# a linha 6 pontilha a passagem do batido para a terra (mesmo desenho nos 4: emenda nos lados)
PONTILHADO = [0, 1, 0, 0, 1, 0, 1, 0, 0, 1, 0, 0, 1, 0, 1, 0]


def _cor_faixa(x, y, v):
    """Cor do fundo do bloco v (contorno, batido, pontilhado e terra) no pixel (x, y)."""
    if y == 0:
        return LINHA
    if y in FAIXA:
        return FAIXA[y]
    if y == 6:
        return LUZ if PONTILHADO[(x + v * 0) % T] else TERRA
    return TERRA


def _sulco(d, x0, x1, y):
    """Sulco de roda na linha y, de x0 a x1, com a beirinha clara em cima (se for batido)."""
    beira = 0 < y - 1 and FAIXA.get(y - 1) is not None
    for x in range(x0, x1 + 1):
        d[x, y] = SOMBRA
        if beira:
            d[x, y - 1] = CLARA  # beirinha clara em cima do sulco


def bloco(v):
    var = VARIACOES[v]
    im = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    d = im.load()
    for y in range(T):
        for x in range(T):
            d[x, y] = _cor_faixa(x, y, v)
    for x0, x1, y in var["sulcos"]:
        _sulco(d, x0, x1, y)
    for x, y in var["pedras"]:
        # pedrinha de 2x2 (luz em cima) com sombra embaixo, sempre inteira no bloco
        assert 0 <= x < T - 1 and 1 <= y < T - 2, (x, y)
        d[x, y] = PEDRA_LUZ
        d[x + 1, y] = PEDRA
        d[x, y + 1] = PEDRA
        d[x + 1, y + 1] = PEDRA
        d[x, y + 2] = SOMBRA
        d[x + 1, y + 2] = SOMBRA
    for x, y in var["pontos"]:
        d[x, y] = LUZ if d[x, y] == CLARA else CLARA
    return im


def checa_paleta(im):
    for p in (im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()):
        if p[3] not in (0, 255) or (p[3] and p[:3] not in PAL):
            return False
    return True


def previa(tira):
    """Estrada em quadriculado com o topo de grama do tileset (como no fim da fase), 6x."""
    grama = Image.open(os.path.join(ARTE, "tileset_grama.png")).convert("RGBA")
    topo = grama.crop((1 * T, 4 * T, 2 * T, 5 * T))  # topo de grama (meio)
    terra = grama.crop((1 * T, 3 * T, 2 * T, 4 * T))  # interior
    ceu = (0, 153, 219, 255)
    cols = 16
    cena = Image.new("RGBA", (cols * T, 3 * T + 8), ceu)
    bayer = [0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15]
    for x in range(cols):
        estrada = x >= 12 or (x >= 4 and bayer[x - 4] / 16.0 < (x - 3) / 9.0)
        if estrada:
            v = (x * 5 + 3) % N
            cena.alpha_composite(tira.crop((v * T, 0, v * T + T, T)), (x * T, 8 + T))
        else:
            cena.alpha_composite(topo, (x * T, 8 + T))
        cena.alpha_composite(terra, (x * T, 8 + 2 * T))
    cena = cena.resize((cena.width * 6, cena.height * 6), Image.NEAREST)
    pecas = tira.resize((tira.width * 10, tira.height * 10), Image.NEAREST)
    out = Image.new("RGBA", (max(cena.width, pecas.width), cena.height + pecas.height + 12),
                    (90, 90, 90, 255))
    out.alpha_composite(pecas, (0, 0))
    out.alpha_composite(cena, (0, pecas.height + 12))
    out.save(os.path.join(OUT, "revisao_16_estrada.png"))


def main():
    tira = Image.new("RGBA", (T * N, T), (0, 0, 0, 0))
    for v in range(N):
        tira.paste(bloco(v), (v * T, 0))
    ok = checa_paleta(tira)
    print("cenario/estrada  %dx%d  %d blocos%s" % (tira.width, tira.height, N,
                                                  "" if ok else "  !! reprovada"))
    previa(tira)
    print("previa: tools/arte/saida/revisao_16_estrada.png")
    if "--salvar" in sys.argv:
        if not ok:
            print("NAO gravei: corrija os avisos acima")
            return
        dest = os.path.join(ARTE, "cenario", "estrada.png")
        tira.save(dest)
        print("gravado", os.path.relpath(dest, ROOT))


if __name__ == "__main__":
    main()
