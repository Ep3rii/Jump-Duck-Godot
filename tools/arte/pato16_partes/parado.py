"""Pato parado em 16: o parado aprovado acabado, olhando para a frente, com as pernas redesenhadas
em 16 (1 px cada, a de tras na sombra); respira, pisca e mexe a ponta da cauda."""
from itertools import product

from pato16_partes.acabamento import branco16
from pato16_partes.cores import BICO, BICO_CONT, BICO_ESC, CONT, PE, PE_ESC, VIZ4
from pato16_partes.grade import move, piscando, tapa_furos
from pato_partes.corrida import look_forward
from pato_partes.limpeza import idle_fixed

PERNAS_PARADO = ["..aaafaaeaa.....",   # perna de tras (sombra) em x=5, da frente em x=8
                 "....afaaea......",
                 "....affaeea.....",   # dois pes de 2 px com o dedo para a frente
                 "....aaaaaaa....."]
PRIMEIRA_LINHA_DAS_PERNAS = 12
SEQUENCIA_PARADO = "bbbbccbrrrrbbpbb"   # b base, c cauda, r respira, p pisca


def base_parado():
    """Pato parado acabado, com o mesmo olho unico (olhando para a frente) das outras animacoes
    e as pernas redesenhadas em 16 (1 px cada, a de tras na sombra)."""
    base = branco16(look_forward(idle_fixed()))
    cor = {"a": CONT, "e": PE, "f": PE_ESC}
    pernas = ((PRIMEIRA_LINHA_DAS_PERNAS + i, x, ch)
              for i, linha in enumerate(PERNAS_PARADO) for x, ch in enumerate(linha))
    for y, x, ch in pernas:
        if ch != ".":
            base.px[y][x] = cor[ch]
        elif y > PRIMEIRA_LINHA_DAS_PERNAS:
            base.px[y][x] = None
    return base


def _fecha_bico_por_baixo(resp):
    """O bico desceu junto com a cabeca: fecha o contorno dele por baixo."""
    for y, x, (dx, dy) in product(range(16), range(16), VIZ4):
        if resp.px[y][x] in (BICO, BICO_ESC) and 0 <= x + dx < 16 and 0 <= y + dy < 16 \
                and resp.px[y + dy][x + dx] is None:
            resp.px[y + dy][x + dx] = BICO_CONT


def parado():
    base = base_parado()
    resp = move(base, 7, 16, 0, 6, 0, 1)  # cabeca desce 1 px ao respirar
    _fecha_bico_por_baixo(resp)
    tapa_furos(resp)
    pisc = piscando(base)
    cauda = move(base, 0, 4, 6, 9, 0, -1)  # a ponta da cauda sobe 1 px
    for x in range(0, 4):  # a linha que a subida deixou vazia volta a ser o corpo
        if cauda.px[8][x] is None:
            cauda.px[8][x] = base.px[8][x]
    return [{"b": base, "r": resp, "p": pisc, "c": cauda}[c] for c in SEQUENCIA_PARADO]
