"""Fim de fase nas cenas feitas a mao (as que o gerar.py nao grava): tutorial, fase1, fase2,
fase3 e fase8. Idempotente (pode rodar de novo).

Para cada fase:
  - Saida vira a PLACA COM SETA (saida.gd): tira o "portal" antigo; some a decoracao SetaSaida
    (a placa agora e a propria saida);
  - Level: tira portal_inicio e liga entrada_andando (o pato entra andando pela borda);
  - Parallax: tema (pecas da propria fase) e tema_seguinte (paisagem que muda no fim);
  - chao do fim se mescla com o da proxima fase:
      "pedra":  as ultimas colunas do Terreno passam para a camada solida "TerrenoSeguinte"
                (pedra_solida.tres), em quadriculado CELULA A CELULA (Bayer 4x4: cada vez mais
                pedra conforme a coluna avanca, sem listras verticais) e depois inteiras;
      "terra":  camada de enfeite "ChaoSeguinte" (nao solida, por cima do Terreno) no topo do
                chao, em quadriculado; level.gd troca os blocos pelos de topo de terra batida
                (cenario/estrada.png, tools/arte/revisao_16_estrada.py) e tira os tufos do
                ambiente de cima dela;
      "tapete": o topo da plataforma da saida vira piso com tapete (pedra, linha 11);
  - aberturas: celulas tiradas da parede para o pato entrar/sair andando (a Moldura, fora da
    sala, continua segurando o pato).

Uso: python tools/fases/mescla_fim.py [fase ...]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cena_util as cu  # noqa: E402

PEDRA_TRES = "res://assets/tilesets/pedra_solida.tres"
PEDRA_ID = "mescla_pedra"
# ordem de Bayer 1D (16 degraus): a coluna entra quando o limiar fica abaixo do avanco
BAYER = [0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15]
TERRA = [(1, 3), (1, 5), (2, 5), (1, 3), (0, 5), (1, 3), (3, 5)]  # blocos de terra (grama)

# fase: entrada andando, tema, tema seguinte, (tipo do chao, coluna onde a mescla comeca,
# coluna onde fica inteira), aberturas [(coluna, linha)]
# Temas (parallax.gd): 1 Fazenda, 2 Caminho, 3 Lago, 4 Pantano, 5 Base da torre, 10 Poco, 11 Topo
FASES = {
    "tutorial": (False, 1, 2, ("terra", 104, 112), []),
    "fase1": (True, 2, 3, ("terra", 134, 143), []),
    "fase2": (True, 3, 4, ("terra", 104, 113), []),
    "fase3": (True, 4, 5, ("pedra", 85, 92), []),
    "fase8": (True, 10, 11, ("tapete", 38, 47), [(0, 34), (0, 35), (47, 9), (47, 10), (47, 11)]),
}


# Bayer 4x4 (16 degraus) para o quadriculado celula a celula
BAYER4 = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
# alcance da paisagem que muda (parallax.gd 'transicao'), quando o padrao (768) nao serve:
# a fase8 e uma sala de 768x640 que sobe; com 768 a mudanca ja comecaria no ponto inicial
TRANSICAO = {"fase8": 300}


def entra_celula(col, lin, c0, c1):
    if col >= c1:
        return True
    if col < c0:
        return False
    avanco = (col - c0 + 1) / float(c1 - c0 + 1)
    return BAYER4[lin % 4][col % 4] / 16.0 < avanco


def entra(col, c0, c1):
    if col >= c1:
        return True
    if col < c0:
        return False
    avanco = (col - c0 + 1) / float(c1 - c0 + 1)
    return BAYER[(col - c0) % 16] / 16.0 < avanco


def garante_ext_pedra(s):
    if PEDRA_ID in s:
        return s
    linha = '[ext_resource type="TileSet" path="%s" id="%s"]\n' % (PEDRA_TRES, PEDRA_ID)
    i = s.index("\n\n", s.index("[ext_resource")) + 1  # fim do bloco de ext_resource
    return s[:i] + linha + s[i:]


def poe_camada(s, nome, depois_de, cabecalho, props):
    """Cria (ou recria) o no TileMapLayer 'nome' logo depois do no 'depois_de'."""
    s = cu.tira_no(s, nome)
    m = cu.corpo(s, depois_de)
    # o corpo do no termina em fim de linha e o texto seguinte comeca com a linha em branco
    bloco = cu.NL + cabecalho + cu.NL + "".join(p + cu.NL for p in props)
    fim = m.end(2)
    return s[:fim] + bloco + s[fim:]


def mescla(fase):
    entrada, tema, seguinte, (tipo, c0, c1), aberturas = FASES[fase]
    s = cu.ler(fase)
    # placa de saida e entrada andando
    s = cu.tira_prop(s, "Saida", "portal")
    s = cu.tira_no(s, "SetaSaida")
    s = cu.tira_prop(s, "Level", "portal_inicio")
    if entrada:
        s = cu.poe_prop(s, "Level", "entrada_andando", "true")
    # paisagem
    s = cu.poe_prop(s, "Parallax", "tema", str(tema))
    s = cu.poe_prop(s, "Parallax", "tema_seguinte", str(seguinte))
    if fase in TRANSICAO:
        s = cu.poe_prop(s, "Parallax", "transicao", "%.1f" % TRANSICAO[fase])
    # chao
    m, head, cells = cu.celulas(s)
    _, _, seg_antigo = cu.celulas(s, "TerrenoSeguinte")
    cells.update(seg_antigo)  # rodando de novo: devolve ao Terreno antes de refazer
    for q in aberturas:
        cells.pop(q, None)
    w, h = cu.vec(cu.prop(s, "Level", "room_size"))
    cols = int(w // 16)
    tset = cu.prop(s, "Terreno", "tile_set")
    if tipo == "pedra":
        seg = {}
        for (x, y), v in list(cells.items()):
            if entra_celula(x, y, c0, c1) and v[2] not in (8, 9):
                seg[(x, y)] = (0, 1, 3, 0)  # bloco cheio de pedra; o auto-tile escolhe o desenho
                del cells[(x, y)]
        s = cu.troca_celulas(s, "Terreno", head, cells)
        s = garante_ext_pedra(s)
        s = poe_camada(s, "TerrenoSeguinte", "Terreno",
                       '[node name="TerrenoSeguinte" type="TileMapLayer" parent="." groups=["solid_tiles"]]',
                       ["z_index = -800", 'tile_map_data = PackedByteArray("%s")' % cu.empacota(head, seg),
                        'tile_set = ExtResource("%s")' % PEDRA_ID])
        s = cu.tira_no(s, "ChaoSeguinte")
    elif tipo == "terra":
        s = cu.troca_celulas(s, "Terreno", head, cells)
        enfeite = {}
        for (x, y) in cells:
            if not entra(x, c0, c1) or x >= cols:
                continue
            topo = (x, y - 1) not in cells
            lados = (x - 1, y) in cells and (x + 1, y) in cells or x in (0, cols - 1)
            if topo and lados and cells[(x, y)][2] not in (8, 9):
                ax, ay = TERRA[(x * 5 + y * 3) % len(TERRA)]
                enfeite[(x, y)] = (0, ax, ay, 0)
        s = cu.tira_no(s, "TerrenoSeguinte")
        s = poe_camada(s, "ChaoSeguinte", "Terreno",
                       '[node name="ChaoSeguinte" type="TileMapLayer" parent="."]',
                       ["z_index = -799", 'tile_map_data = PackedByteArray("%s")' % cu.empacota(head, enfeite),
                        "tile_set = %s" % tset])
    elif tipo == "tapete":
        topo_y = int(cu.vec(cu.prop(s, "Saida", "position"))[1] // 16)  # chao da placa
        assert (c0, topo_y) in cells and (c0, topo_y - 1) not in cells, "plataforma do tapete?"
        for x in range(c0, c1 + 1):
            if (x, topo_y) in cells:
                ponta = 0 if x == c0 else 1  # a outra ponta sai da sala: so meio
                cells[(x, topo_y)] = (0, ponta, 11, 0)
        s = cu.troca_celulas(s, "Terreno", head, cells)
        s = cu.tira_no(s, "TerrenoSeguinte")
        s = cu.tira_no(s, "ChaoSeguinte")
    cu.gravar(fase, s)
    print(fase, "ok:", tipo, c0, "..", c1)


if __name__ == "__main__":
    for f in (sys.argv[1:] or list(FASES)):
        mescla(f)
