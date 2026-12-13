"""Revisao de arte, lote 19 (BREJO): tileset do brejo e tileset de transicao (grama umida).

Pecas (1 px do arquivo = 1 px do jogo, so Endesga 32, alfa 0/255), com o MESMO arranjo de
blocos do tileset_grama.png (4 colunas x 10 linhas de 16x16, os mesmos indices que o auto-tile
de scripts/nucleo/level/auto_tile_grama.gd retile escolhe e o mesmo custom data solid/rampa do .tres):
  tileset_brejo.png        lama encharcada escura (733e39 com grumos 3e2731) e musgo ralo no
                           topo (3e8948/265c42, contorno 193c3e): so a primeira linha de musgo e
                           continua, embaixo dela ficam fiapos de musgo pendurados em ~40% das
                           colunas (o resto e lama). Sem flores. Variacoes:
                             16 topo liso (o que a agua.gd poe no fundo dos lagos)
                             17 topo com uma poca (3a4466/5a6988 com brilho 8b9bb4)
                             18 topo com pedra molhada
                             19 topo com cogumelo do brejo (c28569/ead4aa)
                             20 lama com pedras molhadas, 21 lama com raiz, 22 lama com tufo de
                             musgo enterrado, 23 lama com raiz bifurcada (21-23 mantem as
                             rachaduras escuras do tileset de grama).
                           Linha 8 (tronco e ponte das plataformas feitas a mao) fica com a
                           madeira escurecida e musgo; linha 9 (rampas) segue a mesma regra do topo.
  tileset_grama_umida.png  transicao fazenda -> brejo (fase 2): a grama continua (linha clara
                           63c74d so na primeira linha de grama, o resto um tom mais escuro), sem
                           margaridas (as flores viram grama), terra b86f50 com manchas de umidade
                           733e39 e as mesmas variacoes 17 (poca) e 19 (cogumelo) do brejo.
O bloco 0 (quadriculado de referencia) fica igual ao do tileset de grama.

Os dois sao gerados a partir do assets/sprites/arte/tileset_grama.png (formas iguais: as
silhuetas, quinas e o contorno de baixo 3e2731 nao mudam; so as cores e os detalhes de dentro).
Recursos do Godot: assets/tilesets/brejo_solida.tres e assets/tilesets/grama_umida_solida.tres
(copias do grama_solida.tres com a outra textura; mesmo custom data).

Uso: python tools/arte/revisao_19_brejo_tiles.py [--salvar]
  sem argumento: previas ampliadas em tools/arte/saida/revisao_19_*.png
  --salvar: grava os dois PNGs 1:1 (e as previas).
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.paleta import ENDESGA32  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)
FONTE = os.path.join(ARTE, "tileset_grama.png")

PAL = set(ENDESGA32)
T = 16


def hx(c):
    return "%02x%02x%02x" % tuple(c[:3])


def c(h):
    t = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert t in PAL, h
    return t + (255,)


GRAMA = {"63c74d", "3e8948", "265c42", "193c3e"}
FLOR = {"ffffff", "feae34", "fee761", "d77643"}
TERRA = {"b86f50", "733e39", "3e2731", "c28569", "e8b796"}


def _h(*v):
    n = 0
    for i, x in enumerate(v):
        n ^= (x + 17) * (73856093, 19349663, 83492791, 2654435761)[i % 4]
    return abs(n) % 1000


# ------------------------------------------------------------------ mapas de cor
MAPA_BREJO = {
    "63c74d": "3e8948", "3e8948": "265c42", "265c42": "193c3e", "193c3e": "193c3e",
    "b86f50": "733e39", "733e39": "3e2731", "3e2731": "3e2731",
    "d77643": "b86f50", "c28569": "b86f50", "e8b796": "c28569",
    "ffffff": "265c42", "feae34": "265c42", "fee761": "265c42",
    "c0cbdc": "8b9bb4", "8b9bb4": "5a6988", "5a6988": "3a4466", "3a4466": "262b44",
    "e43b44": "c28569", "a22633": "b86f50",
}
MAPA_UMIDA = {
    "ffffff": "63c74d", "feae34": "3e8948", "fee761": "63c74d", "d77643": "b86f50",
    "e43b44": "c28569", "a22633": "733e39",
}


def bloco(im, i):
    return (i % 4) * T, (i // 4) * T


def coluna_de_grama(im, x0, y0, x):
    """[(y, cor)] da faixa de grama do topo da coluna x do bloco: do primeiro pixel opaco
    enquanto for grama/flor. Vazio se a coluna nao comeca em grama."""
    out = []
    for y in range(T):
        p = im.getpixel((x0 + x, y0 + y))
        if p[3] == 0:
            if out:
                break
            continue
        if hx(p) in GRAMA or hx(p) in FLOR:
            out.append(y)
        else:
            break
    return out


def recolore(src, mapa, rala, salt):
    """Copia o tileset trocando as cores pelo mapa. 'rala': a grama do topo fica so com a linha
    de cima continua e fiapos pendurados em ~40% das colunas (o resto vira lama)."""
    im = src.copy()
    px = im.load()
    W, H = im.size
    for i in range(1, 40):
        x0, y0 = bloco(src, i)
        if y0 >= H:
            break
        faixas = {x: coluna_de_grama(src, x0, y0, x) for x in range(T)}
        for y in range(T):
            for x in range(T):
                p = src.getpixel((x0 + x, y0 + y))
                if p[3] == 0:
                    continue
                h = hx(p)
                novo = mapa.get(h, h)
                px[x0 + x, y0 + y] = c(novo)
        if not rala:
            continue
        for x in range(T):
            f = faixas[x]
            if len(f) < 4:
                continue
            fiapo = _h(x0 + x, salt, i) % 10 < 4
            if fiapo:
                continue
            # duas linhas de musgo (clara e escura), a borda escura e o resto da franja vira lama
            px[x0 + x, y0 + f[2]] = c("265c42")
            px[x0 + x, y0 + f[3]] = c("193c3e")
            for y in f[4:]:
                px[x0 + x, y0 + y] = c("733e39")
    return im


def manchas(im, i, cor_base, cor, dens, salt, so_y=None, largura=1):
    """Grumos de 'largura' px 'cor' sobre os pixels 'cor_base' do bloco i (pela posicao, sempre
    iguais; o grumo nao passa da beira do bloco)."""
    x0, y0 = bloco(im, i)
    px = im.load()
    for y in range(T):
        if so_y and not (so_y[0] <= y < so_y[1]):
            continue
        for x in range(T):
            if hx(px[x0 + x, y0 + y]) != cor_base:
                continue
            if _h(x + 3 * i, y, salt) % dens == 0:
                for k in range(largura):
                    if x + k < T and hx(px[x0 + x + k, y0 + y]) == cor_base:
                        px[x0 + x + k, y0 + y] = c(cor)


def pinta(im, i, pontos, cor, so_sobre=None):
    x0, y0 = bloco(im, i)
    px = im.load()
    for x, y in pontos:
        if 0 <= x < T and 0 <= y < T:
            if so_sobre is None or hx(px[x0 + x, y0 + y]) in so_sobre:
                px[x0 + x, y0 + y] = c(cor)


def topo_do_bloco(im, i, x):
    """Primeira linha opaca da coluna x do bloco (16 = vazia)."""
    x0, y0 = bloco(im, i)
    for y in range(T):
        if im.getpixel((x0 + x, y0 + y))[3]:
            return y
    return T


def poca(im, i, xa, xb):
    """Poca rasa afundada no topo do bloco entre as colunas xa..xb: agua escura com brilho, a
    margem de musgo continua dos lados."""
    pts_borda, pts_agua, pts_luz = [], [], []
    for x in range(xa, xb + 1):
        t = topo_do_bloco(im, i, x)
        pts_agua += [(x, t + 1), (x, t + 2)]
        if x in (xa, xb):
            pts_borda += [(x, t + 1), (x, t + 2)]
        pts_borda.append((x, t + 3))
    pinta(im, i, pts_agua, "3a4466")
    pinta(im, i, [(x, topo_do_bloco(im, i, x) + 1) for x in range(xa + 2, xb - 1)], "5a6988")
    pts_luz = [(xa + 2, topo_do_bloco(im, i, xa + 2) + 1), (xb - 3, topo_do_bloco(im, i, xb - 3) + 2)]
    pinta(im, i, pts_luz, "8b9bb4")
    pinta(im, i, pts_borda, "3e2731")


def raiz(im, i, pontos):
    """Raiz clara (b86f50) com a barriga escura (3e2731) logo embaixo, so sobre a lama."""
    pinta(im, i, [(x, y + 1) for x, y in pontos], "3e2731", so_sobre={"733e39", "b86f50"})
    pinta(im, i, pontos, "b86f50" if True else "", so_sobre={"733e39", "3e2731"})


def brejo(src):
    im = recolore(src, MAPA_BREJO, rala=True, salt=5)
    # lama com grumos escuros e alguns brilhos de agua no interior e nos lados
    for i in (12, 13, 14, 15, 20, 21, 22, 23, 26, 27, 28, 29, 30, 11, 24, 1, 2, 3, 4, 5, 6, 7,
              8, 9, 10, 16, 17, 18, 19, 25, 31):
        manchas(im, i, "733e39", "3e2731", 17, 11, largura=2)
        manchas(im, i, "733e39", "265c42", 53, 31)  # musgo miudo na lama
    for i in (21, 22, 23, 20):
        manchas(im, i, "733e39", "5a6988", 211, 3)  # gotinha de agua presa na lama
    # musgo se espalhando na lama logo embaixo do topo
    for i in (4, 5, 6, 16, 17, 18, 19, 1, 2, 3, 25):
        manchas(im, i, "733e39", "265c42", 5, 23, so_y=(5, 10))
    # variacoes
    poca(im, 17, 4, 11)
    raiz(im, 21, [(1, 4), (2, 4), (3, 5), (4, 5), (5, 6), (6, 6), (7, 7), (8, 7), (9, 8),
                  (10, 9), (11, 9), (12, 10), (13, 11)])
    raiz(im, 23, [(14, 2), (13, 3), (12, 4), (11, 5), (10, 6), (9, 6), (8, 7), (7, 8), (6, 9),
                  (5, 10), (4, 11), (10, 7), (11, 8), (11, 9), (12, 10)])
    pinta(im, 22, [(6, 6), (7, 6), (8, 7), (5, 7), (6, 7), (7, 7)], "265c42")
    pinta(im, 22, [(6, 5), (8, 6)], "3e8948")
    pinta(im, 22, [(4, 8), (5, 8), (6, 8), (7, 8), (8, 8), (9, 8)], "3e2731")
    return im


def umida(src):
    im = recolore(src, MAPA_UMIDA, rala=False, salt=7)
    px = im.load()
    # grama um tom mais escuro abaixo da primeira linha clara
    for i in range(1, 38):
        x0, y0 = bloco(im, i)
        for x in range(T):
            f = coluna_de_grama(src, x0, y0, x)
            for k, y in enumerate(f):
                if k >= 2 and hx(px[x0 + x, y0 + y]) == "63c74d":
                    px[x0 + x, y0 + y] = c("3e8948")
    # manchas de umidade na terra
    for i in (12, 13, 14, 15, 20, 21, 22, 23, 26, 27, 28, 29, 30, 11, 24, 1, 2, 3, 4, 5, 6, 7,
              8, 9, 10, 16, 17, 18, 19, 25, 31):
        manchas(im, i, "b86f50", "733e39", 13, 29)
    poca(im, 17, 4, 11)
    # cogumelo do 19: o vermelho virou marrom no mapa
    return im


def confere(im, nome):
    assert im.size == (64, 160), (nome, im.size)
    for p in im.getdata():
        if p[3] not in (0, 255):
            raise SystemExit("%s: alfa fora de 0/255" % nome)
        if p[3] and p[:3] not in PAL:
            raise SystemExit("%s: cor fora da Endesga 32: %s" % (nome, hx(p)))
    src = Image.open(FONTE).convert("RGBA")
    for y in range(160):
        for x in range(64):
            if (src.getpixel((x, y))[3] > 0) != (im.getpixel((x, y))[3] > 0):
                raise SystemExit("%s: silhueta diferente do tileset de grama em %d,%d" % (nome, x, y))
    print("%-24s ok (64x160, paleta, alfa, mesma silhueta)" % nome)


def previa(ims, nome, z=6):
    """Lado a lado ampliado + um trecho de chao montado com o auto-tile basico."""
    w = sum(i.width for i in ims) + 8 * (len(ims) - 1)
    out = Image.new("RGBA", (w, 160), (139, 155, 180, 255))
    x = 0
    for i in ims:
        out.alpha_composite(i, (x, 0))
        x += i.width + 8
    out.resize((out.width * z, out.height * z), Image.NEAREST).save(os.path.join(OUT, nome))


def cena(ts, nome, z=4):
    """Chao de mentira: degrau, plataforma e poca, com os indices do auto-tile."""
    mapa = [
        "..........................",
        "..........................",
        "........789A..............",
        "..........................",
        "..................4556....",
        "45g5h56...........cddde...",
        "cddiddeE....45ff56cdjdde..",
        "cdddkdde4556cddddecddddeD.",
    ]
    idx = {"4": 4, "5": 5, "6": 6, "7": 8, "8": 9, "9": 9, "A": 10, "c": 12, "d": 13, "e": 14,
           "g": 17, "h": 19, "f": 16, "i": 21, "j": 23, "k": 22, "E": 7, "D": 25}
    out = Image.new("RGBA", (len(mapa[0]) * T, len(mapa) * T), (90, 105, 136, 255))
    for y, linha in enumerate(mapa):
        for x, ch in enumerate(linha):
            if ch in idx:
                i = idx[ch]
                b = ts.crop((bloco(ts, i)[0], bloco(ts, i)[1], bloco(ts, i)[0] + T, bloco(ts, i)[1] + T))
                out.alpha_composite(b, (x * T, y * T))
    out.resize((out.width * z, out.height * z), Image.NEAREST).save(os.path.join(OUT, nome))


def main():
    src = Image.open(FONTE).convert("RGBA")
    b = brejo(src)
    u = umida(src)
    confere(b, "tileset_brejo")
    confere(u, "tileset_grama_umida")
    previa([src, u, b], "revisao_19_tilesets.png")
    cena(u, "revisao_19_cena_umida.png")
    cena(b, "revisao_19_cena_brejo.png")
    if "--salvar" in sys.argv:
        b.save(os.path.join(ARTE, "tileset_brejo.png"))
        u.save(os.path.join(ARTE, "tileset_grama_umida.png"))
        print("gravados tileset_brejo.png e tileset_grama_umida.png")


if __name__ == "__main__":
    main()
