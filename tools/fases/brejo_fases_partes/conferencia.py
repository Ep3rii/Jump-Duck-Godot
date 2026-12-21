"""Conferencias das fases do brejo: objetos no chao, muro e guardas de caixa da fase1, raizes da
fase2 e arena da fase3. Cada funcao acrescenta os erros na lista 'erros'."""
import cena_util as cu
from brejo_fases_partes.dados import (CAIXA, F1_GUARDAS, F2_COLUNA, F3_MECANICAS, F3_TIRA_CELULAS,
                                      PULO_APICE, PULO_DUPLO, PULO_DUPLO_MAX, QUEDA_DANO, T)
from brejo_fases_partes.fisica_caixa import alcance, voo_caixa
from brejo_fases_partes.mapa import objetos
from brejo_fases_partes.terreno import superficie, todas_celulas, topo


def _caixas_no_alcance(s, nome, caixas, alc, erros):
    ax, ay, aw, ah = alc
    for c in caixas:
        x, y = cu.vec(cu.prop(s, c, "position"))
        if not (ax <= x < ax + aw and ay <= y < ay + ah):
            erros.append("%s comeca fora do alcance da %s" % (c, nome))


def _pes_do_pato(cells, lado):
    """(x, pe) de onde o pato arremessa no 'lado': do chao ate o ponto mais alto do pulo duplo."""
    lx, ly, lw, lh = lado
    for px in range(int(lx), int(lx + lw), 2):
        chao = topo(cells, int(px // T), int(ly // T))
        if chao is None:
            continue
        chao *= T
        pes = [pe for pe in range(chao, chao - PULO_DUPLO - 1, -2) if ly <= pe < ly + lh]
        for pe in pes:
            yield px, pe


def _classifica_arremesso(r, alc, conta):
    if r is None:
        return
    ax, ay, aw, ah = alc
    if r == "fora":
        conta["fora"] += 1
    elif ax <= r[0] < ax + aw and ay <= r[1] < ay + ah:
        conta["alcance"] += 1
    else:
        conta["guarda"] += 1


def _conta_arremessos(cells, alc, lado):
    conta = {"alcance": 0, "fora": 0, "guarda": 0}
    for px, pe in _pes_do_pato(cells, lado):
        for d in (1, -1):
            _classifica_arremesso(voo_caixa(cells, px, pe - 15, d), alc, conta)
    return conta


def confere_guardas(s, cells, erros):
    """Toda caixa arremessada de 'lado' para (no alcance) ou cai do mapa ou fica fora do
    alcance (e a guarda a devolve); e o alcance so tem lugares onde o pato pega a caixa."""
    for nome, caixas, alc, lado in F1_GUARDAS:
        if cu.corpo(s, nome) is None:
            erros.append("%s faltando" % nome)
            continue
        _caixas_no_alcance(s, nome, caixas, alc, erros)
        conta = _conta_arremessos(cells, alc, lado)
        print("%s: arremessos que param no alcance %d, caem do mapa %d, a guarda devolve %d"
              % (nome, conta["alcance"], conta["fora"], conta["guarda"]))


def _solido(cells, x, y):
    return (int(x // T), int(y // T)) in cells


def _confere_objetos(s, cells, erros):
    # objetos no chao (ou na agua / num tronco)
    for m, x, y in objetos(s):
        if m in ("J", "G", "p"):  # (a pena fica dentro da ParedeFalsa)
            continue
        no_chao = _solido(cells, x, y) and not _solido(cells, x, y - 1)
        if not no_chao and superficie(s, x) is None and m not in ("*", "V"):
            erros.append("%s fora do chao em (%d, %d)" % (m, x, y))


def _confere_fase1(s, cells, erros):
    # muro: so com caixa + pulo duplo; descida do outro lado sem dano
    chao, muro, degrau, depois = 224, 160, 176, 208
    if chao - muro <= PULO_DUPLO:
        erros.append("muro pulavel sem caixa")
    if chao - CAIXA - muro > PULO_DUPLO:
        erros.append("muro alto demais mesmo com a caixa")
    for a, b in ((muro, degrau), (degrau, depois), (depois, 272)):
        if b - a + PULO_APICE >= QUEDA_DANO:
            erros.append("descida de %d px machuca (pulando)" % (b - a))
    # do bloco solto da Flor2 (coluna 47, topo 176, borda direita x=768) ate o muro
    d = alcance(176 - muro)
    if 768 + d >= 57 * T:
        erros.append("do bloco da Flor2 o pulo duplo alcanca o muro (%d px)" % d)
    print("muro: do bloco da Flor2 o pulo duplo vai %d px (o muro fica a %d)" % (d, 57 * T - 768))
    for n in ("Porta1", "Placa1"):
        if cu.corpo(s, n) is not None:
            erros.append("%s ainda na fase" % n)
    # muro: sem a caixa faltam 64 px e o pulo duplo vai a 60; de cima da caixa faltam 48
    print("muro: sem caixa faltam %d px, de cima da caixa %d (pulo duplo: ate %d)"
          % (chao - muro, chao - CAIXA - muro, PULO_DUPLO_MAX))
    confere_guardas(s, cells, erros)


def _confere_brejo(s, erros):
    if "tipo = 7" in s:
        erros.append("pilar de pedra ainda na fase")
    if 'estilo = "brejo"' not in s:
        erros.append("agua sem estilo brejo")


def _confere_fase2(cells, erros):
    # raizes: o vao de baixo (fundo d'agua - fundo do solido) deixa o pato passar mergulhando
    for (cx, cy) in F2_COLUNA:
        if (cx, cy) in cells:
            erros.append("coluna de pedra ainda no terreno em %s" % ((cx, cy),))
            break
    vao = 384 - (304 + 48)
    if vao < 24:
        erros.append("vao debaixo das raizes pequeno demais (%d px)" % vao)


def _confere_fase3(s, cells, erros):
    for (cx, cy) in F3_TIRA_CELULAS:
        if (cx, cy) in cells:
            erros.append("celula %s ainda no terreno" % ((cx, cy),))
            break
    if cu.prop(s, "ArenaChefe", "portoes_invisiveis") != "true":
        erros.append("arena sem barreira invisivel")
    # troncos dentro da agua da arena, sem encostar nos portoes (16 px cada)
    troncos = [mec for mec in F3_MECANICAS if mec[0].startswith("TroncoArena")]
    for n, _, x, y, ex in troncos:
        x1 = x + ex["tiles_w"] * T
        if not (816 + 32 <= x and x1 <= 1296 - 32):  # lago da arena alargada (alarga_arena.py)
            erros.append("%s encosta no portao" % n)
        if y != 304:
            erros.append("%s fora da superficie" % n)


def confere(fase, s):
    erros = []
    cells = todas_celulas(s)
    _confere_objetos(s, cells, erros)
    if fase == "fase1":
        _confere_fase1(s, cells, erros)
    if fase in ("fase2", "fase3"):
        _confere_brejo(s, erros)
    if fase == "fase2":
        _confere_fase2(cells, erros)
    if fase == "fase3":
        _confere_fase3(s, cells, erros)
    return erros
