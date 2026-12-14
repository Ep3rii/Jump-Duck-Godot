"""Arena do jacare mais larga (pedido 2026-12-13: "aproveite para aumentar o tamanho da arena"):
de 384 para 512 px. Abre COLUNAS_NOVAS colunas no meio do lago da arena (copias da coluna logo
antes do corte) e empurra para a direita tudo o que fica depois dele: celulas das camadas de
tiles, posicoes dos nos, a saida da arena, a moldura e o tamanho da sala.

Idempotente: so alarga se o retangulo da ArenaChefe ainda tem a largura antiga."""
import re

import cena_util as cu
from brejo_fases_partes.dados import T

LARGURA_ANTIGA = 384
COLUNAS_NOVAS = 8
COLUNA_CORTE = 62  # meio do lago da arena (x 992): daqui para a direita tudo anda
CAMADAS = ("Terreno", "TerrenoSeguinte")
DESLOCA = COLUNAS_NOVAS * T
# Pedido 2026-12-13: a camera das fases ficou 0,25 mais longe (camera.gd: 480x270). A arena tem
# a altura dessa tela, encostada no fundo da sala, para a camera presa nao mostrar faixas pretas.
ALTURA_TELA_FASE = 270


def alarga_arena(s):
    s = _altura_da_tela(s)
    if _numeros(cu.prop(s, "ArenaChefe", "retangulo"))[2] != LARGURA_ANTIGA:
        return s
    for camada in CAMADAS:
        s = _abre_colunas(s, camada)
    s = _empurra_posicoes(s)
    return _alarga_medidas(s)


def _abre_colunas(s, camada):
    m, head, cells = cu.celulas(s, camada)
    if m is None:
        return s
    novas = {}
    for (x, y), cel in cells.items():
        novas[(x + COLUNAS_NOVAS if x >= COLUNA_CORTE else x, y)] = cel
    if camada == "Terreno":
        novas.update(_colunas_copiadas(cells))
    return cu.troca_celulas(s, camada, head, novas)


def _colunas_copiadas(cells):
    """As colunas novas: copias da coluna logo antes do corte (fundo e lama do lago)."""
    modelo = {y: cel for (x, y), cel in cells.items() if x == COLUNA_CORTE - 1}
    return {(COLUNA_CORTE + dx, y): cel for dx in range(COLUNAS_NOVAS) for y, cel in modelo.items()}


def _empurra_posicoes(s):
    corte = COLUNA_CORTE * T

    def anda(m):
        x, y = float(m.group(1)), m.group(2)
        if x < corte:
            return m.group(0)
        return "position = Vector2(%s, %s)" % (_num(x + DESLOCA), y)
    return re.sub(r"position = Vector2\(([-\d.]+), ([-\d.]+)\)", anda, s)


def _alarga_medidas(s):
    x, y, w, h = _numeros(cu.prop(s, "ArenaChefe", "retangulo"))
    s = cu.poe_prop(s, "ArenaChefe", "retangulo", "Rect2(%s, %s, %s, %s)" % tuple(
        _num(v) for v in (x, y, w + DESLOCA, h)))
    sx, sy = _numeros(cu.prop(s, "ArenaChefe", "portoes_saida"))
    s = cu.poe_prop(s, "ArenaChefe", "portoes_saida", "PackedVector2Array(%s, %s)" % (
        _num(sx + DESLOCA), _num(sy)))
    s = cu.poe_prop(s, "Arena", "tiles_w", str(int(cu.prop(s, "Arena", "tiles_w")) + COLUNAS_NOVAS))
    s = cu.poe_prop(s, "Teto", "tiles_w", str(int(cu.prop(s, "Teto", "tiles_w")) + COLUNAS_NOVAS))
    rw, rh = cu.vec(cu.prop(s, "Level", "room_size"))
    return cu.poe_prop(s, "Level", "room_size", "Vector2i(%d, %d)" % (rw + DESLOCA, rh))


def _num(v):
    return str(int(v)) if float(v).is_integer() else str(v)


def _numeros(txt):
    """Os numeros de um Rect2(...) ou PackedVector2Array(...) do .tscn."""
    return [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", txt.split("(", 1)[1])]


def _altura_da_tela(s):
    """Retangulo da arena com a altura da tela das fases, encostado no fundo da sala."""
    x, y, w, h = _numeros(cu.prop(s, "ArenaChefe", "retangulo"))
    fundo = y + h
    return cu.poe_prop(s, "ArenaChefe", "retangulo", "Rect2(%s, %s, %s, %s)" % tuple(
        _num(v) for v in (x, fundo - ALTURA_TELA_FASE, w, ALTURA_TELA_FASE)))
