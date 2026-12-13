"""Escadas vai-e-volta, pilares com passagens, passarelas e pedras que caem (fases verticais)."""
from gerar_partes.tiles import px


def vai_e_volta(f, lw, rw, base, lances, primeiro, pedras_em=(), patamar_base=False):
    """Torre de escada de servico (vai-e-volta) entre as paredes das colunas lw e rw: lances
    finos (camada EscadasFundo) de n = rw - lw - 6 degraus, alternando o lado. O lance que sobe
    para a direita (sobe = 1) tem o pe na coluna lw + 2 e chega ao patamar da direita (colunas
    rw - 4 .. rw - 1, junto a parede); o que sobe para a esquerda tem o pe em rw - 2 e chega ao
    patamar da esquerda (lw + 1 .. lw + 4). Cada lance comeca no patamar onde o anterior chegou
    e passa POR CIMA dele: a folga entre o degrau de um lance e o do lance de cima e de pelo
    menos 52 px (4 linhas menos o degrau de 12 px), entao o pulo simples (~32 px) nao leva de
    um lance ao outro e o pato nunca bate a cabeca. No patamar o pato anda ate a parede, vira
    e sobe o lance seguinte; BAIXO + PULO desce para o lance (ou patamar) de baixo.
    primeiro = 1/-1 (sentido do primeiro lance, com o pe na linha 'base'); pedras_em = indices
    dos lances cujo patamar de chegada tem pedras que caem no meio (as pontas ficam finas);
    patamar_base = poe o patamar de partida (quem chega por uma passarela ou corrente; no chao
    da sala nao precisa). Devolve as linhas dos patamares de chegada."""
    n = rw - lw - 6
    assert n >= 3, "torre estreita demais"
    esq, dir_ = (lw + 1, lw + 4), (rw - 4, rw - 1)
    if patamar_base:
        a, b = esq if primeiro > 0 else dir_
        f.mapa.patamar(a, b, base)
    y, d, linhas = base, primeiro, []
    for i in range(lances):
        if d > 0:
            f.fundo.lance(lw + 2, y, n, 1)
        else:
            f.fundo.lance(rw - 2, y, n, -1)
        y -= n
        a, b = dir_ if d > 0 else esq
        if i in pedras_em:
            patamar_com_pedras(f, a, b, y, a + 1)
        else:
            f.mapa.patamar(a, b, y)
        linhas.append(y)
        d = -d
    return linhas


def pilar(f, col, y0, y1, passagens=()):
    """Parede de 1 coluna das linhas y0 a y1 com passagens: para cada linha de piso L em
    'passagens' ficam abertas as 3 linhas de cima (L - 3 .. L - 1); a celula L continua solida
    (soleira entre o patamar da torre e a passarela). A passagem (com 1 bloco de cada lado) fica
    sem enfeite de chao/parede (f.sem_enfeite)."""
    abertas = {L - k for L in passagens for k in (1, 2, 3)}
    for L in passagens:
        f.sem_enfeite.append((px(col - 1), px(L - 3), px(col + 2), px(L)))
    for y in range(y0, y1 + 1):
        if y not in abertas:
            f.mapa.bloco(col, y, col, y)


def no_degrau(cel, sub, sobe):
    """Ponto (x, y) em pe no degrau 'sub' (0..3, da esquerda para a direita) da celula de lance
    fino 'cel' (sobe = 1 para a direita, -1 para a esquerda): para flores em cima de degrau."""
    cx, cy = cel
    topo = cy * 16 + (12 - 4 * sub if sobe > 0 else 4 * sub)
    return cx * 16 + 4 * sub + 2, topo


def pedras(f, x0, linha, w=2):
    """Pedras que caem no lugar das celulas x0..x0+w-1 da linha (o topo fica na borda de cima
    da linha, a mesma altura do patamar)."""
    f.add("plataforma_cai", px(x0), px(linha + 1), nome="Pedra%d" % f.proximo_numero("Pedra"), tiles_w=w)


def patamar_com_pedras(f, x0, x1, linha, p0, w=2):
    """Patamar fino de x0 a x1 com pedras que caem em p0..p0+w-1."""
    for x in range(x0, x1 + 1):
        if not p0 <= x < p0 + w:
            f.mapa.patamar(x, x, linha)
    pedras(f, p0, linha, w)


def passarela(f, x0, x1, linha, vao=None):
    """Passarela de pedra (1 bloco de altura) de x0 a x1. vao = [(coluna, largura), ...] de
    pedras que caem no lugar dos blocos (as colunas entre elas ficam vazias)."""
    tira = set()
    if vao:
        a = min(c for c, w in vao)
        b = max(c + w - 1 for c, w in vao)
        tira = set(range(a, b + 1))
        for c, w in vao:
            pedras(f, c, linha, w)
    for x in range(x0, x1 + 1):
        if x not in tira:
            f.mapa.bloco(x, linha, x, linha)
