"""Revisao de arte, lote 16: placa de SAIDA da fase (placa de madeira com seta).

Peca (1 px do arquivo = 1 px do jogo, so Endesga 32, alfa 0/255):
  seta.png  320x24  16 quadros de 20x24. Placa de madeira com a seta apontando para a direita,
                    pregada no alto de um poste. A tabua balanca de leve com o vento, inclinando
                    em volta do prego (topo do poste): cada coluna da tabua sobe ou desce um
                    pouco conforme a distancia ate o prego, e as pontas chegam a 2 px para cima
                    ou para baixo. O degrau da inclinacao anda pela tabua quadro a quadro, entao
                    o balanco e gradual (sem "tranco"). O vento empurra mais rapido do que a
                    tabua volta (tempo torcido: t + 0.6 * sen t), de modo que quase todas as
                    silhuetas sao diferentes (13 de 16, conferido abaixo: minimo 12); alem disso um brilho claro corre pela
                    madeira da esquerda para a direita (como a tabua da placa de dica). O poste
                    fica parado. Contorno de 1 px 3e2731 (pixelkit.CONTORNO:
                    familia dos objetos de madeira) em volta de tudo; a seta pintada tambem e
                    3e2731.
                    Origem no jogo (scripts/objetos/saida.gd): o pe do poste = pixel (10, 24) do quadro
                    (o quadro e desenhado em x - 10, y - 24). Para a saida para a esquerda o
                    jogo espelha o quadro (a seta passa a apontar para a esquerda).

Uso: python tools/arte/revisao_16_placa.py [--salvar]
  sem argumento: previa ampliada em tools/arte/saida/revisao_16.png e GIF revisao_16_placa.gif
  --salvar: grava o PNG acima 1:1 com PIL (so se a paleta e os 16 quadros distintos passarem).
"""
import itertools
import math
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

N = 16
TAU = 2 * math.pi
PAL = set(ENDESGA32)
W, H = 20, 24
PE = (10, 24)          # pe do poste (origem no jogo)
PREGO_X = 9.5          # a tabua inclina em volta do prego (topo do poste)
MEIA = 7.5             # px do prego ate a ponta da tabua (para a conta da inclinacao)
PONTA = 2.2            # px que a ponta sobe/desce no balanco mais forte


def c(h):
    t = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert t in PAL, h
    return t + (255,)


V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))

LINHA = c(CONTORNO)
MADEIRA_LUZ, MADEIRA, MADEIRA_SOMBRA = c("d77643"), c("b86f50"), c("733e39")
BRILHO, BRILHO_TOPO = c("e4a672"), c("ead4aa")
TINTA = c(CONTORNO)  # a seta pintada na tabua

# poste parado: 2 px (madeira e sombra), do topo da tabua ate o chao
POSTE = {}
for _y in range(11, H):
    POSTE[(9, _y)] = MADEIRA
    POSTE[(10, _y)] = MADEIRA_SOMBRA


def _ponta(v):
    """Fim da tabua (u) na linha v: a ponta da seta da propria placa (como a placa antiga)."""
    return 14.0 + max(0.0, 3.5 - abs(v - 7.5))


def _tabua(u, v, f):
    """Cor da tabua no ponto (u, v) do desenho parado, ou None se fica fora dela."""
    if not (4.0 <= v < 11.0 and 2.0 <= u < _ponta(v)):
        return None
    # seta pintada: haste e cabeca (triangulo)
    if 7.0 <= v < 8.0 and 3.0 <= u < 10.0:
        return TINTA
    if 9.0 <= u < 12.5 and abs(v - 7.5) < (12.5 - u) * 0.95:
        return TINTA
    topo = v < 5.0
    base = v >= 10.0
    # brilho diagonal correndo pela madeira (um pouco inclinado, 2 px de largura)
    g = 0.5 + f * 1.05
    s = u + (v - 4.0) * 0.5
    if g <= s < g + 1.6 and not base:
        return BRILHO_TOPO if topo else BRILHO
    if topo:
        return MADEIRA_LUZ
    if base:
        return MADEIRA_SOMBRA
    return MADEIRA


def balanco(f):
    """-1..1: inclinacao da tabua no quadro f. O tempo e torcido (t + 0.6 * sen t): o vento
    empurra rapido e a tabua volta devagar, e nenhum quadro repete a inclinacao de outro."""
    t = TAU * (f + 0.5) / N
    return math.sin(t + 0.6 * math.sin(t))


def _tabua_inclinada(f, s):
    """Pixels da tabua no quadro f com a inclinacao s (dicionario (x, y) -> cor)."""
    tabua = {}
    for y, x in itertools.product(range(H), range(W)):
        # cada coluna sobe ou desce (inclinacao em volta do prego); o desenho parado e
        # lido na linha deslocada de volta
        dy = int(math.floor(PONTA * s * (x + 0.5 - PREGO_X) / MEIA + 0.5))
        cor = _tabua(x + 0.5, y - dy + 0.5, f)
        if cor is not None:
            tabua[(x, y)] = cor
    return tabua


def _anel_de_fora(px):
    """Contorno de 1 px por fora da silhueta inteira (4 vizinhos), dentro do quadro."""
    anel = set()
    for (x, y), (dx, dy) in itertools.product(list(px), V4):
        n = (x + dx, y + dy)
        if n not in px and 0 <= n[0] < W and 0 <= n[1] < H:
            anel.add(n)
    return anel


def quadro(f):
    s = balanco(f)
    px = dict(POSTE)
    px.update(_tabua_inclinada(f, s))
    anel = _anel_de_fora(px)
    for q in anel:
        px[q] = LINHA
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = im.load()
    for (x, y), cor in px.items():
        d[x, y] = cor
    return im


def tira(quadros):
    im = Image.new("RGBA", (W * len(quadros), H), (0, 0, 0, 0))
    for i, q in enumerate(quadros):
        im.paste(q, (i * W, 0))
    return im


def distintos(imgs):
    vistos = []
    idx = []
    for im in imgs:
        b = im.tobytes()
        if b not in vistos:
            vistos.append(b)
        idx.append(vistos.index(b))
    return len(vistos), idx


def checa_paleta(im):
    ruins = set()
    for p in (im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()):
        if p[3] not in (0, 255) or (p[3] and p[:3] not in PAL):
            ruins.add(p)
    return not ruins


def previa(quadros):
    ceu = (0, 153, 219, 255)
    grama = (99, 199, 77, 255)
    terra = (184, 111, 80, 255)
    # 1) os 16 quadros lado a lado em 10x, no ceu
    sep = 2
    lin = Image.new("RGBA", ((W + sep) * N, H), ceu)
    for i, q in enumerate(quadros):
        lin.alpha_composite(q, (i * (W + sep), 0))
    lin = lin.resize((lin.width * 10, lin.height * 10), Image.NEAREST)
    # 2) no chao de grama (1:1, ampliada 6x): para a direita e espelhada para a esquerda
    cena = Image.new("RGBA", (96, 40), ceu)
    for x in range(96):
        for y in range(32, 40):
            cena.putpixel((x, y), grama if y < 34 else terra)
    cena.alpha_composite(quadros[3], (30 - PE[0], 32 - PE[1]))
    cena.alpha_composite(quadros[11].transpose(Image.FLIP_LEFT_RIGHT), (70 - (W - PE[0]), 32 - PE[1]))
    cena = cena.resize((cena.width * 6, cena.height * 6), Image.NEAREST)
    out = Image.new("RGBA", (max(lin.width, cena.width), lin.height + cena.height + 12),
                    (90, 90, 90, 255))
    out.alpha_composite(lin, (0, 0))
    out.alpha_composite(cena, (0, lin.height + 12))
    out.save(os.path.join(OUT, "revisao_16.png"))
    fr = []
    for q in quadros:
        bg = Image.new("RGBA", q.size, ceu)
        bg.alpha_composite(q)
        fr.append(bg.convert("RGB").resize((W * 10, H * 10), Image.NEAREST))
    fr[0].save(os.path.join(OUT, "revisao_16_placa.gif"), save_all=True, append_images=fr[1:],
               duration=100, loop=0, disposal=1)


def main():
    quadros = [quadro(f) for f in range(N)]
    im = tira(quadros)
    n, idx = distintos(quadros)
    # silhuetas (so o alfa): o balanco tem de aparecer sem contar o brilho
    ns, idx_s = distintos([q.getchannel("A") for q in quadros])
    ok = checa_paleta(im) and n == N and ns >= 12
    print("seta  %dx%d  %d distintos %s%s" % (im.width, im.height, n, idx,
                                             "" if ok else "  !! reprovada"))
    print("      %d silhuetas distintas %s (minimo 12)" % (ns, idx_s))
    previa(quadros)
    print("previa: tools/arte/saida/revisao_16.png (+ revisao_16_placa.gif)")
    if "--salvar" in sys.argv:
        if not ok:
            print("NAO gravei: corrija os avisos acima")
            return
        dest = os.path.join(ARTE, "seta.png")
        im.save(dest)
        print("gravado", os.path.relpath(dest, ROOT))


if __name__ == "__main__":
    main()
