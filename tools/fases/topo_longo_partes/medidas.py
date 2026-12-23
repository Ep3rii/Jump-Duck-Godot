"""Medidas do Topo da Torre (fase 10, scenes/fase_final.tscn) e as pecas que mais de um trecho usa."""
from gerar_partes.tiles import px
from gerar_partes.valores_godot import NPA, PV2, R2, V2

COLUNAS, LINHAS = 553, 36
F = 26  # linha do piso do terraco, por onde o pato entra
ARENA_LINHA = 20  # piso da torre mais alta, com a arena do Rei
# colunas de cada trecho
TERRACO, TELHADOS, VIVEIRO, REVOADA, ARENA = (0, 99), (100, 251), (252, 322), (323, 492), (493, COLUNAS - 1)
SOBE_O_FUNDO = 5  # linhas: o horizonte fica 5 linhas abaixo do piso, como antes
AVE = 16  # px que cada ave do bando ocupa


def alvo(*caminhos):
    """NodePaths dos nos (como f.add os devolve) a partir de um objeto de qualquer grupo."""
    return NPA(["../../" + caminho for caminho in caminhos])


def bando(f, nome, preso, pouso, quantas, por=(), rota=(0, 0), **props):
    """O bando 'nome' preso em (x, y) px, que voa pelos pontos 'por' ate o pouso (px do mundo)."""
    x, y = preso
    pontos = [(a - x, b - y) for a, b in list(por) + [pouso]]
    return f.add("bando", x, y, nome=nome, quantas=quantas, voo=PV2(pontos), rota=V2(rota), **props)


def comodo(f, x0, y0, x1, y1):
    """Cava um comodo (celulas, pontas inclusas) e poe a parede do fundo: sem ela se ve o ceu dentro de casa."""
    f.mapa.vazio(x0, y0, x1, y1)
    f.add("parede_interna", px(x0), px(y0), tiles_w=x1 - x0 + 1, tiles_h=y1 - y0 + 1)


def cacada(f, nome, col0, col1, linha0, linha1, **props):
    """Area em que o Rei caca o pato."""
    f.add("rei_cacador", 0, 0, nome=nome, area=R2((px(col0), px(linha0), px(col1 - col0 + 1), px(linha1 - linha0) + 8)), **props)


def retangulo_de_celulas(x0, y0, x1, y1):
    """Rect2 do Godot em px a partir das celulas (pontas inclusas)."""
    return R2((px(x0), px(y0), px(x1 - x0 + 1), px(y1 - y0 + 1)))


def guarda(f, nome, caixa, area, menos=None):
    """Devolve ao inicio a caixa que para fora de 'area', ou dentro de 'menos' (celulas, pontas inclusas)."""
    retangulo = retangulo_de_celulas(*area)
    excecao = {"fora_do_alcance": retangulo_de_celulas(*menos)} if menos else {}
    f.add("guarda_caixas", 0, 0, nome=nome, caixas=alvo(caixa), alcance=retangulo, lado=retangulo, **excecao)
