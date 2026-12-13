"""Revisao de arte, lote 15: tocha de parede no CENARIO (sai do parallax).

Peca (1 px do arquivo = 1 px do jogo, so Endesga 32, alfa 0/255):
  cenario/tocha_parede.png  128x16  16 quadros de 8x16. Placa de ferro presa na parede (com dois
                                    rebites), braçadeira de ferro segurando o cabo de madeira,
                                    cuia de ferro em cima e a chama com 16 desenhos unicos (ponta
                                    que sobe e desce, balanco para os lados, bojo que anda para
                                    cima e uma lingua que se solta da ponta). O ferro e a madeira
                                    ficam parados; so a chama muda. Contorno de 1 px 3e2731
                                    (pixelkit.CONTORNO: familia dos objetos) em volta de tudo.
                                    Origem no jogo (scripts/cenario/decoracao.gd, tipo "Tocha"): o ponto
                                    de fixacao na parede = pixel (4, 13) do quadro, o meio da
                                    placa (o quadro e desenhado em x - 4, y - 13).

Uso: python tools/arte/revisao_15_tochas.py [--salvar]
  sem argumento: previa ampliada em tools/arte/saida/revisao_15.png e GIF revisao_15_tocha.gif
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
W, H = 8, 16
FIXACAO = (4, 13)  # ponto da parede onde a tocha fica presa (origem no jogo)


def c(h):
    t = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert t in PAL, h
    return t + (255,)


V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))

LINHA = c(CONTORNO)
FERRO_BRILHO, FERRO_LUZ, FERRO, FERRO_SOMBRA = c("8b9bb4"), c("5a6988"), c("3a4466"), c("262b44")
MADEIRA, MADEIRA_SOMBRA = c("b86f50"), c("733e39")
FOGO_C, FOGO, FOGO_MEIO, FOGO_LUZ = c("be4a2f"), c("f77622"), c("feae34"), c("fee761")

# ferro e madeira (parados em todos os quadros): {(x, y): cor}
SUPORTE = {}
for _x in range(1, 7):                      # cuia: borda de cima clara, lado direito na sombra
    SUPORTE[(_x, 8)] = FERRO_LUZ if _x < 6 else FERRO
for _x in range(2, 6):
    SUPORTE[(_x, 9)] = FERRO if _x < 5 else FERRO_SOMBRA
for _y in (10, 11):                         # cabo de madeira
    SUPORTE[(3, _y)] = MADEIRA
    SUPORTE[(4, _y)] = MADEIRA_SOMBRA
for _x in range(1, 7):                      # bracadeira atravessando a placa
    SUPORTE[(_x, 12)] = FERRO if _x in (1, 6) else (FERRO_BRILHO if _x == 2 else FERRO_LUZ)
SUPORTE.update({(1, 13): FERRO, (2, 13): FERRO_BRILHO, (3, 13): MADEIRA,  # placa com rebites
                (4, 13): MADEIRA_SOMBRA, (5, 13): FERRO_BRILHO, (6, 13): FERRO_SOMBRA})
for _x in range(2, 6):
    SUPORTE[(_x, 14)] = FERRO_SOMBRA


def _linha_fogo(fogo, y, topo, balanco, p, base_y):
    """Pixels da linha y da chama: largura cresce da ponta para a base, com bojo subindo."""
    rel = (y + 0.5 - topo) / float(base_y + 1 - topo)
    hw = 0.35 + 2.35 * math.sin(min(1.0, rel * 1.15) * math.pi / 2) ** 1.3
    hw += 0.45 * math.sin(TAU * 1.4 * rel - 2 * p) * (1 - rel * 0.5)  # bojo subindo
    meio = 4.0 + balanco * (1 - rel) ** 1.4
    for x in range(1, 7):
        if abs(x + 0.5 - meio) <= hw:
            fogo.add((x, y))


def _lingua(fogo, f):
    """Lingua que se solta da ponta (metade do laco), presa por 1 px enquanto sobe."""
    fase = (f % 8) / 8.0
    if not (0.2 < fase < 0.9 and fogo):
        return
    ty = min(y for _, y in fogo)
    tx = [x for x, y in fogo if y == ty]
    lx = int(round(sum(tx) / len(tx) + (0.5 if f >= 8 else -0.5)))
    ly = ty - 1 - int(fase * 2)
    if ly >= 1 and 1 <= lx <= 6:
        fogo.add((lx, ly))
    if ly >= 1 and 1 <= lx <= 6 and ly < ty - 1:
        fogo.add((lx, ly + 1))


def _camadas(fogo, base_y):
    """Camada de cada pixel, de fora (0) para dentro (3); a cuia embaixo conta como "dentro"."""
    cuia = {(x, base_y + 1) for x in range(1, 7)}
    camada = {}
    atual = set(fogo)
    for k in range(3):
        viz = atual | cuia
        borda = {q for q in atual if any((q[0] + dx, q[1] + dy) not in viz for dx, dy in V4)}
        for q in borda:
            camada[q] = k
        atual -= borda
    for q in atual:
        camada[q] = 3
    return camada


def chama(f):
    """Pixels da chama (x, y) -> cor, so nas linhas 1..7 e colunas 1..6 (sobra 1 px para o
    contorno). Fases que fecham em 16: ponta, balanco e bojo com periodos diferentes."""
    p = TAU * f / N
    topo = 2.2 + 1.1 * math.sin(p) + 0.6 * math.sin(2 * p + 1.1)    # ponta sobe e desce
    balanco = 1.1 * math.sin(p + 0.6) + 0.5 * math.sin(3 * p + 0.3)  # ponta para os lados
    base_y = 7
    fogo = set()
    for y in range(1, base_y + 1):
        if y + 0.5 >= topo:
            _linha_fogo(fogo, y, topo, balanco, p, base_y)
    for x in range(2, 6):                   # a chama sempre assenta na cuia
        fogo.add((x, base_y))
    _lingua(fogo, f)
    out = {}
    for (x, y), k in _camadas(fogo, base_y).items():
        if k == 0:
            # borda: vermelho escuro no lado da sombra (direita) e no alto, laranja no resto
            cor = FOGO_C if (x >= 5 or y <= topo + 0.8) else FOGO
        else:
            cor = (FOGO, FOGO_MEIO, FOGO_LUZ)[min(k, 2)]
        out[(x, y)] = cor
    # brasa: o miolo de baixo fica sempre o mais claro (o fogo nasce quente da cuia)
    for x in (3, 4):
        out[(x, base_y)] = FOGO_LUZ if (x + f) % 3 else FOGO_MEIO
    return out


def quadro(f):
    px = dict(SUPORTE)
    px.update(chama(f))
    # contorno de 1 px por fora da silhueta inteira (4 vizinhos)
    anel = set()
    for (x, y), (dx, dy) in itertools.product(px, V4):
        n = (x + dx, y + dy)
        if n not in px and 0 <= n[0] < W and 0 <= n[1] < H:
            anel.add(n)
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
    parede = Image.open(os.path.join(ARTE, "fundo", "parede.png")).convert("RGBA")
    escuro = (24, 20, 37, 255)
    # 1) os 16 quadros lado a lado em 10x, num fundo escuro
    sep = 2
    lin = Image.new("RGBA", ((W + sep) * N, H), escuro)
    for i, q in enumerate(quadros):
        lin.alpha_composite(q, (i * (W + sep), 0))
    lin = lin.resize((lin.width * 10, lin.height * 10), Image.NEAREST)
    # 2) na parede da torre (1:1, ampliada 5x), tres tochas em fases diferentes
    cena = Image.new("RGBA", (128, 64), escuro)
    for y in range(0, 64, 64):
        for x in range(0, 128, 64):
            cena.alpha_composite(parede, (x, y))
    for k, x in enumerate((20, 64, 108)):
        cena.alpha_composite(quadros[(k * 5) % N], (x - FIXACAO[0], 40 - FIXACAO[1]))
    cena = cena.resize((cena.width * 5, cena.height * 5), Image.NEAREST)
    out = Image.new("RGBA", (max(lin.width, cena.width), lin.height + cena.height + 12),
                    (90, 90, 90, 255))
    out.alpha_composite(lin, (0, 0))
    out.alpha_composite(cena, (0, lin.height + 12))
    out.save(os.path.join(OUT, "revisao_15.png"))
    fr = []
    for q in quadros:
        bg = Image.new("RGBA", q.size, escuro)
        bg.alpha_composite(q)
        fr.append(bg.convert("RGB").resize((W * 12, H * 12), Image.NEAREST))
    fr[0].save(os.path.join(OUT, "revisao_15_tocha.gif"), save_all=True, append_images=fr[1:],
               duration=83, loop=0, disposal=1)


def main():
    quadros = [quadro(f) for f in range(N)]
    im = tira(quadros)
    n, idx = distintos(quadros)
    ok = checa_paleta(im) and n == N
    print("cenario/tocha_parede  %dx%d  %d distintos %s%s" % (im.width, im.height, n, idx,
                                                             "" if ok else "  !! reprovada"))
    previa(quadros)
    print("previa: tools/arte/saida/revisao_15.png (+ revisao_15_tocha.gif)")
    if "--salvar" in sys.argv:
        if not ok:
            print("NAO gravei: corrija os avisos acima")
            return
        dest = os.path.join(ARTE, "cenario", "tocha_parede.png")
        im.save(dest)
        print("gravado", os.path.relpath(dest, ROOT))


if __name__ == "__main__":
    main()
