"""Telhas podres que o mergulho do Rei fura e as pecas de ferro do viveiro."""
from revisao_47_palafitas_partes.tinta import bloco, contorna, folha, ponto, tira

CONTORNO = "181425"
TELHA, TELHA_CLARA, TELHA_ESCURA = "be4a2f", "d77643", "a22633"
MADEIRA, MADEIRA_ESCURA = "b86f50", "733e39"
FERRO, FERRO_CLARO, FERRO_ESCURO = "3a4466", "5a6988", "262b44"
QUADROS = 16
# (x, y, largura, altura, para onde voa em x, tinta)
LASCAS = ((0, 1, 5, 5, -1, TELHA), (6, 1, 4, 5, 0, TELHA_CLARA), (11, 1, 5, 5, 1, TELHA),
          (0, 7, 7, 3, -1, TELHA_ESCURA), (8, 7, 8, 3, 1, TELHA_ESCURA),
          (1, 11, 6, 3, 0, MADEIRA), (9, 11, 6, 3, 1, MADEIRA_ESCURA))


def _inteiro():
    img = folha(16, 16)
    bloco(img, 0, 1, 15, 6, TELHA)
    bloco(img, 0, 1, 15, 1, TELHA_CLARA)
    bloco(img, 0, 7, 15, 10, TELHA_ESCURA)
    for x in (5, 10, 15):
        bloco(img, x, 2, x, 6, CONTORNO)
    for x in (2, 7, 12):
        bloco(img, x, 7, x, 10, CONTORNO)
    bloco(img, 0, 11, 15, 14, MADEIRA)
    bloco(img, 0, 14, 15, 14, MADEIRA_ESCURA)
    bloco(img, 0, 0, 15, 0, CONTORNO)
    bloco(img, 0, 15, 15, 15, CONTORNO)
    # buracos e lasca solta: da para ver que esta podre
    bloco(img, 6, 3, 8, 5, CONTORNO)
    bloco(img, 12, 8, 13, 9, MADEIRA)
    ponto(img, 3, 12, MADEIRA_ESCURA)
    return img


def _caindo(q):
    img = folha(16, 16)
    for i, (x, y, largura, altura, lado, tinta) in enumerate(LASCAS):
        queda = round(q * (0.95 - 0.03 * i))
        a, topo = x + lado * (q // 4), y + queda
        encolhe = q // 7
        if topo < 16 and encolhe < min(largura, altura):
            bloco(img, max(0, a), topo, min(15, max(0, a + largura - 1 - encolhe)), min(15, topo + altura - 1 - encolhe), tinta)
    return contorna(img, CONTORNO)


def telhado_fraco():
    ultimo = folha(16, 16)
    quadros = [_inteiro()] + [_caindo(q) for q in range(1, QUADROS - 1)] + [ultimo]
    return tira(quadros)


def viveiro_grade():
    """Emenda consigo: montante a esquerda, travessa embaixo e um arco leve; o resto e vazado."""
    img = folha(16, 16)
    bloco(img, 0, 0, 1, 15, FERRO)
    bloco(img, 0, 0, 0, 15, FERRO_ESCURO)
    bloco(img, 8, 0, 8, 15, FERRO_ESCURO)
    bloco(img, 0, 14, 15, 15, FERRO)
    bloco(img, 0, 15, 15, 15, FERRO_ESCURO)
    bloco(img, 0, 13, 2, 15, FERRO_CLARO)
    return img


def viveiro_teto():
    img = folha(16, 16)
    bloco(img, 0, 2, 15, 7, FERRO)
    bloco(img, 0, 2, 15, 2, FERRO_CLARO)
    bloco(img, 0, 1, 15, 1, FERRO_ESCURO)
    bloco(img, 0, 8, 15, 8, FERRO_ESCURO)
    for x in (3, 11):
        ponto(img, x, 5, FERRO_CLARO)
        bloco(img, x, 9, x, 15, FERRO)
    return img
