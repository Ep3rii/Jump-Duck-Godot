"""Montagem das aves: tudo e desenhado num quadro GRANDE (sem cortar nada, nem o contorno que
cresce 1 px para fora) e depois recortado numa janela comum com MARGEM px vazios em volta da
uniao de todos os quadros. Cada grupo de pivo e centralizado na janela."""
from pixelkit.canvas import Canvas
from revisao_02_inimigos_partes.ave import ESP_GAV
from revisao_02_inimigos_partes.gaviaozinho import ave_derrota, gav_grito, gav_rasante, gav_voo
from revisao_02_inimigos_partes.grade import pixels

GRANDE = 80
MARGEM = 1


def esp_grande(esp):
    e = dict(esp)
    e["W"] = e["H"] = GRANDE
    e["piv"] = (GRANDE // 2, GRANDE // 2)
    return e


def _caixa(quadros):
    pontos = [(x, y) for q in quadros for y, x in pixels(q) if q.px[y][x] is not None]
    xs = [x for x, _ in pontos]
    ys = [y for _, y in pontos]
    return min(xs), min(ys), max(xs), max(ys)


def _recorta(q, W, H, ax, ay, anc):
    cv = Canvas(W, H)
    for y, x in pixels(cv):
        sx, sy = x - ax + anc[0], y - ay + anc[1]
        if 0 <= sx < q.w and 0 <= sy < q.h:
            cv.px[y][x] = q.px[sy][sx]
    return cv


def monta_ave(grupos):
    """grupos: lista de (nome_do_pivo, quadros no quadro grande, ancora no quadro grande).
    Devolve (quadros recortados na ordem, (W, H), {nome_do_pivo: pivo no quadro final})."""
    caixas = []
    for nome, qs, anc in grupos:
        x0, y0, x1, y1 = _caixa(qs)
        caixas.append((x0 - anc[0], y0 - anc[1], x1 - x0 + 1, y1 - y0 + 1))
    W = max(c[2] for c in caixas) + 2 * MARGEM
    H = max(c[3] for c in caixas) + 2 * MARGEM
    out, pivos = [], {}
    for (nome, qs, anc), (rx, ry, bw, bh) in zip(grupos, caixas):
        # ancora final: a caixa do grupo centralizada na janela
        ax = MARGEM + (W - 2 * MARGEM - bw) // 2 - rx
        ay = MARGEM + (H - 2 * MARGEM - bh) // 2 - ry
        pivos[nome] = (ax, ay)
        out += [_recorta(q, W, H, ax, ay, anc) for q in qs]
    return out, (W, H), pivos


def gaviaozinho_tira():
    e = esp_grande(ESP_GAV)
    qs = ([gav_voo(i, e) for i in range(16)] + [gav_rasante(i, e) for i in range(16)]
          + [gav_grito(i, e) for i in range(16)] + [ave_derrota(i, e) for i in range(16)])
    return monta_ave([("PIVO", qs, e["piv"])])
