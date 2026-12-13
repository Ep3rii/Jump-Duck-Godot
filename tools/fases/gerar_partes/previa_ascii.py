"""Previa ascii do mapa de uma fase (tiles e letras dos objetos), para conferir no terminal.
# bloco, / \\ degraus (solidos no Terreno, finos nas camadas; X = dois lances que se
cruzam), - laje ou patamar fino, T tapete, % camada extra (outro tileset), t tocha.
Decoracao da torre: e estante, b barril/pilha, a armadura, c caixotes, v velas/candelabro,
r retrato, j janela, s escudo, ~ tapecaria, | correntes, w teia (chao na linha de cima
do piso; parede e teto na linha onde a peca fica presa)."""
import itertools

from gerar_partes.catalogo_objetos import TOCHA
from gerar_partes.decor_torre import DECOR_LETRA, DECOR_TORRE, TEIA
from gerar_partes.tiles import FINO_SOBE_DIR, FINO_SOBE_ESQ, SOBE_DIR, SOBE_ESQ, T

LETRA_OBJETO = {"flor": "f", "chave": "k", "porta": "D", "caixa": "x", "gaviaozinho": "g", "aguia": "A",
                "checkpoint": "C", "saida": "S", "player": "P", "vida": "v", "placa": "_",
                "plataforma": "=", "plataforma_cai": "~", "escalavel": "|", "dica": "i",
                "gaviao_chefe": "G", "porta_trono": "O", "portao_topo": "H", "vento": "w"}


def _letra_do_tile(t):
    return ("/" if t == SOBE_DIR else "\\" if t == SOBE_ESQ else "-" if t[1] in (8, 10)
            else "T" if t[1] == 11 else "#")


def _grade_de_tiles(fase):
    g = [[" "] * fase.mapa.cols for _ in range(fase.mapa.rows)]
    for (x, y), t in fase.mapa.cells.items():
        g[y][x] = _letra_do_tile(t)
    for (x, y) in [c for nome, m, ts in fase.extras for c in m.cells]:
        g[y][x] = "%"
    for (x, y), t in [ct for cam in (fase.fundo, fase.frente) for ct in cam.cells.items()]:
        ch = "/" if t == FINO_SOBE_DIR else "\\" if t == FINO_SOBE_ESQ else "-"
        g[y][x] = "X" if g[y][x] in "/\\" and g[y][x] != ch else ch
    return g


def _dentro(fase, gx, gy):
    return 0 <= gy < fase.mapa.rows and 0 <= gx < fase.mapa.cols


def _marca_vento(fase, g, x, y, props):
    w, h = props.get("tiles_w", 4), props.get("tiles_h", 4)
    linhas, colunas = range(int(y // T) - h, int(y // T)), range(int(x // T), int(x // T) + w)
    for yy, xx in itertools.product(linhas, colunas):
        if _dentro(fase, xx, yy) and g[yy][xx] == " ":
            g[yy][xx] = "^" if props.get("direcao") == 2 else ":"


def _marca_pedra(fase, g, x, y, props):
    for i in range(props.get("tiles_w", 2)):
        xx, yy = int(x // T) + i, int(y // T) - 1
        if _dentro(fase, xx, yy):
            g[yy][xx] = "~"


def _letra_da_decoracao(x, y, tipo):
    """(letra, x, linha) de uma decoracao com letra: chao na linha de cima do piso; parede/teto
    na linha do ponto de fixacao (a teia desenhada no meio do canto)."""
    if tipo == TOCHA:
        return "t", x, int(y // T)
    ch = DECOR_LETRA[tipo]
    gy = int((y - 1) // T) if DECOR_TORRE[tipo][0] == "chao" else int(y // T)
    return ch, x, gy


def _marca_objeto(fase, g, tipo, x, y, props):
    if tipo == "plataforma_cai":
        _marca_pedra(fase, g, x, y, props)
        return
    tipo_decor = props.get("tipo") if tipo == "decoracao" else None
    if tipo_decor == TOCHA or tipo_decor in DECOR_LETRA:
        ch, x, gy = _letra_da_decoracao(x, y, tipo_decor)
        if tipo_decor == TEIA:
            x = x + (-8 if props.get("espelhado") else 8)
    elif tipo in LETRA_OBJETO:
        ch, gy = LETRA_OBJETO[tipo], int((y - 1) // T)
    else:
        return
    gx = int(x // T)
    if _dentro(fase, gx, gy):
        g[gy][gx] = ch


def ascii(fase):
    g = _grade_de_tiles(fase)
    for tipo, nome, (x, y), props in fase.objs:
        if tipo == "vento":
            _marca_vento(fase, g, x, y, props)
    for tipo, nome, (x, y), props in fase.objs:
        _marca_objeto(fase, g, tipo, x, y, props)
    head = "".join(str((i // 10) % 10) if i % 10 == 0 else " " for i in range(fase.mapa.cols))
    return "\n".join(["   " + head] + ["%2d %s" % (i, "".join(r)) for i, r in enumerate(g)])
