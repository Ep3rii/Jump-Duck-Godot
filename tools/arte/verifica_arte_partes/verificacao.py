"""Confere uma peca (regras 1 a 6 do verifica_arte.py) e devolve problemas, avisos e info."""
from PIL import Image

from pixelkit.contorno import CONTORNOS
from verifica_arte_partes.catalogo import SUFIXO_POENTE, TAMANHO_EXATO, deduz_quadro, spec_da_peca
from verifica_arte_partes.poente import confere_alfa_poente
from verifica_arte_partes.quadros import beirada, corta_quadros, forma_recortada
from verifica_arte_partes.regras import (EXCECOES_QUADROS, LIMITE_CONTORNO, MIN_DISTINTOS, N, PAL,
                                         hex_da_cor)


def _confere_paleta_alfa(img, res):
    """Regras 1 e 2: so cores da Endesga 32 e alfa 0 ou 255."""
    fora_pal, meio_alfa = {}, 0
    dados = img.tobytes()
    for i in range(0, len(dados), 4):
        p = tuple(dados[i:i + 4])
        a = p[3]
        if a == 0:
            continue
        if a != 255:
            meio_alfa += 1
        if p[:3] not in PAL:
            fora_pal[hex_da_cor(p)] = fora_pal.get(hex_da_cor(p), 0) + 1
    if fora_pal:
        top = sorted(fora_pal.items(), key=lambda kv: -kv[1])[:6]
        res["problemas"].append("paleta: %d px fora da Endesga 32 (%s)" % (
            sum(fora_pal.values()), ", ".join("%s x%d" % kv for kv in top)))
    if meio_alfa:
        res["problemas"].append("alfa: %d px com alfa entre 1 e 254" % meio_alfa)


def _confere_bloco(res, bloco, onde, base, primeiro):
    """Um bloco de 16 quadros: distintos (pixel a pixel) e formas (descontando deslocamento)."""
    ids, vistos = [], {}
    for q in bloco:
        ids.append(vistos.setdefault(q, len(vistos)))
    dist = len(vistos)
    formas = len({forma_recortada(q) for q in bloco})
    if dist < MIN_DISTINTOS and base in EXCECOES_QUADROS:
        res["info"].append("excecao (%s): %s com %d distintos" % (EXCECOES_QUADROS[base], onde, dist))
    elif dist < MIN_DISTINTOS:
        res["problemas"].append("quadros: %s com %d desenhos distintos (min %d) %s" % (
            onde, dist, MIN_DISTINTOS, ids))
    elif formas < MIN_DISTINTOS and base not in EXCECOES_QUADROS:
        res["avisos"].append("quadros: %s tem %d distintos mas so %d desenhos se"
                             " descontar deslocamento" % (onde, dist, formas))
    if primeiro and dist >= MIN_DISTINTOS and formas >= MIN_DISTINTOS:
        res["info"].append("%s: %d distintos" % (onde, dist))


def _confere_distintos(res, linhas, tipo, base):
    """Regra 3: em cada bloco de 16 quadros de animacao, pelo menos MIN_DISTINTOS desenhos."""
    if not tipo.startswith("anim"):
        return
    nq = len(linhas[0])
    ini = 1 if tipo == "anim+1" else 0
    if (nq - ini) < N:
        res["problemas"].append("quadros: so %d quadros de animacao (minimo %d)" % (nq - ini, N))
    for li, linha in enumerate(linhas):
        for b0 in range(ini, nq - N + 1, N):
            onde = "bloco %d-%d%s" % (b0, b0 + N - 1, (" linha %d" % li) if len(linhas) > 1 else "")
            _confere_bloco(res, linha[b0:b0 + N], onde, base, li == 0 and b0 == ini)


def _confere_contorno(res, linhas, familia):
    """Regra 4: a cor dominante da beirada externa e a do contorno da familia."""
    aceitas = familia if isinstance(familia, tuple) else (familia,)
    alvo = {CONTORNOS[f] for f in aceitas}
    cont = {}
    for q in (q for linha in linhas for q in linha):
        for c in beirada(q):
            cont[c] = cont.get(c, 0) + 1
    total = sum(cont.values())
    if not total:
        return
    dom, _ = max(cont.items(), key=lambda kv: kv[1])
    frac = sum(cont.get(c, 0) for c in alvo) / total
    esperado = "/".join(CONTORNOS[f] for f in aceitas)
    top = ", ".join("%s %d%%" % (c, round(100 * n / total)) for c, n in
                    sorted(cont.items(), key=lambda kv: -kv[1])[:4])
    if dom not in alvo or frac < LIMITE_CONTORNO:
        res["problemas"].append("contorno: familia %s espera %s, beirada tem %d%% (%s)" % (
            "/".join(aceitas), esperado, round(100 * frac), top))
    else:
        res["info"].append("contorno %s %d%% (%s)" % (esperado, round(100 * frac), top))


def _spec_com_aviso(nome, largura, altura, res):
    spec, base = spec_da_peca(nome)
    if spec is None:
        spec = deduz_quadro(largura, altura, N)
        res["avisos"].append("sem catalogo (quadro deduzido %dx%d)" % spec[:2])
    return spec, base


def _confere_cabecalho(img, nome, path, res):
    """Spec da peca, poente (regra 5) e tamanho exato da imagem (regra 6)."""
    largura, altura = img.size
    spec, base = _spec_com_aviso(nome, largura, altura, res)
    res["info"].append("%dx%d, quadro %dx%d" % (largura, altura, spec[0], spec[1]))
    if base != nome:
        res["info"].append("catalogo herdado de %s" % base)
    if nome.endswith(SUFIXO_POENTE):
        confere_alfa_poente(img, path, res)
    if nome in TAMANHO_EXATO and (largura, altura) != TAMANHO_EXATO[nome]:
        res["problemas"].append("tamanho: %dx%d, esperado exatamente %dx%d" % (
            (largura, altura) + TAMANHO_EXATO[nome]))
    return spec, base


def verifica(rel, path):
    """Devolve dict com 'problemas' (reprovacoes), 'avisos' e 'info' da peca."""
    img = Image.open(path)
    res = {"rel": rel, "problemas": [], "avisos": [], "info": []}
    if img.mode != "RGBA":
        img = img.convert("RGBA")
    largura, altura = img.size
    spec, base = _confere_cabecalho(img, rel[:-4], path, res)
    fw, fh, familia, tipo = spec[:4]
    por_linha = spec[4] if len(spec) > 4 else None
    _confere_paleta_alfa(img, res)
    if largura % fw or altura % fh:
        res["problemas"].append("estrutura: %dx%d nao divide em quadros de %dx%d" % (largura, altura, fw, fh))
        return res
    linhas = corta_quadros(img, fw, fh)
    nq = len(linhas[0])
    res["info"].append("%d quadros x %d linhas" % (nq, len(linhas)))
    if por_linha is not None and nq != por_linha:
        res["problemas"].append("tamanho: %d quadros por linha, o jogo espera %d" % (nq, por_linha))
    _confere_distintos(res, linhas, tipo, base)
    if familia is not None:
        _confere_contorno(res, linhas, familia)
    return res
