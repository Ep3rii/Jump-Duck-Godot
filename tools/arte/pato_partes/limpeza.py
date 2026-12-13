"""Limpeza do contorno na grade de 32: contorno solto sai, vaos entre os pes viram uma linha so
e os quadradinhos 2x2 de contorno se desfazem (o olho fica intacto)."""
from itertools import product

from pato_partes.corrida import LEG_TOP
from pato_partes.cores import FEET_COLORS, OUTLINE, VIZINHOS_4, WHITE_SET
from pato_partes.reconstrucao import parado_aprovado

PASSADAS = 20


def _tira_contorno_solto(cv, top):
    """Uma passada: contorno sem encostar em nenhum pixel colorido sai. Devolve se mudou algo."""
    mudou = False
    for y, x in product(range(top, 32), range(32)):
        if cv.px[y][x] != OUTLINE:
            continue
        nb = [cv.px[y + dy][x + dx] for dx, dy in VIZINHOS_4
              if 0 <= x + dx < 32 and 0 <= y + dy < 32]
        if not any(c is not None and c != OUTLINE for c in nb):
            cv.px[y][x] = None
            mudou = True
    return mudou


def _junta_vao(cv, y, x, aceita_vao):
    """Do pe em x ate o proximo pe da linha: se o vao (contorno/vazio) tem um tamanho aceito,
    vira a cor de cada pe com UMA linha de contorno no meio. Devolve onde a busca continua."""
    a = cv.px[y][x]
    j = x + 1
    while j < 32 and (cv.px[y][j] is None or cv.px[y][j] == OUTLINE):
        j += 1
    gap = j - x - 1
    if j < 32 and cv.px[y][j] in FEET_COLORS and aceita_vao(gap):
        b = cv.px[y][j]
        mid = x + 1 + gap // 2
        for k in range(x + 1, j):
            cv.px[y][k] = a if k < mid else (OUTLINE if k == mid else b)
    return j


def _junta_vaos_da_linha(cv, y, aceita_vao):
    x = 0
    while x < 32:
        if cv.px[y][x] in FEET_COLORS:
            x = _junta_vao(cv, y, x, aceita_vao)
        else:
            x += 1


def _vizinho_com_cor(cv, block, cores):
    """Primeiro pixel do bloco que encosta (fora do bloco) numa das cores: (x, y, cor) ou None."""
    for (bx, by), (dx, dy) in product(block, VIZINHOS_4):
        nx, ny = bx + dx, by + dy
        if (nx, ny) in block or not (0 <= nx < 32 and 0 <= ny < 32):
            continue
        if cv.px[ny][nx] in cores:
            return (bx, by, cv.px[ny][nx])
    return None


def _bloco_de_contorno(cv, x, y):
    block = [(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)]
    return block if all(cv.px[by][bx] == OUTLINE for bx, by in block) else None


def _troca_no_bloco(cv, x, y):
    """Troca de um pixel do quadradinho 2x2 de contorno em (x, y): pe primeiro, senao branco."""
    block = _bloco_de_contorno(cv, x, y)
    if block is None:
        return None
    ring = [cv.px[y + dy][x + dx] for dx in (-1, 0, 1, 2) for dy in (-1, 0, 1, 2)
            if (dx in (-1, 2) or dy in (-1, 2)) and 0 <= x + dx < 32 and 0 <= y + dy < 32]
    if all(c in WHITE_SET for c in ring):
        return None  # e o olho
    for cores in (FEET_COLORS, WHITE_SET):
        troca = _vizinho_com_cor(cv, block, cores)
        if troca:
            return troca
    return None


def _passada_nos_pes(cv):
    achou = False
    for y, x in product(range(LEG_TOP - 3, 31), range(31)):  # so na regiao dos pes (o olho fica intacto)
        troca = _troca_no_bloco(cv, x, y)
        if troca:
            cv.px[troca[1]][troca[0]] = troca[2]
            achou = True
    return achou


def thin_blocks(cv):
    """Desfaz quadradinhos 2x2 de contorno (fora o olho, que e cercado de branco): um pixel do
    bloco que encosta num pe vira a cor desse pe; senao, o que encosta no corpo vira branco."""
    for _ in range(PASSADAS):
        if not _passada_nos_pes(cv):
            break
    return cv


def _passada_na_area(cv, y0, y1, x0, x1):
    achou = False
    for y, x in product(range(y0, y1), range(x0, x1)):
        block = _bloco_de_contorno(cv, x, y)
        troca = _vizinho_com_cor(cv, block, WHITE_SET) if block else None
        if troca:
            cv.px[troca[1]][troca[0]] = troca[2]
            achou = True
    return achou


def thin_blocks_area(cv, y0, y1, x0, x1):
    """Como thin_blocks, mas so numa area (usado na asa, longe do olho)."""
    for _ in range(PASSADAS):
        if not _passada_na_area(cv, y0, y1, x0, x1):
            break
    return cv


def clean_feet_outline(cv):
    """Limpa o contorno na regiao dos pes:
    - contorno solto (sem encostar em nenhum pixel colorido) sai;
    - entre dois pes, qualquer sequencia de 2-3 pixels de contorno/vazio vira UMA linha de
      contorno (o resto e preenchido com a cor de cada pe), e os vaos de 4 px tambem (numa
      segunda passada);
    - os quadradinhos 2x2 de contorno se desfazem (thin_blocks)."""
    top = LEG_TOP - 2
    while _tira_contorno_solto(cv, top):
        pass
    for y in range(top, 32):
        _junta_vaos_da_linha(cv, y, lambda gap: 2 <= gap <= 3)
    for y in range(top, 32):
        _junta_vaos_da_linha(cv, y, lambda gap: gap == 4)
    return thin_blocks(cv)


def idle_fixed():
    """Pato parado aprovado com a mesma limpeza de contorno dos pes da corrida: a linha entre
    os dois pes (que ficou com 2 px ao ampliar) vira 1 px e sem quadradinhos de contorno."""
    return clean_feet_outline(parado_aprovado())
