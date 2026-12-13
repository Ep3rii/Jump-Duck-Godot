"""Montagem das aves: tudo e desenhado num quadro GRANDE (sem cortar nada, nem o contorno que
cresce 1 px para fora) e depois recortado numa janela comum com MARGEM px vazios em volta da
uniao de todos os quadros. Cada grupo de pivo (corpo; bico no chao; bico na parede) e
centralizado na janela."""
from pixelkit.canvas import Canvas
from revisao_02_inimigos_partes.aguia import agu_mergulho, agu_parede, agu_presa, agu_voo
from revisao_02_inimigos_partes.ave import ESP_AGU, ESP_GAV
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


def aguia_tira():
    """Ordem final: voo 0-15, mergulho 16-31, presa 32-47, grito 48-63, parede 64-79,
    derrota 80-95 (corpo = voo/mergulho/grito/derrota, mesmo PIVO)."""
    e = esp_grande(ESP_AGU)
    voo = [agu_voo(i, e) for i in range(16)]
    merg = [agu_mergulho(i, e) for i in range(16)]
    grito = [gav_grito(i, e) for i in range(16)]
    derr = [ave_derrota(i, e) for i in range(16)]
    alvo = (GRANDE // 2, GRANDE // 2)
    presa = [agu_presa(i, e, alvo) for i in range(16)]
    parede = [agu_parede(i, e, alvo) for i in range(16)]
    qs, tam, pivos = monta_ave([("PIVO", voo + merg + grito + derr, e["piv"]),
                                ("PIVO_PRESA", presa, alvo), ("PIVO_PAREDE", parede, alvo)])
    corpo, presa_f, parede_f = qs[:64], qs[64:80], qs[80:96]
    ordem = corpo[0:16] + corpo[16:32] + presa_f + corpo[32:48] + parede_f + corpo[48:64]
    return ordem, tam, pivos
