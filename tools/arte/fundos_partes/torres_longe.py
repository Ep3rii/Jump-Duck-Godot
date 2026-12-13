"""Torre do gaviao vista de fora, ao longe (tres distancias). A tabela TORRES e aberta: o
torre_rei acrescenta a torre_muito_longe nela e reaproveita torre()."""
from itertools import product

from pixelkit.canvas import Canvas
from fundos_partes.contorno import contorna
from fundos_partes.cores import E
from fundos_partes.grade import amplia

# medidas em pixels do jogo: largura, altura, meia largura do corpo, meia largura do parapeito,
# topo do parapeito, altura do parapeito, dente, vao, meia largura do telhado, faixa de sombra,
# janela (larg, alt), seteira (larg, alt), riscos de tijolo
TORRES = {
    "torre_longe": (18, 67, 5, 7, 11, 4, 2, 1, 4, 3, (2, 4), (1, 3), False),
    "torre_media": (28, 105, 8, 11, 17, 6, 4, 2, 7, 5, (2, 7), (2, 4), True),
    "torre_perto": (36, 135, 10, 14, 22, 8, 4, 2, 9, 6, (4, 8), (2, 5), True),
}
T_LUZ, T_SOMBRA, T_CONTORNO = E["c0cbdc"], E["8b9bb4"], E["5a6988"]
T_TELHA, T_TELHA_S, T_TELHA_C = E["b55088"], E["68386c"], E["3e2731"]


def torre(nome):
    """Torre vista de fora, desenhada direto em pixels do jogo (sem meio pixel): parapeito com
    dentes iguais separados por vaos iguais, bordas retas, contorno #5a6988 dos dois lados
    (diferente da faixa de sombra #8b9bb4), janela e seteiras retangulares."""
    m = TORRES[nome]
    W, H, bw, tw, p0, ph, dente, vao, rw, sw, (jw, jh), (sl, sa), riscos = m
    cv = Canvas(W, H)
    cx = W // 2
    th = 2 if W < 20 else 3  # altura dos dentes
    _telhado(cv, cx, p0 - th, rw)
    # corpo + parapeito + dentes (silhueta unica, contorno de 1 px)
    pedra = _pedra(m, cx, th)
    for x, y in pedra:
        lim = cx + (tw if y < p0 + ph else bw) - sw  # faixa de sombra a direita
        cv.px[y][x] = T_SOMBRA if x >= lim else T_LUZ
    for x in range(cx - bw, cx + bw):  # sombra do parapeito sobre o corpo
        cv.px[p0 + ph][x] = T_SOMBRA
    if riscos:
        _riscos(cv, m, cx)
    contorna(cv, pedra, T_CONTORNO, sem_baixo=True)
    _janela(cv, m, cx)
    _seteiras(cv, m, cx)
    return amplia(cv)


def _telhado(cv, cx, fim, rw):
    """Telhado: do pico (2 px, y=1) ate logo acima dos dentes (os vaos mostram o ceu)."""
    telhado = set()
    for y in range(1, fim):
        hw = 1 + int(round((rw - 1) * (y - 1) / float(max(1, fim - 2))))
        telhado.update((x, y) for x in range(cx - hw, cx + hw))
    for x, y in telhado:
        cv.px[y][x] = T_TELHA if x < cx else T_TELHA_S
    contorna(cv, telhado, T_TELHA_C)


def _pedra(m, cx, th):
    W, H, bw, tw, p0, ph, dente, vao = m[:8]
    pedra = set()
    pedra.update((x, y) for y in range(p0 + ph, H) for x in range(cx - bw, cx + bw))
    pedra.update((x, y) for y in range(p0, p0 + ph) for x in range(cx - tw, cx + tw))
    n = (2 * tw + vao) // (dente + vao)
    sobra = 2 * tw - (n * dente + (n - 1) * vao)
    x = cx - tw + sobra // 2
    for _ in range(n):
        pedra.update((xx, y) for xx in range(x, x + dente) for y in range(p0 - th, p0))
        x += dente + vao
    return pedra


def _riscos(cv, m, cx):
    """Riscos de tijolo na face clara."""
    W, H, bw, p0, ph, sw = m[0], m[1], m[2], m[4], m[5], m[9]
    larg = 3 if W < 36 else 4
    for bx, by in ((-6, 60), (1, 85), (-5, 111), (2, 134), (-2, 52)):
        yy = int(round(by * H / 150.0))
        x0 = min(cx + int(round(bx * W / 36.0)), cx + bw - sw - 1 - larg)
        if not p0 + ph + 2 <= yy < H - 2:
            continue
        # 1 px de folga antes da faixa de sombra: o risco nao a alarga (degrau)
        for xx in range(max(x0, cx - bw + 1), min(x0 + larg, cx + bw - sw - 1)):
            cv.px[yy][xx] = T_SOMBRA


def _janela(cv, m, cx):
    """Janela acesa (a Pata esta la) com moldura escura."""
    W, H, (jw, jh) = m[0], m[1], m[10]
    jy = int(round(43 * H / 150.0))
    for y, x in product(range(jy, jy + jh), range(cx - jw // 2, cx + jw // 2)):
        cv.px[y][x] = E["fee761"]
    if W <= 20:
        return
    for y, x in product(range(jy - 1, jy + jh + 1), (cx - jw // 2 - 1, cx + jw // 2)):
        cv.px[y][x] = T_CONTORNO
    for x in range(cx - jw // 2, cx + jw // 2):
        cv.px[jy - 1][x] = T_CONTORNO
        cv.px[jy + jh][x] = T_CONTORNO


def _seteiras(cv, m, cx):
    W, H, bw, sw, (sl, sa) = m[0], m[1], m[2], m[9], m[11]
    for i, yy in enumerate((70, 95, 120)):
        y0 = int(round(yy * H / 150.0))
        if y0 + sa >= H - 1:
            continue
        x0 = cx - sl // 2 + (int(round(4 * W / 36.0)) if i % 2 else -int(round(4 * W / 36.0)))
        # a seteira da direita para 1 px antes da faixa de sombra (nao come a divisa luz/sombra)
        x0 = min(x0, cx + bw - sw - sl - 1)
        for y, x in product(range(y0, y0 + sa), range(x0, x0 + sl)):
            cv.px[y][x] = E["3a4466"]
