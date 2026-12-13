"""Contorno por familia (28/11/2026).

Regra de homogeneidade da revisao de arte: TODA peca tem contorno externo de 1 px, e a cor do
contorno depende da FAMILIA da peca (conferido por tools/arte/verifica_arte.py)."""
from __future__ import annotations

from itertools import product

from pixelkit.paleta import rgba

CONTORNO_HEROI = "262b44"  # o pato (todas as tiras, inclusive morte e dano) e a Pata
CONTORNO = "3e2731"        # bichos, inimigos, chefes, itens, objetos, madeira e terra
CONTORNO_FOLHA = "193c3e"  # vegetacao de primeiro plano (copa, arbusto, cipo, junco, flor,
                           # topo da grama, quina das escadas)
CONTORNO_PEDRA = "181425"  # pedra da torre, trono, moldura de UI e logo
CONTORNOS = {"heroi": CONTORNO_HEROI, "bicho": CONTORNO, "folha": CONTORNO_FOLHA,
             "pedra": CONTORNO_PEDRA}
# O laranja do bico e dos pes do pato pode encostar na borda; o flash de dano fica so no miolo.

_V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
_V8 = _V4 + ((1, 1), (1, -1), (-1, 1), (-1, -1))


def contorna(img, cor=CONTORNO, quadro=None, modo="fora", diagonal=False, sem_baixo=False,
             so_externo=False):
    """Fecha a silhueta com um contorno de 1 px na cor 'cor' (use as constantes CONTORNO_*).

    img: um Canvas do pixelkit, uma PIL.Image RGBA ou uma grade (lista de linhas de pixels, cada
    pixel None/(r,g,b,a)). E alterada no lugar e tambem devolvida.
    quadro: (largura, altura) de cada quadro de uma tira; o contorno nunca atravessa de um quadro
    para o vizinho e a borda do quadro conta como vazio. None = a imagem inteira e um quadro so.
    modo: "fora"   = pinta o anel de pixels VAZIOS que encostam na silhueta (a peca cresce 1 px);
          "dentro" = repinta os pixels OPACOS da beirada da silhueta (o tamanho nao muda).
    diagonal: True usa 8 vizinhos (contorno mais grosso nas quinas); o padrao e 4 vizinhos, como
    as pecas boas (fazenda.py, torre_rei.py).
    sem_baixo: nao fecha a ultima linha opaca de baixo (a peca entra no chao / na agua).
    so_externo: so contorna o lado de FORA (buracos fechados dentro da silhueta ficam sem)."""
    cor = rgba(cor)
    largura, altura, ler, pinta = _acesso_aos_pixels(img, cor)
    fw, fh = quadro if quadro else (largura, altura)
    vizinhos = _V8 if diagonal else _V4
    # cada quadro so pinta dentro dele mesmo: da para tratar um de cada vez
    for qy, qx in product(range(0, altura, fh), range(0, largura, fw)):
        caixa = (qx, qy, min(qx + fw, largura), min(qy + fh, altura))
        for x, y in _pixels_do_contorno(ler, caixa, vizinhos, modo, sem_baixo, so_externo):
            pinta(x, y)
    return img


def _acesso_aos_pixels(img, cor):
    """(largura, altura, ler(x, y), pinta(x, y)) para Canvas, PIL.Image ou grade de linhas."""
    if hasattr(img, "px") and hasattr(img, "w"):
        return _acesso_canvas(img, cor)
    if hasattr(img, "getpixel") and hasattr(img, "size"):
        return _acesso_pil(img, cor)
    return _acesso_grade(img, cor)


def _acesso_canvas(img, cor):
    def ler(x, y):
        return img.px[y][x]

    def pinta(x, y):
        img.px[y][x] = cor
    return img.w, img.h, ler, pinta


def _acesso_pil(img, cor):
    dados = img.load()

    def ler(x, y):
        p = dados[x, y]
        return p if len(p) < 4 or p[3] > 0 else None

    def pinta(x, y):
        dados[x, y] = cor
    largura, altura = img.size
    return largura, altura, ler, pinta


def _acesso_grade(img, cor):
    def ler(x, y):
        p = img[y][x]
        return None if p is None or (len(p) > 3 and p[3] == 0) else p

    def pinta(x, y):
        img[y][x] = cor
    return (len(img[0]) if img else 0), len(img), ler, pinta


def _pixels_do_contorno(ler, caixa, vizinhos, modo, sem_baixo, so_externo) -> set:
    """Pixels a pintar dentro de um quadro (caixa = x0, y0, x1, y1 exclusivos)."""
    qx, qy, x1, y1 = caixa
    cheio = {(x, y) for y in range(qy, y1) for x in range(qx, x1) if ler(x, y) is not None}
    if not cheio:
        return set()
    fora = _vazio_ligado_a_borda(caixa, cheio) if so_externo else None
    fundo = max(y for _, y in cheio)

    def alvos_do_pixel(x, y):
        achados = []
        for dx, dy in vizinhos:
            n = (x + dx, y + dy)
            if n in cheio or (sem_baixo and dy == 1 and y == fundo):
                continue
            dentro_q = qx <= n[0] < x1 and qy <= n[1] < y1
            if fora is not None and dentro_q and n not in fora:
                continue
            if modo == "dentro":
                return [(x, y)]
            if dentro_q:
                achados.append(n)
        return achados

    alvo = set()
    for x, y in cheio:
        alvo.update(alvos_do_pixel(x, y))
    return alvo


def _vazio_ligado_a_borda(caixa, cheio: set) -> set:
    """Vazio ligado a borda do quadro (enchente em 4 vizinhos)."""
    qx, qy, x1, y1 = caixa
    fora, pilha = set(), []
    for x in range(qx, x1):
        pilha += [(x, qy), (x, y1 - 1)]
    for y in range(qy, y1):
        pilha += [(qx, y), (x1 - 1, y)]
    while pilha:
        p = pilha.pop()
        if p in fora or p in cheio or not (qx <= p[0] < x1 and qy <= p[1] < y1):
            continue
        fora.add(p)
        pilha += [(p[0] + dx, p[1] + dy) for dx, dy in _V4]
    return fora
