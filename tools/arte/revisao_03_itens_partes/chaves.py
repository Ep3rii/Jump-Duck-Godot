"""Giro das chaves (comum de prata e a do Rei, com rubi) no eixo vertical, 16 quadros."""
import math

from revisao_03_itens_partes.cores import AMAR, BRANCO, CONT, OURO, OURO_C, PRATA, PRATA_C
from revisao_03_itens_partes.quadros import N, cruz
from torre_rei_partes.chave import CHAVE as CHAVE_REI
from torre_rei_partes.cores import RUBI
from torre_rei_partes.mascaras import borda_fora, mapa, pinta, relevo, vazio

CHAVE_COMUM = [          # 12 de largura (eixo no meio, u = 6), 14 de altura
    "...KKKKKK...",
    "..KKKKKKKK..",
    ".KKKK..KKKK.",
    ".KKK....KKK.",
    ".KKK....KKK.",
    ".KKKK..KKKK.",
    "..KKKKKKKK..",
    "...KKKKKK...",
    ".....KK.....",
    "....KKKK....",
    ".....KK.....",
    ".....KKKKK..",
    ".....KKK....",
    ".....KKKKK..",
]


def giro(linhas, f, frente, costas, detalhe=None, brilho_q=(), estrela_q=None):
    """Uma chave chata girando no eixo vertical, quadro f de 16 (angulo 360*f/16).
    De frente (cos > 0) o mapa aparece direito; de costas, espelhado e no tom 'costas'. A
    espessura (1 px) aparece do lado que esta indo para longe, entao f e 16-f nao sao iguais
    (a borda fica de lados opostos). Perto de 90 graus vira um perfil de 2 px."""
    base = mapa(linhas, 0, 0)
    ang = 2 * math.pi * f / N
    co, si = math.cos(ang), math.sin(ang)
    qd = vazio(16, 16)
    if abs(co) < 0.2:                           # perfil: a chapa de lado
        cel = _perfil(qd, base, si, frente)
    else:
        cel = _de_frente(qd, base, linhas, (co, si), (frente, costas))
        if detalhe:
            detalhe(qd, cel, co, f)
        if co > 0.85:
            _ponto_de_luz(qd, cel)
    face = set(cel)
    if f in brilho_q:
        _faixa_de_brilho(qd, face, f, brilho_q)
    if estrela_q is not None and f == estrela_q[0]:
        cruz(qd, estrela_q[1], estrela_q[2], 1, BRANCO, AMAR)
    return qd


def _perfil(qd, base, si, frente):
    cel = {}
    borda = {}
    ys = sorted({y for (_, y) in base})
    claro, escuro = (frente[0], frente[1]) if si > 0 else (frente[1], frente[2])
    for y in ys:
        cel[(7, y + 1)] = "K"
        borda[(8, y + 1)] = escuro
        qd[y + 1][7] = claro
    for y in ys:
        qd[y + 1][8] = escuro
    tudo = set(cel) | set(borda)
    pinta(qd, [p for p in borda_fora(tudo)], CONT)
    for (x, y) in cel:
        qd[y][x] = claro
    for (x, y), cc in borda.items():
        qd[y][x] = cc
    qd[ys[0] + 1][7] = frente[0]
    return cel


def _de_frente(qd, base, linhas, giro_cs, rampas):
    co, si = giro_cs
    frente, costas = rampas
    cel = _cel_girada(base, linhas, co)
    borda, dx = _espessura(cel, co, si)
    tudo = set(cel) | set(borda)
    pinta(qd, borda_fora(tudo), CONT)
    rampa = frente if co > 0 else costas
    if abs(co) < 0.6:                      # meio de lado: a face fica um tom abaixo
        rampa = (rampa[1], rampa[1], rampa[2])
    relevo(qd, set(cel), rampa, todo=tudo)
    for (x, y) in borda:                   # a espessura: clara a esquerda, escura a direita
        qd[y][x] = rampa[1] if dx < 0 else rampa[2]
    return cel


def _cel_girada(base, linhas, co):
    mw = len(linhas[0])
    u0 = mw / 2.0
    cel = {}
    for sx in range(16):
        u = u0 + (sx + 0.5 - 8.0) / co
        ui = int(math.floor(u))
        if not 0 <= ui < mw:
            continue
        cel.update(((sx, y + 1), base[(ui, y)]) for y in range(len(linhas)) if (ui, y) in base)
    return cel


def _espessura(cel, co, si):
    """Borda de 1 px do lado que gira para longe; devolve (borda, dx)."""
    borda = {}
    if abs(si) <= 0.3:
        return borda, 0
    dx = (-1 if si > 0 else 1) if co > 0 else (1 if si > 0 else -1)
    for (x, y) in list(cel):
        n = (x + dx, y)
        if n not in cel and 0 <= n[0] < 16:
            borda[n] = 1
    return borda, dx


def _ponto_de_luz(qd, cel):
    """Ponto de luz no alto/esquerda da argola."""
    topo = min(y for (_, y) in cel)
    xs = sorted(x for (x, y) in cel if y == topo + 1)
    if xs:
        qd[topo + 1][xs[0] + 1] = BRANCO


def _faixa_de_brilho(qd, face, f, brilho_q):
    """Faixa de brilho diagonal passando pela face."""
    pos = {brilho_q[0]: 9, brilho_q[-1]: 15}[f] if len(brilho_q) > 1 else 12
    for (x, y) in face:
        if pos <= x + y <= pos + 1:
            qd[y][x] = BRANCO


def chave():
    return [giro(CHAVE_COMUM, f, PRATA, PRATA_C, brilho_q=(1, 2), estrela_q=(2, 4, 3))
            for f in range(N)]


def _rubi(qd, cel, co, f):
    """Rubi da chave do Rei: so na frente, pulsando em 3 niveis com o seno do giro."""
    nivel = 1 + round(1.2 * math.sin(2 * math.pi * f / N))
    for (x, y), ch in cel.items():
        if ch not in "RES":
            continue
        if co > 0:
            i = {"E": 2, "R": 1, "S": 0}[ch] + nivel - 1
            qd[y][x] = RUBI[max(0, min(3, i))]
        else:
            qd[y][x] = OURO_C[1]


def chave_dourada():
    return [giro(CHAVE_REI, f, OURO, OURO_C, detalhe=_rubi, brilho_q=(1, 2), estrela_q=(1, 3, 2))
            for f in range(N)]
