"""Revisao de arte, lote 8: cutscenes e a Pata (1 px do arquivo = 1 px do jogo, Endesga 32).

Pecas (todas desenhadas direto em pixels do jogo, luz de cima/esquerda):
  pata.png            96 quadros 16x16 (contorno 262b44, o mesmo do pato):
                        0-15 parada, 16-31 andando, 32-47 feliz (pulinhos), 48-63 agarrada
                        (pendurada nas garras), 64-79 recebe (abraca o buque), 80-95 pulo alegre
  casal_final.png     16 quadros 36x16: o pato (quadros de pato_parado.png) e a Pata de bico
                        encostado, pes a 18 px, coracaozinho subindo
  sombra_gaviao.png   16 quadros 48x8: sombra do gaviao no chao (193c3e em pontilhado)
  exclamacao.png      16 quadros 16x16: '!' de susto (estalo, tremida e some), contorno 3e2731
  coracao_grande.png  16 quadros 32x32: o coracao do encontro crescendo (16 tamanhos)
  flor_unica.png      16 quadros 16x16: a flor que o pato da (caule 193c3e, flor 3e2731)
  buque_pequeno.png   16 quadros 16x16: 3 flores embrulhadas
  fundo/ceu_poente.png        6 colunas de 1 px x 216: o ceu de cada degrau de luz (0 = tarde,
                              5 = noite), faixas da paleta com transicao em linhas alternadas
  fundo/montanhas_poente.png, fundo/nuvem_grande_poente.png, fundo/nuvem_media_poente.png,
  fundo/topo_torre_poente.png, ninho_poente.png
                      a camada original repintada em 6 degraus de luz, empilhados na vertical
                      (linha k = degrau k). As cores de cada degrau saem de tabelas da paleta (nada
                      de multiplicar cor no jogo). Sao geradas a partir dos PNG atuais de cada
                      camada: se o lote dos fundos refizer montanhas/nuvens/tileset_pedra, rode
                      este script de novo.
  pata_poente, casal_final_poente, pato_parado_poente, pato_correndo_poente, pato_entrega_poente,
  flor_unica_poente, buque_pequeno_poente, buque_grande_poente
                      os personagens com a luz do poente: a tira inteira repintada nos 6 degraus
                      (empilhados), pela tabela LUZ_PERSONAGEM (so cores da paleta; os contornos
                      nao mudam). As do pato e do buque_grande saem dos PNG atuais (lote 1 e
                      fazenda.py): se forem refeitas, rode este script de novo.
O buque_grande (fazenda.py) ja tem 16 desenhos distintos e nao e regravado aqui.

Uso: python tools/arte/revisao_08_cutscene.py [--salvar]
  previa: tools/arte/saida/revisao_08.png, revisao_08_poente.png, revisao_08_cena_poente.png
          (a cena final em cada degrau) e revisao_08_<peca>.gif
  --salvar: grava os PNG 1:1 (PIL) em assets/sprites/arte/"""
import math
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fazenda as FZ  # noqa: E402
from pixelkit.paleta import ENDESGA32  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)
N = 16
PAL = set(ENDESGA32)


def c(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))

# ---------------------------------------------------------------- cores
CONT_H = c("262b44")    # contorno do heroi (pato e Pata)
CONT = c("3e2731")      # bichos, itens e objetos
CONT_F = c("193c3e")    # vegetacao
BRANCO, SOMBRA, SOMBRA2 = c("ffffff"), c("c0cbdc"), c("8b9bb4")
OLHO = c("181425")
BICO, BICO_E, BICO_C = c("feae34"), c("f77622"), c("be4a2f")
PE, PE_E = c("feae34"), c("f77622")
LACO_L, LACO, LACO_E = c("f6757a"), c("e43b44"), c("a22633")
BOCHECHA = c("f6757a")
VERM_L, VERM, VERM_E = c("f6757a"), c("e43b44"), c("a22633")
AMAR_L, AMAR, LARANJA = c("fee761"), c("feae34"), c("f77622")
VERDE_L, VERDE, VERDE_E = c("63c74d"), c("3e8948"), c("265c42")


# ---------------------------------------------------------------- grade e camadas
def vazio(w, h):
    return [[None] * w for _ in range(h)]


def pinta(g, celulas, contorno=None, modo="sobre"):
    """celulas: {(x, y): cor}. contorno: cor do anel de 1 px (4 vizinhos) em volta da camada.
    modo 'sobre' pinta o anel por cima do que houver (separa a camada da de tras); 'vazio' so
    pinta o anel onde nao ha nada (pernas que saem do corpo)."""
    h, w = len(g), len(g[0])
    if contorno is not None:
        for (x, y) in celulas:
            for dx, dy in V4:
                p = (x + dx, y + dy)
                if p in celulas or not (0 <= p[0] < w and 0 <= p[1] < h):
                    continue
                if modo == "vazio" and g[p[1]][p[0]] is not None:
                    continue
                g[p[1]][p[0]] = contorno
    for (x, y), cor in celulas.items():
        if 0 <= x < w and 0 <= y < h:
            g[y][x] = cor


def mapa(linhas, cores, ox=0, oy=0):
    """Desenho em caracteres -> {(x, y): cor} (os caracteres fora de 'cores' sao vazio)."""
    out = {}
    for y, s in enumerate(linhas):
        for x, ch in enumerate(s):
            if ch in cores:
                out[(ox + x, oy + y)] = cores[ch]
    return out


def espelha(g):
    return [list(reversed(r)) for r in g]


def copia(g):
    return [list(r) for r in g]


def chave(g):
    return tuple(tuple(r) for r in g)


def distintos(qs):
    return len({chave(q) for q in qs})


def tapa_furos(g, maximo=3):
    """Vazio cercado (nao ligado a borda) de ate 'maximo' px leva a cor mais comum dos vizinhos
    (vaos maiores ficam vazios: sao desenho, nao furo)."""
    h, w = len(g), len(g[0])
    visto = set()
    for y0 in range(h):
        for x0 in range(w):
            if g[y0][x0] is not None or (x0, y0) in visto:
                continue
            comp, pilha, borda = [], [(x0, y0)], False
            visto.add((x0, y0))
            while pilha:
                x, y = pilha.pop()
                comp.append((x, y))
                if x in (0, w - 1) or y in (0, h - 1):
                    borda = True
                for dx, dy in V4:
                    n = (x + dx, y + dy)
                    if 0 <= n[0] < w and 0 <= n[1] < h and n not in visto and g[n[1]][n[0]] is None:
                        visto.add(n)
                        pilha.append(n)
            if borda or len(comp) > maximo:
                continue
            for x, y in comp:
                viz = [g[y + dy][x + dx] for dx, dy in V4 if 0 <= x + dx < w and 0 <= y + dy < h]
                viz = [v for v in viz if v is not None]
                g[y][x] = max(set(viz), key=viz.count) if viz else CONT_H


# ================================================================ A PATA
# Partes da Pata olhando para a DIREITA, na mesma grade do pato parado (pato16.py): cabeca em
# x 8..11 (topo do contorno na linha 0), corpo x 1..10 nas linhas 7..11, pes na linha 14 e o
# contorno dos pes na 15. Cada parte e uma camada com o proprio contorno 262b44.
LACOS = {  # laco tipo gravata-borboleta atras da cabeca (5x3); L luz, A aba, N no
    0: ["LA.AA", ".ANA.", "AA.AA"],
    1: ["LA...", ".ANAA", "AA.A."],   # aba da direita levantada pelo vento
    2: ["L..AA", "AANA.", ".A.AA"],   # aba da esquerda levantada
    3: [".A.AA", "LANA.", "AA..A"],   # abas para baixo (pulo / susto)
}
# fitas do laco, penduradas do no (x relativo ao no): uma lista de (dx, dy) por pose
FITAS = {
    0: [(0, 1), (-1, 2)],     # caida para tras
    1: [(0, 1), (0, 2)],      # reta
    2: [(1, 1), (1, 2)],      # para a frente
    3: [(-1, 1), (-2, 1)],    # esvoacando para tras (vento / corrida)
    4: [(-1, 1), (-1, 2)],    # meio caminho
    None: [],
}
COR_LACO = {"L": LACO_L, "A": LACO, "N": LACO_E}


def _corpo(body_dy, cauda, peito=0):
    """Corpo branco (com a barriga em c0cbdc) e a cauda; cauda: 0 normal, 1 ponta erguida,
    2 ponta mais erguida (abanando), -1 abaixada."""
    cel = {}
    y0 = 7 + body_dy
    for y in range(y0, y0 + 4):
        for x in range(1, 11 + (peito if y < y0 + 2 else 0)):
            cel[(x, y)] = BRANCO
    for x in range(2, 11):
        cel[(x, y0 + 4)] = SOMBRA if 4 <= x <= 8 else BRANCO
    cel[(10, y0)] = SOMBRA  # sombra do pescoco no peito
    if cauda == 1:
        cel[(1, y0 - 1)] = BRANCO
    elif cauda == 2:
        cel[(1, y0 - 1)] = BRANCO
        cel[(1, y0 - 2)] = BRANCO
        del cel[(1, y0 + 3)]
    elif cauda == -1:  # ponta abaixada: a quina de cima fica redonda
        del cel[(1, y0)]
    elif cauda == 3:  # cauda para o lado da frente (abanando para o outro lado)
        cel[(2, y0 - 1)] = BRANCO
    return cel


def _cabeca(hx, hy):
    """Cabeca 4x5 + pescoco; (hx, hy) = canto de cima/esquerda do miolo (padrao 8, 1)."""
    cel = {}
    for y in range(hy, hy + 5):
        for x in range(hx, hx + 4):
            cel[(x, y)] = BRANCO
    for x in range(hx - 1, hx + 3):
        cel[(x, hy + 5)] = BRANCO
    cel[(hx + 2, hy + 5)] = SOMBRA
    return cel


def _bico(g, hx, hy, aberto=False, cont=None):
    """Bico 3x2 laranja na frente da cabeca (linha de cima clara), contorno be4a2f por fora.
    aberto: o de baixo desce 1 px (grito / quack)."""
    x0, y = hx + 4, hy + 3
    cel = {}
    for x in range(x0, x0 + 3):
        cel[(x, y)] = BICO
        cel[(x, y + 1 + (1 if aberto else 0))] = BICO_E
    if aberto:
        cel[(x0, y + 1)] = BICO_E  # canto da boca
    h, w = len(g), len(g[0])
    borda = cont or BICO_C
    for (x, yy) in cel:
        for dx, dy in V4:
            p = (x + dx, yy + dy)
            if p in cel or not (0 <= p[0] < w and 0 <= p[1] < h):
                continue
            if g[p[1]][p[0]] is None or (aberto and p == (x0 + 1, y + 1)) or (aberto and p == (x0 + 2, y + 1)):
                g[p[1]][p[0]] = borda
    for (x, yy), cor in cel.items():
        if 0 <= x < w and 0 <= yy < h:
            g[yy][x] = cor


def _olho(g, hx, hy, tipo):
    """Olho no lugar do olho do pato (2 px atras da frente da cabeca), cilio e bochecha."""
    ex, ey = hx + 2, hy + 2
    if tipo == "aberto":
        g[ey][ex] = OLHO
        g[ey - 1][ex + 1] = OLHO          # cilio
    elif tipo == "meio":                  # piscando: palpebra c0cbdc e o cilio desce
        g[ey][ex] = SOMBRA
        g[ey][ex + 1] = OLHO
    elif tipo == "fechado":               # olho fechado tranquilo: tracinho
        g[ey][ex - 1] = OLHO
        g[ey][ex] = OLHO
    elif tipo == "feliz":                 # ^ de feliz
        g[ey][ex - 1] = OLHO
        g[ey - 1][ex] = OLHO
        g[ey][ex + 1] = OLHO
    elif tipo == "susto":                 # olho arregalado: miolo e cilio levantado
        g[ey][ex] = OLHO
        g[ey - 1][ex] = OLHO
        g[ey - 2][ex + 1] = OLHO if ey - 2 > hy - 1 else g[ey - 2][ex + 1]
    elif tipo == "aperta":                # esforco / choro: > fechado
        g[ey - 1][ex - 1] = OLHO
        g[ey][ex] = OLHO
        g[ey + 1][ex - 1] = OLHO
    if tipo != "susto":
        g[ey + 2][ex] = BOCHECHA


# asas (camada por cima do corpo, contorno proprio). Origem = canto de cima/esquerda do corpo
# (x 1, linha 7 + body_dy). 'w' branco, 's' sombra, 'l' luz (c0cbdc fica so na barriga).
ASAS = {
    "dobrada": ["..wwww.", ".swwwww", "..sssw."],                       # encostada no flanco
    "meia": [".wwww..", "wwwww..", ".ss...."],                          # descolando
    "aberta": ["wwwww...", ".swww...", "..s....."],                     # para tras, reta
    "alta": ["ww......", "www.....", ".wwww...", "..swww.."],           # erguida (oy -3)
    "muito": ["w.......", "ww......", "www.....", ".wwww..."],          # bem alta (oy -4)
    "baixa": ["..wwww.", ".swwwww", "..sss.."],                        # baixando (oy +1)
    "frente": ["...wwwwww", "....ssss."],                             # estendida a frente (oy +1)
    "frente2": ["....wwwwwww", ".....sssss."],                        # mais a frente, alem do peito
    "abraco": ["....wwwwwww", ".....ssswww", "........ww."],          # a ponta curva (segura o buque)
    "abraco2": [".....wwwwww", "......sswww", ".........w."],         # apertando
}
ASA_OY = {"alta": -3, "muito": -4, "meia": -1, "aberta": -1, "baixa": 1, "frente": 1, "frente2": 1,
          "abraco": 1, "abraco2": 1}
COR_ASA = {"w": BRANCO, "s": SOMBRA}


def _perna(cel, hx, hip_y, dx, foot_y, cor, pe_frente=True, ponta=False):
    """Perna de 1 px do quadril ate o pe; pe de 2 px com o dedo para a frente. ponta: o pe
    esticado para baixo (pendurada): so 1 px a mais embaixo."""
    x = hx
    n = max(1, foot_y - hip_y)
    for i in range(foot_y - hip_y + 1):
        xx = hx + round(dx * i / n)
        cel[(xx, hip_y + i)] = cor
        x = xx
    if ponta:
        cel[(x, foot_y + 1)] = cor
    elif pe_frente:
        cel[(x + 1, foot_y)] = cor
    else:
        cel[(x - 1, foot_y)] = cor


def pata(body_dy=0, head_dy=0, head_dx=0, cauda=0, olho="aberto", aberto=False, laco=0, fita=0,
         asa=None, asa_dx=0, pernas=None, peito=0, sem_bochecha=False, pato=False, largura=16):
    """Um quadro 16x16 da Pata (olhando para a direita).
    pernas: lista de (hx, hip_y, dx, foot_y, cor, ponta) ou None (parada).
    largura: grade mais larga a direita (o casal, com a cabeca inclinada alem do quadro de 16)."""
    g = vazio(largura, 16)
    hx, hy = 8 + head_dx, 1 + body_dy + head_dy
    # pernas (atras do corpo; o contorno delas so pinta onde esta vazio)
    if pernas is None:
        pernas = [(5, 12 + body_dy, 0, 14, PE_E, False), (8, 12 + body_dy, 0, 14, PE, False)]
    cel_p = {}
    for (px_, hip, dx, fy, cor, ponta) in pernas:
        _perna(cel_p, px_, hip, dx, fy, cor, ponta=ponta)
    # laco e fitas (atras da cabeca)
    if not pato:  # o pato (casal_final) e a mesma ave sem laco e sem cilio
        lc = mapa(LACOS[laco], COR_LACO, hx - 6, hy)
        nx, ny = hx - 4, hy + 1
        for dx, dy in FITAS[fita]:
            lc[(nx + dx, ny + dy)] = LACO_E if dy == 2 else LACO
        pinta(g, lc, None)  # o laco nao tem contorno proprio (como na Pata original): encosta na cabeca
    corpo = _corpo(body_dy, cauda, peito)
    corpo.update(_cabeca(hx, hy))
    pinta(g, corpo, CONT_H)
    pinta(g, cel_p, CONT_H, modo="vazio")
    if asa is not None:
        oy = 7 + body_dy + ASA_OY.get(asa, 0)
        pinta(g, mapa(ASAS[asa], COR_ASA, 1 + asa_dx, oy), CONT_H)
    _bico(g, hx, hy, aberto)
    _olho(g, hx, hy, olho)
    if pato and olho == "aberto":
        g[hy + 1][hx + 3] = BRANCO  # sem cilio
    if sem_bochecha:
        for y in range(16):
            for x in range(largura):
                if g[y][x] == BOCHECHA and x >= hx:
                    g[y][x] = BRANCO
    tapa_furos(g)
    return g


def pernas_passo(fase, body_dy=0):
    """Ciclo de andar em 16 passos (gingado curto): cada pe vai e volta 2 px e sobe 1 px na volta.
    Devolve as duas pernas (a de tras primeiro)."""
    out = []
    for i, (hx, cor) in enumerate(((5, PE_E), (8, PE))):
        f = (fase + i * 0.5) % 1.0
        # para a frente devagar no chao (0..0.6), volta rapido no ar (0.6..1)
        if f < 0.6:
            dx = round(-1 + 2.4 * (f / 0.6) - 0.2)
            lift = 0
        else:
            dx = round(1.2 - 2.4 * ((f - 0.6) / 0.4))
            lift = 1 if 0.68 < f < 0.95 else 0
        out.append((hx, 12 + body_dy, dx, 14 - lift, cor, False))
    return out


def parada():
    """16 quadros: respiracao de 1 px (a cabeca desce e o peito estufa), a cauda abana, as fitas
    do laco balancam ao vento e uma piscada."""
    q = []
    for i in range(N):
        resp = 1 if 5 <= i <= 10 else 0
        cauda = [0, 0, 1, 1, 2, 1, 0, 0, 0, 0, -1, -1, 0, 0, 3, 1][i]
        fita = [0, 1, 4, 4, 3, 4, 0, 1, 1, 2, 2, 1, 1, 0, 4, 1][i]
        laco = [0, 0, 0, 1, 1, 0, 0, 0, 2, 2, 0, 0, 0, 0, 1, 0][i]
        olho = {12: "meio", 13: "fechado"}.get(i, "aberto")
        q.append(pata(head_dy=resp, cauda=cauda, fita=fita, laco=laco, olho=olho,
                      peito=1 if resp and i in (6, 7, 8, 9) else 0))
    return q


def andando():
    q = []
    for i in range(N):
        f = i / N
        bob = 1 if (i % 8) in (2, 3, 4) else 0  # o corpo desce no apoio de cada pe
        nod = 1 if (i % 8) in (3, 4, 5) else 0  # e a cabeca vem atras (gingado)
        cauda = [1, 1, 0, -1, -1, 0, 1, 1, 3, 3, 0, -1, -1, 0, 3, 3][i]
        fita = [3, 4, 0, 1, 2, 0, 4, 3, 3, 4, 0, 1, 2, 1, 4, 3][i]
        q.append(pata(body_dy=bob, head_dy=nod - bob if nod >= bob else 0, cauda=cauda, fita=fita,
                      laco=[0, 1, 1, 0, 0, 2, 2, 0][i % 8], pernas=pernas_passo(f, bob),
                      olho="meio" if i == 11 else "aberto"))
    return q


# feliz: pulinhos no lugar (o jogo sobe o quadro pela tabela SALTO_FELIZ), asas batendo
FELIZ = [  # (body_dy, asa, pernas, olho, laco, fita)
    (1, "dobrada", "agacha", "feliz", 0, 0),
    (1, "baixa", "agacha", "feliz", 3, 1),
    (0, "meia", "estica", "feliz", 3, 1),
    (0, "aberta", "estica", "feliz", 2, 2),
    (0, "alta", "recolhe", "feliz", 2, None),
    (0, "muito", "recolhe", "aberto", 1, None),
    (0, "alta", "recolhe", "aberto", 1, None),
    (0, "aberta", "estica", "aberto", 0, 3),
    (0, "meia", "estica", "feliz", 0, 4),
    (1, "baixa", "agacha", "feliz", 3, 0),
    (1, "dobrada", "agacha2", "feliz", 3, 1),
    (0, "meia", "estica2", "feliz", 3, 2),
    (0, "alta", "recolhe2", "feliz", 2, None),
    (0, "muito", "recolhe2", "feliz", 1, None),
    (0, "aberta", "estica2", "aberto", 0, 3),
    (0, "baixa", "estica", "meio", 0, 4),
]
SALTO_FELIZ = [0, 0, 1, 2, 4, 5, 4, 2, 1, 0, 0, 1, 3, 4, 2, 0]  # px para cima, por quadro


def _pernas_pose(nome, body_dy):
    hip = 12 + body_dy
    if nome == "agacha":
        return [(5, hip, 0, 14, PE_E, False), (8, hip, 0, 14, PE, False)]
    if nome == "agacha2":
        return [(5, hip, -1, 14, PE_E, False), (8, hip, 0, 14, PE, False)]
    if nome == "estica":   # pes esticados para baixo (saindo do chao)
        return [(5, hip, -1, 13, PE_E, True), (8, hip, 0, 13, PE, True)]
    if nome == "estica2":
        return [(5, hip, 0, 13, PE_E, True), (8, hip, 1, 13, PE, True)]
    if nome == "recolhe":  # pes encolhidos embaixo da barriga
        return [(5, hip, 0, 13, PE_E, False), (8, hip, 0, 13, PE, False)]
    if nome == "recolhe2":
        return [(5, hip, -1, 13, PE_E, False), (8, hip, 1, 13, PE, False)]
    if nome == "chao":
        return None
    raise KeyError(nome)


def feliz():
    q = []
    for bdy, asa, pern, olho, laco, fita in FELIZ:
        q.append(pata(body_dy=bdy, asa=asa, pernas=_pernas_pose(pern, bdy), olho=olho, laco=laco,
                      fita=fita, cauda=1 if bdy == 0 else 2))
    return q


def agarrada():
    """Pendurada pelas costas: pes balancando (chutando um de cada vez), asas se debatendo,
    bico aberto gritando e o olho apertado; o corpo balanca 1 px como um pendulo."""
    asas = ["alta", "muito", "alta", "aberta", "meia", "baixa", "meia", "aberta"]
    q = []
    for i in range(N):
        kick = [(0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0), (1, 1)][i % 8]
        balanca = [0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0][i]
        pern = [(5, 12, kick[0], 13, PE_E, True), (8, 12, kick[1], 13, PE, True)]
        olho = "aperta" if i % 4 in (0, 1) else "susto"
        q.append(pata(head_dy=balanca, asa=asas[i % 8], asa_dx=0, pernas=pern, olho=olho,
                      aberto=(i % 4) in (0, 1, 2), laco=3 if i % 2 else 1, fita=[3, 4, 2, 1][i % 4],
                      cauda=[-1, 0, 1, 2][i // 4], sem_bochecha=True))
    return q


def recebe():
    """Estende as asas para a frente e abraca o buque (que o jogo desenha na frente dela); os 8
    ultimos quadros sao o abraco balancando (o jogo repete 8..15 enquanto ela segura)."""
    seq = [  # (asa, olho, head_dx, head_dy, body_dy, cauda, fita)
        ("dobrada", "aberto", 0, 0, 0, 0, 0),
        ("meia", "susto", 0, 0, 0, 1, 1),
        ("frente", "susto", 0, 0, 0, 1, 2),
        ("frente2", "aberto", 1, 0, 0, 2, 2),
        ("frente2", "feliz", 1, 0, 0, 2, 1),
        ("abraco", "feliz", 0, 0, 0, 1, 0),
        ("abraco2", "feliz", 0, 1, 0, 1, 0),
        ("abraco2", "fechado", 0, 1, 1, 0, 0),
        ("abraco2", "fechado", 0, 1, 0, 0, 4),
        ("abraco2", "fechado", -1, 1, 0, 1, 3),
        ("abraco", "fechado", -1, 1, 0, 2, 4),
        ("abraco", "feliz", -1, 0, 0, 1, 0),
        ("abraco", "feliz", 0, 0, 0, 0, 1),
        ("abraco2", "feliz", 0, 0, 0, -1, 2),
        ("abraco2", "fechado", 0, 1, 0, -1, 1),
        ("abraco2", "fechado", -1, 1, 1, 0, 0),
    ]
    q = []
    for asa, olho, hdx, hdy, bdy, cauda, fita in seq:
        q.append(pata(asa=asa, olho=olho, head_dx=hdx, head_dy=hdy, body_dy=bdy, cauda=cauda,
                      fita=fita, laco=1 if fita in (3, 4) else 0,
                      pernas=None if bdy == 0 else _pernas_pose("agacha", bdy)))
    return q


# pulo alegre: agacha, sobe esticada, encolhe no alto com as asas para cima, desce abrindo as
# asas e amortece. O jogo sobe o quadro pela tabela SALTO_PULO.
PULO = [  # (body_dy, head_dy, asa, pernas, olho, laco, fita, aberto)
    (0, 0, None, "chao", "aberto", 0, 0, False),
    (1, 0, "dobrada", "agacha", "aberto", 0, 1, False),
    (2, 0, "baixa", "agacha", "fechado", 3, 1, False),
    (1, 0, "baixa", "agacha2", "fechado", 3, 0, False),
    (0, 0, "aberta", "estica", "feliz", 2, 2, True),
    (0, 0, "alta", "estica2", "feliz", 2, None, True),
    (0, 0, "muito", "recolhe", "feliz", 1, None, True),
    (0, 0, "muito", "recolhe2", "feliz", 1, None, False),
    (0, 0, "alta", "recolhe2", "feliz", 1, None, False),
    (0, 1, "alta", "recolhe", "aberto", 0, 3, False),
    (0, 1, "aberta", "estica", "aberto", 0, 3, False),
    (0, 0, "meia", "estica2", "aberto", 0, 4, False),
    (0, 0, "baixa", "estica", "aberto", 3, 1, False),
    (2, 0, "dobrada", "agacha", "fechado", 3, 1, False),
    (1, 0, "dobrada", "agacha2", "feliz", 3, 0, False),
    (0, 1, None, "chao", "feliz", 0, 0, False),
]
SALTO_PULO = [0, 0, 0, 0, 2, 5, 8, 10, 10, 9, 7, 4, 1, 0, 0, 0]


def pulo_alegre():
    q = []
    for bdy, hdy, asa, pern, olho, laco, fita, aberto in PULO:
        q.append(pata(body_dy=bdy if bdy < 2 else 1, head_dy=hdy + (1 if bdy == 2 else 0),
                      asa=asa, pernas=_pernas_pose(pern, min(bdy, 1)), olho=olho, laco=laco,
                      fita=fita, aberto=aberto, cauda=2 if bdy == 0 and asa else (1 if bdy else 0)))
    return q


def pata_tira():
    return parada() + andando() + feliz() + agarrada() + recebe() + pulo_alegre()


# ================================================================ CASAL FINAL (36x16)
# O pato do jogador (esquerda, olhando para a direita) e a Pata (direita, espelhada) de bico
# encostado; um coracaozinho nasce entre os bicos, sobe e estoura. Laco suave de 16 quadros.
# O pato NAO e redesenhado: cada quadro sai do quadro de mesmo numero de pato_parado.png (lote 1),
# com a cabeca 1 px inclinada para a frente e o olho trocado. Os pes ficam a 18 px um do outro
# (pato em x = 8, Pata em x = 26), a mesma distancia de DUCK_STOP_X e PATA_STOP_X no jogo, e o
# contorno be4a2f na ponta dos dois bicos e um so (x = 16).
CASAL_W = 36
PATA_W = 18   # a Pata vem numa grade de 18 px (a cabeca inclinada passa do quadro de 16)
PATA_OX = 16  # e entra espelhada em x = 16: a coluna c dela cai em 33 - c (pes, coluna 7, em 26)
CORACAO_MINI = {  # coracaozinho sem contorno (cabe entre as duas cabecas)
    "ponto": ["l"],
    "mini": ["l.r", ".e."],
    "peq": ["lr.rr", "rrrrr", ".rre.", "..e.."],
    "estoura": ["l...r", "..e..", "r...l"],
    "fim": [".l.", "...", "r.."],
}
COR_CORACAO = {"l": VERM_L, "r": VERM, "e": VERM_E}
CASAL_SEQ = [  # (coracao, x, y, olho pato, olho pata, cauda, fita)
    (None, 0, 0, "fechado", "fechado", 1, 0),
    ("ponto", 16, 5, "fechado", "fechado", 2, 1),
    ("mini", 15, 4, "feliz", "fechado", 1, 2),
    ("mini", 15, 3, "feliz", "feliz", 0, 2),
    ("peq", 14, 3, "feliz", "feliz", 0, 1),
    ("peq", 14, 2, "feliz", "feliz", -1, 0),
    ("peq", 15, 1, "fechado", "feliz", -1, 0),
    ("peq", 15, 0, "fechado", "fechado", 0, 4),
    ("estoura", 14, 0, "fechado", "fechado", 1, 3),
    ("fim", 15, 0, "fechado", "fechado", 2, 4),
    (None, 0, 0, "fechado", "meio", 1, 0),
    (None, 0, 0, "meio", "aberto", 0, 1),
    (None, 0, 0, "aberto", "aberto", 0, 1),
    (None, 0, 0, "aberto", "meio", -1, 2),
    (None, 0, 0, "meio", "fechado", -1, 1),
    (None, 0, 0, "fechado", "fechado", 0, 0),
]


def le_tira(nome, fw=16):
    """PNG de assets/sprites/arte -> lista de grades fw x h (None = transparente)."""
    im = Image.open(os.path.join(ARTE, nome + ".png")).convert("RGBA")
    px = im.load()
    w, h = im.size
    return [[[px[i * fw + x, y] if px[i * fw + x, y][3] else None for x in range(fw)]
             for y in range(h)] for i in range(w // fw)]


def pato_inclinado(g, olho):
    """Quadro do pato parado com a cabeca 1 px para a frente (o pescoco estica) e o olho trocado.
    A cabeca do pato tem o contorno de cima em x 8..11 (linha r0), o miolo nas linhas r0+1..r0+5
    e o contorno de baixo do bico na linha r0+6, que e tambem a do contorno de cima do corpo."""
    r0 = min(y for y in range(16) if any(g[y][x] is not None for x in range(8, 12)))
    out = copia(g)
    for y in range(r0, r0 + 6):  # cabeca e bico inteiros
        for x in range(15, 6, -1):
            out[y][x] = g[y][x - 1] if x - 1 >= 7 else None
        out[y][7] = None
    y = r0 + 6  # so a ponta do bico; o pescoco alarga 1 px em x = 11
    for x in range(15, 11, -1):
        out[y][x] = g[y][x - 1]
    out[y][11] = BRANCO
    olhos = [(x, yy) for yy in range(r0, r0 + 6) for x in range(16) if out[yy][x] == OLHO]
    if olhos:
        ex, ey = olhos[0]
    else:  # quadro da piscada do pato parado: o olho volta a ficar no lugar de sempre
        ex, ey = 11, r0 + 3
        for x in range(9, 13):
            out[ey][x] = BRANCO
        out[ey][ex] = OLHO
    if olho == "meio":      # piscando: palpebra c0cbdc em cima do olho
        out[ey - 1][ex] = SOMBRA
    elif olho == "fechado":  # tracinho
        out[ey][ex - 1] = CONT_H
        out[ey][ex] = CONT_H
    elif olho == "feliz":    # ^
        out[ey][ex] = BRANCO
        out[ey][ex - 1] = CONT_H
        out[ey - 1][ex] = CONT_H
        out[ey][ex + 1] = CONT_H
    return out, r0


def casal():
    patos = le_tira("pato_parado")
    qs = []
    for i, (cor, cx, cy, olho_o, olho_a, cauda, fita) in enumerate(CASAL_SEQ):
        g = vazio(CASAL_W, 16)
        o, r0 = pato_inclinado(patos[i % len(patos)], olho_o)
        # a cabeca da Pata acompanha a do pato (os bicos ficam na mesma altura) e se inclina
        # 2 px para a frente: a ponta do bico dela cai sobre o contorno do bico dele
        a = espelha(pata(head_dy=r0, head_dx=2, olho=olho_a, cauda=cauda, fita=fita,
                         laco=1 if fita in (3, 4) else 0, largura=PATA_W))
        for y in range(16):
            for x in range(PATA_W):
                if a[y][x] is not None:
                    g[y][PATA_OX + x] = a[y][x]
        for y in range(16):
            for x in range(16):
                if o[y][x] is not None:
                    g[y][x] = o[y][x]
        if cor:
            pinta(g, mapa(CORACAO_MINI[cor], COR_CORACAO, cx, cy))
        qs.append(g)
    return qs


# ================================================================ SOMBRA DO GAVIAO (48x8)
# Silhueta achatada de ave vista de baixo (cabeca para a esquerda, que e para onde ela passa):
# corpo no meio e as asas abrindo/fechando com o voo; miolo 193c3e cheio e a beirada em
# pontilhado (xadrez de 1 px), sem contorno.
SOMBRA_COR = CONT_F


def sombra_gaviao():
    qs = []
    for q in range(N):
        fi = 2 * math.pi * q / N
        aberta = 0.5 + 0.5 * math.cos(fi)           # 1 = asas esticadas, 0 = no alto/embaixo
        meia = 7 + aberta * 15                      # meia envergadura (px)
        ponta = -1.6 * math.sin(fi)                 # ponta da asa sobe/desce (achatada)
        cel = {}
        # corpo: elipse com a cabeca a esquerda e a cauda em leque a direita
        for x in range(16, 33):
            t = (x - 24) / 8.5
            if abs(t) <= 1:
                hh = 2.1 * math.sqrt(1 - t * t)
                for y in range(8):
                    if abs(y - 3.5) <= hh + 0.25:
                        cel[(x, y)] = 2
        for (x, y) in ((14, 3), (15, 3), (15, 4), (33, 2), (34, 2), (33, 5), (34, 5), (33, 3), (33, 4)):
            cel[(x, y)] = 2
        # asas: grossas na raiz, finas na ponta
        for lado in (-1, 1):
            n = int(round(meia))
            for i in range(1, n + 1):
                x = 24 + lado * (3 + i) - (1 if lado < 0 else 0)
                if not 0 <= x < 48:
                    continue
                f = i / max(1, n)
                esp = 3.6 * (1 - f) + 0.8
                yc = 3.5 + ponta * f * f
                for y in range(8):
                    d = abs(y - yc)
                    if d <= esp / 2 + 0.2:
                        cel.setdefault((x, y), 2 if (f < 0.72 and d <= esp / 2 - 0.3) else 1)
        g = vazio(48, 8)
        for (x, y), k in cel.items():
            if k == 2 or (x + y + q) % 2 == 0:  # beirada em pontilhado (o xadrez anda com o voo)
                g[y][x] = SOMBRA_COR
        qs.append(g)
    return qs


# ================================================================ EXCLAMACAO (16x16)
# '!' amarelo (fee761, sombra feae34 a direita, luz branca no alto/esquerda) com contorno 3e2731.
# 0-3 surge com estalo (estica, achata, assenta), 4-11 treme, 12-15 encolhe e some.
EXC_COR = {"W": c("ffffff"), "Y": AMAR_L, "O": AMAR, "o": LARANJA}
EXC_FORMAS = {  # (linhas, ajuste de x)
    "normal": (["WYO", "YYO", "YYO", "YYO", ".YO", ".Yo", "...", ".YO", ".Oo"], 0),
    "alta": ([".YO", "WYO", "YYO", "YYO", "YYO", ".YO", ".Yo", "...", ".YO", ".Oo"], 0),
    "larga": (["WYYO", "YYYO", "YYYO", ".YYo", "....", ".YO.", ".Oo."], 0),
    "magra": ([".W", ".Y", "YO", "YO", "YO", ".o", "..", "YO", "Oo"], 1),
    "tomba_e": (["WYO.", "YYO.", ".YYO", ".YYO", "..YO", "..Yo", "....", "..YO", "..Oo"], -1),
    "tomba_d": ([".WYO", ".YYO", "YYO.", "YYO.", "YO..", "Yo..", "....", "YO..", "Oo.."], 0),
    "media": (["WYO", "YYO", "YYO", ".Yo", "...", ".YO", ".Oo"], 0),
    "pequena": (["WO", "Yo", "..", "YO"], 1),
    "ponto": (["WO", "Oo"], 1),
}
EXC_SEQ = [  # (forma, dx, dy, estalo, brilho)
    ("ponto", 0, 0, 0, None),
    ("alta", 0, -1, 1, None),
    ("larga", 0, 0, 2, None),
    ("normal", 0, 0, 3, None),
    ("normal", -1, 0, 0, (0, 2)),
    ("tomba_d", 1, 0, 0, None),
    ("normal", 1, 0, 0, (0, 1)),
    ("tomba_e", -1, 0, 0, None),
    ("normal", 0, -1, 0, (1, 2)),
    ("magra", 0, 0, 0, None),
    ("normal", 0, 0, 0, (1, 0)),
    ("tomba_d", 0, 0, 0, None),
    ("media", 0, 0, 0, None),
    ("pequena", 0, 0, 0, None),
    ("ponto", 0, -1, 4, None),
    (None, 0, 0, 5, None),
]
# tracinhos do estalo em volta (1 = perto, 2 = meio, 3 = longe, 4 = so faiscas finais)
ESTALO = {
    1: [(4, 3), (11, 3), (3, 8), (12, 8)],
    2: [(3, 2), (12, 2), (2, 8), (13, 8), (4, 2), (11, 2)],
    3: [(2, 1), (13, 1), (1, 8), (14, 8)],
    4: [(6, 11), (10, 11)],
    5: [(7, 9), (9, 11), (6, 12)],
}


def exclamacao():
    qs = []
    for forma, dx, dy, estalo, brilho in EXC_SEQ:
        g = vazio(16, 16)
        if forma:
            linhas, ajx = EXC_FORMAS[forma]
            w = max(len(r) for r in linhas)
            ox = 8 - (w + 1) // 2 + dx + ajx
            oy = 15 - len(linhas) + dy  # a base fica na linha 14 (o contorno na 15)
            cel = mapa(linhas, EXC_COR, ox, oy)
            if brilho:
                for (x, y) in list(cel):
                    if (x - ox, y - oy) == brilho and cel[(x, y)] != EXC_COR["o"]:
                        cel[(x, y)] = EXC_COR["W"]
            pinta(g, cel, CONT)
        for (x, y) in ESTALO.get(estalo, []):
            if g[y][x] is None:
                g[y][x] = AMAR_L if estalo < 3 else AMAR
        qs.append(g)
    return qs


# ================================================================ CORACAO GRANDE (32x32)
# 16 tamanhos unicos (largura x altura) do coracao do encontro; o jogo cresce de 0 a 15 e depois
# bate alternando 15/13. Miolo e43b44, sombra a22633 embaixo/direita, luz f6757a e brilho branco
# no lobo esquerdo, contorno 3e2731.
CORACAO_TAM = [(8, 7), (10, 9), (11, 10), (12, 11), (14, 12), (15, 13), (16, 15), (18, 16),
               (19, 17), (20, 18), (22, 20), (23, 21), (24, 22), (26, 23), (27, 25), (28, 26)]


def _dentro_coracao(u, v):
    # (x^2 + y^2 - 1)^3 - x^2 y^3 <= 0, com y para cima
    a = u * u + v * v - 1
    return a * a * a - u * u * v * v * v <= 0


def coracao_grande():
    qs = []
    for w, h in CORACAO_TAM:
        g = vazio(32, 32)
        cx, cy = 16.0, 16.0
        cel = set()
        for y in range(32):
            for x in range(32):
                u = (x + 0.5 - cx) / (w / 2.0) * 1.14
                v = -((y + 0.5 - cy) / (h / 2.0) * 1.12 - 0.12)
                if _dentro_coracao(u, v):
                    cel.add((x, y))
        cores = {}
        for (x, y) in cel:
            cores[(x, y)] = VERM
            if (x + 1, y) not in cel or (x, y + 1) not in cel or (x + 1, y + 1) not in cel:
                cores[(x, y)] = VERM_E  # sombra na beirada de baixo/direita
        lx, ly = cx - w * 0.24, cy - h * 0.18  # luz no lobo esquerdo
        rx, ry = max(1.0, w * 0.10), max(0.8, h * 0.08)
        for (x, y) in cel:
            if ((x + 0.5 - lx) / rx) ** 2 + ((y + 0.5 - ly) / ry) ** 2 <= 1.0 and cores[(x, y)] == VERM:
                cores[(x, y)] = VERM_L
        if w >= 14:  # brilho branco de 1 px no alto da luz
            b = (int(lx - rx * 0.4), int(ly - ry * 0.3))
            if b in cel:
                cores[b] = BRANCO
        if w >= 22:
            b = (int(lx + rx * 0.9), int(ly - ry))
            if b in cel:
                cores[b] = BRANCO
        pinta(g, cores, CONT)
        qs.append(g)
    return qs


# ================================================================ FLOR E BUQUE PEQUENO (16x16)
# A cabeca balanca num circulo de 8 posicoes (2 voltas por laco) e a folha muda de 4 em 4
# quadros (1 volta lenta): os 16 quadros sao todos diferentes e emendam. Caule e folha com
# contorno 193c3e (vegetacao); flor com contorno 3e2731.
ANEL = [(0, 0), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1)]
FLOR_CABECA = [".AB.", "ABCD", "ACDD", ".DD."]
FLOR_COR = {"A": VERM_L, "B": VERM, "C": VERM, "D": VERM_E}
FOLHAS = {  # (desenho, dx a partir do caule, dy a partir da linha 10)
    0: (["LL.", ".MM"], -3, 0),
    1: (["L..", "LMM"], -3, -1),
    2: ([".LL", "MM."], -3, 1),
    3: (["LLM", "..M"], -3, 0),
}
VERDES = {"L": VERDE_L, "M": VERDE, "D": VERDE_E}


def flor_unica():
    qs = []
    for q in range(N):
        hdx, hdy = ANEL[q % 8]
        g = vazio(16, 16)
        caule = {}
        topo = 6 + hdy
        n = 14 - topo
        for i in range(n + 1):
            t = i / max(1, n)  # 0 na cabeca, 1 no pe (o pe fica parado)
            x = round(7 + hdx * (1 - t) ** 1.5)
            caule[(x, topo + i)] = VERDE_L if i < 2 else VERDE
        fl, fx, fy = FOLHAS[q // 4]
        xb = [x for (x, y) in caule if y == 10][0]
        caule.update(mapa(fl, VERDES, xb + fx, 10 + fy))
        pinta(g, caule, CONT_F)
        pinta(g, mapa(FLOR_CABECA, FLOR_COR, 6 + hdx, 2 + hdy), CONT)
        if 9 <= q <= 11:  # brilho (cruz de 3x3) como nos buques
            FZ.brilho(g, 12, 2, q, 9)
        qs.append(g)
    return qs


def buque_pequeno():
    """3 flores (amarela, branca e vermelha no alto) num fundo de folhas, embrulhadas em papel;
    cada cabeca anda no anel com uma fase propria, a folhagem muda de 4 em 4 quadros e um brilho
    passa; contorno 3e2731 uma vez so em volta de tudo (como o buque_grande)."""
    fundo_poses = [  # a folhagem: as pontas de folha dos lados mexem de 4 em 4 quadros
        ["...DDDDDD...", "..DDDDDDDD..", ".LDDDDDDDDL.", "..LMDDDDML..", "....DDDD...."],
        ["...DDDDDD...", "..DDDDDDDD..", "LLDDDDDDDDL.", ".LLMDDDDML..", "....DDDD...."],
        ["...DDDDDD...", "..DDDDDDDD..", ".LDDDDDDDDLL", "..LMDDDDMLL.", "....DDDD...."],
        ["...DDDDDD...", "..DDDDDDDD..", ".LDDDDDDDDL.", "LLLMDDDDMLLL", "....DDDD...."],
    ]
    emb = ["KKKKKk", "KKKKkk", ".KKkk.", ".Kkk..", "..k..."]
    flores = [("amar", 3, 3, 0), ("bran", 9, 3, 3), ("verm", 6, 1, 5)]
    qs = []
    for q in range(N):
        g = vazio(16, 16)
        pinta(g, mapa(fundo_poses[q // 4], VERDES, 2, 3))
        for tipo, x, y, fase in flores:
            dx, dy = ANEL[(q + fase) % 8]
            if tipo != "verm":  # as do lado nao entram no papel: so 0..1 px
                dx, dy = max(0, dx) * (1 if tipo == "amar" else -1), max(0, dy)
            cl, cm, cs = FZ.CORES_FLOR[tipo]
            miolo = AMAR if tipo in ("bran", "azul", "rosa") else cm
            pinta(g, mapa([".AB.", "ABCD", "BCDD", ".DD."], {"A": cl, "B": cm, "C": miolo, "D": cs},
                          x + dx, y + dy))
        pinta(g, mapa(emb, {"K": FZ.PAPEL_L, "k": FZ.PAPEL}, 5, 9))
        FZ.contorno_geral(g)
        if 5 <= q <= 7:
            FZ.brilho(g, 13, 2, q, 5)
        qs.append(g)
    return qs


# ================================================================ POR DO SOL EM DEGRAUS
DEGRAUS = 6
ALTURA_TELA = 216
# ceu de cada degrau, do alto para o horizonte: (cor, linha da tela onde a faixa comeca)
CEU = [
    [("d77643", 0), ("e4a672", 44), ("feae34", 80), ("fee761", 108), ("ead4aa", 132)],
    [("be4a2f", 0), ("d77643", 40), ("f77622", 76), ("feae34", 104), ("fee761", 130)],
    [("b55088", 0), ("e43b44", 40), ("f77622", 74), ("feae34", 102), ("fee761", 128)],
    [("68386c", 0), ("b55088", 38), ("e43b44", 70), ("f6757a", 100), ("feae34", 126)],
    [("3a4466", 0), ("68386c", 36), ("b55088", 68), ("e43b44", 98), ("f6757a", 124)],
    [("181425", 0), ("262b44", 34), ("3a4466", 64), ("68386c", 94), ("b55088", 122)],
]
TRANSICAO = 4  # linhas alternadas (pontilhado de linha) entre uma faixa e a seguinte


def ceu_poente():
    im = Image.new("RGBA", (DEGRAUS, ALTURA_TELA), (0, 0, 0, 0))
    px = im.load()
    for k, faixas in enumerate(CEU):
        for y in range(ALTURA_TELA):
            idx = max(i for i, (_, y0) in enumerate(faixas) if y >= y0)
            cor = faixas[idx][0]
            if idx + 1 < len(faixas):
                y1 = faixas[idx + 1][1]
                if y1 - TRANSICAO <= y < y1 and (y - y1) % 2 == 0:
                    cor = faixas[idx + 1][0]
            px[k, y] = c(cor)
    return im


# trocas de cor por degrau (cor original -> cor do degrau k), so cores da paleta
MONTANHAS = {  # neve, encosta, sombra
    "ffffff": ["e8b796", "f6757a", "f6757a", "b55088", "68386c", "3a4466"],
    "c0cbdc": ["8b9bb4", "8b9bb4", "5a6988", "5a6988", "3a4466", "262b44"],
    "8b9bb4": ["5a6988", "5a6988", "3a4466", "3a4466", "262b44", "181425"],
}
NUVENS = {
    "ffffff": ["ead4aa", "e8b796", "f6757a", "f6757a", "b55088", "68386c"],
    "c0cbdc": ["e8b796", "f6757a", "b55088", "b55088", "68386c", "3a4466"],
}
RAMPA_PEDRA = ["ffffff", "c0cbdc", "8b9bb4", "5a6988", "3a4466", "262b44"]
RAMPA_MUSGO = ["63c74d", "3e8948", "265c42", "193c3e"]
PISO_DEGRAU = [0, 0, 1, 1, 2, 2]   # quantos tons a laje do piso escurece em cada degrau
MURO_DEGRAU = [1, 1, 2, 2, 3, 3]   # o muro do fundo fica sempre mais escuro que o piso
NINHO = {
    "e4a672": ["e4a672", "e4a672", "c28569", "c28569", "b86f50", "b86f50"],
    "b86f50": ["b86f50", "b86f50", "b86f50", "733e39", "733e39", "733e39"],
    "733e39": ["733e39", "733e39", "733e39", "733e39", "733e39", "3e2731"],
    "3e2731": ["3e2731"] * 6,
}


def _escurece(hexcor, n):
    for rampa in (RAMPA_PEDRA, RAMPA_MUSGO):
        if hexcor in rampa:
            return rampa[min(len(rampa) - 1, rampa.index(hexcor) + n)]
    return hexcor  # o contorno 181425 e o que nao esta numa rampa ficam


def _repinta(im, troca):
    out = im.copy()
    px = out.load()
    for y in range(out.size[1]):
        for x in range(out.size[0]):
            p = px[x, y]
            if p[3]:
                px[x, y] = c(troca("%02x%02x%02x" % p[:3]))
    return out


def empilha(ims):
    w, h = ims[0].size
    out = Image.new("RGBA", (w, h * len(ims)), (0, 0, 0, 0))
    for k, im in enumerate(ims):
        out.alpha_composite(im, (0, k * h))
    return out


def _cores(im):
    w, h = im.size
    px = im.load()
    return {"%02x%02x%02x" % px[x, y][:3] for y in range(h) for x in range(w) if px[x, y][3]}


def camada_poente(nome, tabela):
    im = Image.open(os.path.join(ARTE, nome + ".png")).convert("RGBA")
    falta = _cores(im) - set(tabela)
    if falta:
        print("  aviso: %s tem cores sem troca (ficam iguais): %s" % (nome, sorted(falta)))
    return empilha([_repinta(im, lambda h, k=k: tabela[h][k] if h in tabela else h)
                    for k in range(DEGRAUS)])


# alto da torre da cutscene final (o mesmo arranjo de cutscene.gd): x de -32 a 352 no mundo,
# y de FLOOR_Y - 32 (108) a FLOOR_Y + 48 (188); muro com ameias ao fundo e lajes do piso
TORRE_X0, TORRE_Y0, TORRE_W, TORRE_H = -32, 108, 384, 80


def topo_torre_poente():
    tiles = Image.open(os.path.join(ARTE, "tileset_pedra.png")).convert("RGBA")

    def tile(idx):
        x, y = (idx % 4) * 16, (idx // 4) * 16
        return tiles.crop((x, y, x + 16, y + 16))
    ims = []
    for k in range(DEGRAUS):
        muro = {i: _repinta(tile(i), lambda h, k=k: _escurece(h, MURO_DEGRAU[k])) for i in (5, 13, 25)}
        piso = {i: _repinta(tile(i), lambda h, k=k: _escurece(h, PISO_DEGRAU[k])) for i in (5, 13)}
        im = Image.new("RGBA", (TORRE_W, TORRE_H), (0, 0, 0, 0))
        for i in range(-2, 22):
            x = i * 16 - TORRE_X0
            if i % 2 == 0:  # ameia (miolo + topo de coluna)
                im.alpha_composite(muro[13], (x, 16))
                im.alpha_composite(muro[25], (x, 0))
            else:           # vao entre ameias: capa do muro
                im.alpha_composite(muro[5], (x, 16))
            im.alpha_composite(piso[5], (x, 32))
            im.alpha_composite(piso[13], (x, 48))
            im.alpha_composite(piso[13], (x, 64))
        ims.append(im)
    return empilha(ims)


# ---- personagens no por do sol: pato, Pata, casal, flor e buques repintados por degrau, por
# UMA tabela de cores da paleta (LUZ_PERSONAGEM; a mesma cor vira a mesma cor em todos). A luz
# quente pega primeiro nos brancos e cinzas (degraus 1 a 3: dourado, laranja, rosado); as cores
# fortes so escurecem um tom no crepusculo (4) e mais um na noite (5). Os contornos de familia
# nao mudam: a silhueta fica igual em todos os degraus. Degrau 0 = as cores originais.
CONTORNOS = {"262b44", "3e2731", "193c3e", "181425"}
LUZ_PERSONAGEM = {
    # corpo dos patos, papel do buque
    "ffffff": ["ffffff", "ead4aa", "e8b796", "e8b796", "c0cbdc", "8b9bb4"],
    "c0cbdc": ["c0cbdc", "e4a672", "c28569", "c28569", "8b9bb4", "5a6988"],
    "8b9bb4": ["8b9bb4", "8b9bb4", "8b9bb4", "8b9bb4", "5a6988", "3a4466"],
    "e8b796": ["e8b796", "e8b796", "e4a672", "e4a672", "c28569", "68386c"],
    "c28569": ["c28569", "c28569", "b86f50", "b86f50", "733e39", "733e39"],
    # bico, pes, miolo das flores
    "fee761": ["fee761", "fee761", "feae34", "feae34", "e4a672", "b86f50"],
    "feae34": ["feae34", "feae34", "f77622", "f77622", "d77643", "b86f50"],
    "f77622": ["f77622", "f77622", "d77643", "d77643", "be4a2f", "733e39"],
    "be4a2f": ["be4a2f", "be4a2f", "be4a2f", "be4a2f", "733e39", "3e2731"],
    # laco, bochecha, petalas
    "ff0044": ["ff0044", "ff0044", "ff0044", "ff0044", "e43b44", "a22633"],
    "e43b44": ["e43b44", "e43b44", "e43b44", "e43b44", "a22633", "68386c"],
    "a22633": ["a22633", "a22633", "a22633", "a22633", "733e39", "3e2731"],
    "f6757a": ["f6757a", "f6757a", "f6757a", "f6757a", "b55088", "68386c"],
    "b55088": ["b55088", "b55088", "b55088", "b55088", "68386c", "3a4466"],
    "68386c": ["68386c", "68386c", "68386c", "68386c", "3a4466", "262b44"],
    "2ce8f5": ["2ce8f5", "2ce8f5", "2ce8f5", "2ce8f5", "0099db", "124e89"],
    "0099db": ["0099db", "0099db", "0099db", "0099db", "124e89", "3a4466"],
    "124e89": ["124e89", "124e89", "124e89", "124e89", "3a4466", "262b44"],
    # folhas e caules
    "63c74d": ["63c74d", "63c74d", "63c74d", "3e8948", "3e8948", "265c42"],
    "3e8948": ["3e8948", "3e8948", "3e8948", "265c42", "265c42", "193c3e"],
    "265c42": ["265c42", "265c42", "265c42", "265c42", "193c3e", "193c3e"],
}
PERSONAGENS_POENTE = ["pata", "casal_final", "pato_parado", "pato_correndo", "pato_entrega",
                      "flor_unica", "buque_pequeno", "buque_grande"]


def luz_cor(hexcor, k):
    if hexcor in CONTORNOS or hexcor not in LUZ_PERSONAGEM:
        return hexcor
    return LUZ_PERSONAGEM[hexcor][k]


def personagem_poente(im):
    """Tira original -> 6 degraus empilhados (linha k = degrau k)."""
    return empilha([_repinta(im, lambda h, k=k: luz_cor(h, k)) for k in range(DEGRAUS)])


def poente_personagens(p):
    """As pecas novas saem do desenho deste script; as dos outros lotes (pato_*, buque_grande)
    dos PNG atuais: se o lote do pato refizer pato_parado/correndo/entrega, rode de novo."""
    out = {}
    for nome in PERSONAGENS_POENTE:
        if nome in p:
            im = tira_img(p[nome])
        elif os.path.exists(os.path.join(ARTE, nome + ".png")):
            im = Image.open(os.path.join(ARTE, nome + ".png")).convert("RGBA")
        else:
            print("  aviso: %s.png nao existe; sem %s_poente" % (nome, nome))
            continue
        falta = _cores(im) - set(LUZ_PERSONAGEM) - CONTORNOS
        if falta:
            print("  aviso: %s tem cores sem troca (ficam iguais): %s" % (nome, sorted(falta)))
        out[nome + "_poente"] = personagem_poente(im)
    return out


def poente():
    return {
        "fundo/ceu_poente": ceu_poente(),
        "fundo/montanhas_poente": camada_poente("fundo/montanhas", MONTANHAS),
        "fundo/nuvem_grande_poente": camada_poente("fundo/nuvem_grande", NUVENS),
        "fundo/nuvem_media_poente": camada_poente("fundo/nuvem_media", NUVENS),
        "fundo/topo_torre_poente": topo_torre_poente(),
        "ninho_poente": camada_poente("ninho", NINHO),
    }


# ================================================================ previa e gravacao
def tira_img(qs):
    h, w = len(qs[0]), len(qs[0][0])
    im = Image.new("RGBA", (w * len(qs), h), (0, 0, 0, 0))
    px = im.load()
    for i, g in enumerate(qs):
        for y in range(h):
            for x in range(w):
                if g[y][x] is not None:
                    px[i * w + x, y] = g[y][x]
    return im


def amplia(im, s, fundo=(118, 194, 246, 255)):
    bg = Image.new("RGBA", im.size, fundo)
    bg.alpha_composite(im)
    return bg.resize((im.size[0] * s, im.size[1] * s), Image.NEAREST)


def gif(nome, qs, ms=80, s=8, fundo=(118, 194, 246)):
    fr = [amplia(tira_img([q]), s, fundo + (255,)).convert("RGB") for q in qs]
    fr[0].save(os.path.join(OUT, "revisao_08_%s.gif" % nome), save_all=True, append_images=fr[1:],
               duration=ms, loop=0)


def confere(nome, qs):
    erros = []
    for i, g in enumerate(qs):
        for y, r in enumerate(g):
            for x, p in enumerate(r):
                if p is not None and (p[:3] not in PAL or p[3] != 255):
                    erros.append((i, x, y, p))
    vistos, rep = {}, []
    for i, g in enumerate(qs):
        k = chave(g)
        if k in vistos:
            rep.append((vistos[k], i))
        else:
            vistos[k] = i
    print("%-18s %3d quadros, %2d distintos%s%s" % (nome, len(qs), distintos(qs),
                                                    "  iguais: %s" % rep if rep else "",
                                                    "  FORA DA PALETA: %s" % erros[:3] if erros else ""))


def pecas():
    return {
        "pata": pata_tira(),
        "casal_final": casal(),
        "sombra_gaviao": sombra_gaviao(),
        "exclamacao": exclamacao(),
        "coracao_grande": coracao_grande(),
        "flor_unica": flor_unica(),
        "buque_pequeno": buque_pequeno(),
    }


def folha_previa(p):
    """Uma linha por animacao (16 quadros), fundo azul; a sombra sobre verde."""
    linhas = [p["pata"][k * N:(k + 1) * N] for k in range(6)]
    linhas += [p[n] for n in ("casal_final", "sombra_gaviao", "exclamacao", "coracao_grande",
                              "flor_unica", "buque_pequeno")]
    W = max(len(l[0][0]) for l in linhas) * N + 2 * (N + 1)
    H = sum(len(l[0]) + 2 for l in linhas) + 2
    folha = Image.new("RGBA", (W, H), (118, 194, 246, 255))
    y = 2
    for l in linhas:
        w, h = len(l[0][0]), len(l[0])
        if l is p["sombra_gaviao"]:
            folha.paste((62, 137, 72, 255), (0, y - 1, W, y + h + 1))
        t = tira_img(l)
        for i in range(N):
            folha.alpha_composite(t.crop((i * w, 0, i * w + w, h)), (2 + i * (w + 2), y))
        y += h + 2
    return folha


def previa_poente(pn):
    prev = Image.new("RGBA", (DEGRAUS * 64, ALTURA_TELA), (0, 0, 0, 255))
    for k in range(DEGRAUS):
        ceu = pn["fundo/ceu_poente"].crop((k, 0, k + 1, ALTURA_TELA)).resize((64, ALTURA_TELA), Image.NEAREST)
        prev.alpha_composite(ceu, (k * 64, 0))
        mont = pn["fundo/montanhas_poente"]
        mh = mont.size[1] // DEGRAUS
        prev.alpha_composite(mont.crop((96, k * mh, 160, k * mh + mh)), (k * 64, 60))
        nv = pn["fundo/nuvem_media_poente"]
        nh = nv.size[1] // DEGRAUS
        prev.alpha_composite(nv.crop((0, k * nh, 64, k * nh + nh)), (k * 64, 40))
        tt = pn["fundo/topo_torre_poente"]
        prev.alpha_composite(tt.crop((32, k * TORRE_H, 96, k * TORRE_H + TORRE_H)), (k * 64, 144))
        ni = pn["ninho_poente"]
        prev.alpha_composite(ni.crop((0, k * 8, 20, k * 8 + 8)), (k * 64 + 36, 168))
    return prev


def _quadro(tira, k, i, fw=16):
    """Quadro i do degrau k de uma tira _poente (6 degraus empilhados)."""
    h = tira.size[1] // DEGRAUS
    return tira.crop((i * fw, k * h, i * fw + fw, k * h + h))


def previa_cena(pn, pp):
    """A cena final em cada degrau (como cutscene.gd monta): ceu, torre, ninho, o pato com o
    buque grande e a Pata a 18 px, e embaixo o casal_final. 1 coluna por degrau."""
    LW, LH = 96, 100
    prev = Image.new("RGBA", (DEGRAUS * LW, LH), (0, 0, 0, 255))
    for k in range(DEGRAUS):
        cel = Image.new("RGBA", (LW, LH), (0, 0, 0, 255))
        ceu = pn["fundo/ceu_poente"].crop((k, 100, k + 1, 100 + LH)).resize((LW, LH), Image.NEAREST)
        cel.alpha_composite(ceu)
        cel.alpha_composite(pn["fundo/topo_torre_poente"].crop((160, k * TORRE_H, 160 + LW, k * TORRE_H + TORRE_H)), (0, 8))
        chao = 8 + 32  # FLOOR_Y no recorte
        cel.alpha_composite(_quadro(pp["pato_parado_poente"], k, 0), (20 - 8, chao - 15))
        cel.alpha_composite(_quadro(pp["buque_grande_poente"], k, 3), (20 + 7 - 8, chao - 2 - 15))
        pata = _quadro(pp["pata_poente"], k, 2).transpose(Image.FLIP_LEFT_RIGHT)
        cel.alpha_composite(pata, (38 - 7, chao - 15))  # espelhada: pes (coluna 7) em x = 38
        cel.alpha_composite(_quadro(pn["ninho_poente"], k, 0, 20), (64, chao - 8))
        cel.alpha_composite(_quadro(pp["casal_final_poente"], k, 4, CASAL_W), (12, chao + 24))
        cel.alpha_composite(_quadro(pp["flor_unica_poente"], k, 0), (56, chao + 24))
        cel.alpha_composite(_quadro(pp["buque_pequeno_poente"], k, 0), (72, chao + 24))
        prev.alpha_composite(cel, (k * LW, 0))
    return prev


def main():
    p = pecas()
    for k, nome in enumerate(("parada", "andando", "feliz", "agarrada", "recebe", "pulo")):
        bloco = p["pata"][k * N:(k + 1) * N]
        confere("pata/" + nome, bloco)
        gif("pata_" + nome, bloco, 90 if k in (0, 4) else 60)
    for nome in ("casal_final", "sombra_gaviao", "exclamacao", "coracao_grande", "flor_unica",
                 "buque_pequeno"):
        confere(nome, p[nome])
        fundo = (62, 137, 72) if nome == "sombra_gaviao" else (118, 194, 246)
        gif(nome, p[nome], 80, 5 if nome == "coracao_grande" else 8, fundo)
    folha = folha_previa(p)
    folha.resize((folha.size[0] * 4, folha.size[1] * 4), Image.NEAREST).save(
        os.path.join(OUT, "revisao_08.png"))
    pn = poente()
    pp = poente_personagens(p)
    previa_cena(pn, pp).resize((DEGRAUS * 96 * 3, 100 * 3), Image.NEAREST).save(
        os.path.join(OUT, "revisao_08_cena_poente.png"))
    previa_poente(pn).resize((DEGRAUS * 64 * 3, ALTURA_TELA * 3), Image.NEAREST).save(
        os.path.join(OUT, "revisao_08_poente.png"))
    pn.update(pp)
    for nome, im in pn.items():
        w, h = im.size
        px = im.load()
        ruins = [px[x, y] for y in range(h) for x in range(w)
                 if px[x, y][3] not in (0, 255) or (px[x, y][3] and px[x, y][:3] not in PAL)]
        print("%-28s %dx%d%s" % (nome, w, h, "  FORA DA PALETA/ALFA: %d px" % len(ruins) if ruins else ""))
    if "--salvar" in sys.argv:
        for nome, qs in p.items():
            tira_img(qs).save(os.path.join(ARTE, nome + ".png"))
        for nome, im in pn.items():
            im.save(os.path.join(ARTE, nome + ".png"))
        print("salvo:", ", ".join(sorted(list(p) + list(pn))))
    print("ok")


if __name__ == "__main__":
    main()
