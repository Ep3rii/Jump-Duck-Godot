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
      "tapete": o topo da plataforma da saida vira piso com tapete (pedra, linha 11); com
                TAPETE_INICIO, o chao do comeco tambem (o fim da fase anterior, fase7, termina
                no tapete ate a borda);
      "lajes":  fim do brejo -> base da torre (fase3 -> fase4, que COMECA ao ar livre na lama
                com lajes de pedra): lajes de pedra ("TerrenoSeguinte", pedra_solida.tres) na
                lama, celula a celula no MESMO Bayer 4x4 da fase4 (fases_torre._pedra_na_lama),
                cada vez mais ate a borda; a fracao na ultima coluna emenda com a da coluna 0
                da fase4 (ver LAJES_SEGUINTE). O Parallax ganha comeco_seguinte (parallax.gd):
                na placa a paisagem fica igual ao primeiro quadro da fase4;
      "brejo":  transicao GRADUAL fazenda -> brejo (fase1, a fase 2 do jogo). O Terreno continua
                com o tileset de grama (a fase segue sendo FAZENDA para o ambiente.gd). Primeiro
                colunas inteiras vao para a camada solida "TerrenoUmido" (grama_umida_solida.tres),
                em blocos de 2 colunas na ordem de Bayer (manchas de 32 px, cada vez mais; a terra
                dos dois tilesets e quase igual, so o topo muda). Depois a lama do brejo
                ("TerrenoSeguinte", brejo_solida.tres, terra bem mais escura) entra CELULA A
                CELULA em manchas irregulares (entra_mancha: coluna inteira fazia listras e o
                Bayer 4x4 um xadrez de 16 px) e depois inteira. No COMECO, a camada de enfeite
                "ChaoAnterior" continua a estrada do fim da fase anterior e some aos poucos
                (level.gd troca os blocos pela estrada). Colunas em MESCLA_BREJO;
      "nenhum": o chao ja e o da proxima fase (fase2 -> fase3: brejo e brejo); so a paisagem muda;
  - aberturas: celulas tiradas da parede para o pato entrar/sair andando (a Moldura, fora da
    sala, continua segurando o pato).

Uso: python tools/fases/mescla_fim.py [fase ...]
"""
import os
import re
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
#        12 Brejo, 13 Brejo fundo (cadeia do brejo: ver o comeco do parallax.gd)
FASES = {
    "tutorial": (False, 1, 2, ("terra", 302, 310), []),
    # brejo inteiro a partir da coluna 126 (onde a camera para no fim): a ultima tela e so
    # brejo, como o comeco da fase2 (antes 105..135 deixava grama umida na beira da tela)
    "fase1": (True, 2, 12, ("brejo", 100, 126), []),
    "fase2": (True, 12, 13, ("nenhum", 0, 0), []),
    # lajes: fracao (col - 91) / 9 nas colunas 92..99 (0,11 .. 0,89); a fase4 continua com 0,75
    "fase3": (True, 13, 5, ("lajes", 91, 100), []),
    # porta da esquerda com 3 blocos de altura (linhas 33..35), como a da direita da fase7
    "fase8": (True, 10, 11, ("tapete", 38, 47),
              [(0, 33), (0, 34), (0, 35), (47, 9), (47, 10), (47, 11)]),
}
# tipo "tapete": tapete tambem no chao do COMECO (colunas c0..c1 na linha do chao do pato): o fim
# da fase anterior (fase7, fases_torre.vento_forte) termina com o tapete ate a borda
TAPETE_INICIO = {"fase8": (0, 8)}
# piso com tapete (linha 11 do pedra_solida.tres), igual ao gerar.py (Mapa.tapete)
TAPETE_ESQ, TAPETE_MEIO, TAPETE_DIR, TAPETE_LISO = (0, 11), (1, 11), (2, 11), (3, 11)
# tipo "lajes": fase seguinte (que comeca ao ar livre com tema_anterior) e a fracao de pedra da
# coluna 0 dela (fases_torre._pedra_na_lama(0)), para conferir a emenda
LAJES_SEGUINTE = {"fase3": ("fase4", 0.75)}
# tamanho da tela e folga da camera (tela_janela.gd TELA, camera.gd OFF_X), para achar a camera do 1o quadro
TELA_W = 384.0
CAMERA_OFF_X = 2.0
# tipo "brejo": estrada do comeco (inteira antes de e0, some ate e1) e grama umida (comeca em
# u0, inteira de u1 em diante); o brejo usa as colunas de FASES (b0, b1)
MESCLA_BREJO = {"fase1": {"estrada": (9, 17), "umida": (45, 75)}}
# hora e distancia da torre do Parallax principal: as mesmas do tema da fase em parallax.gd
# (Caminho = dia/longe, Brejo = brejo/media, Brejo fundo = brejo/perto), para o comeco da fase
# bater com o fim da anterior
PAISAGEM = {"fase1": (1, 1), "fase2": (5, 2), "fase3": (5, 3)}
UMIDA_TRES = "res://assets/tilesets/grama_umida_solida.tres"
UMIDA_ID = "mescla_umida"
BREJO_TRES = "res://assets/tilesets/brejo_solida.tres"
BREJO_ID = "mescla_brejo"


# Bayer 4x4 (16 degraus) para o quadriculado celula a celula
BAYER4 = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
# alcance da paisagem que muda (parallax.gd 'transicao'), quando o padrao (768) nao serve:
# a fase8 e uma sala de 768x640 que sobe; com 768 a mudanca ja comecaria no ponto inicial
# fase1: campo -> brejo ao longo de quase toda a fase; fase3: a parede da torre so comeca a
# aparecer depois da arena do jacare (o meio da arena fica a 416 px do ponto onde a camera para
# na placa), para nao cobrir a luta de quadriculado
TRANSICAO = {"fase8": 300, "fase1": 1600, "fase3": 400}


def entra_celula(col, lin, c0, c1):
    if col >= c1:
        return True
    if col < c0:
        return False
    avanco = (col - c0 + 1) / float(c1 - c0 + 1)
    return BAYER4[lin % 4][col % 4] / 16.0 < avanco


def _ruido(ix, iy):
    """Valor fixo em [0, 1) por ponto da grade (hash inteiro, sem random)."""
    h = (ix * 374761393 + iy * 668265263) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65536.0


def _ruido_suave(x, y, passo):
    """Ruido de valor interpolado (manchas de ~'passo' celulas)."""
    fx, fy = x / float(passo), y / float(passo)
    ix, iy = int(fx // 1), int(fy // 1)
    tx, ty = fx - ix, fy - iy
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    a = _ruido(ix, iy) + (_ruido(ix + 1, iy) - _ruido(ix, iy)) * tx
    b = _ruido(ix, iy + 1) + (_ruido(ix + 1, iy + 1) - _ruido(ix, iy + 1)) * tx
    return a + (b - a) * ty


def entra_mancha(col, lin, c0, c1):
    """Como entra_celula(), mas a lama entra em MANCHAS irregulares (ruido de valor de ~3
    celulas), nao num xadrez de 16 px: o quadriculado celula a celula com
    a terra escura do brejo ao lado da clara da grama parecia defeito."""
    if col >= c1:
        return True
    if col < c0:
        return False
    avanco = (col - c0 + 1) / float(c1 - c0 + 1)
    limiar = _ruido_suave(col + 0.5, lin + 0.5, 3)
    # o ruido fica quase todo entre 0,1 e 0,9: estica o avanco para cobrir essa faixa
    return limiar < 0.12 + avanco * 0.8


def fracao_lajes(col, c0, c1):
    """Tipo "lajes": fracao de pedra na coluna (0 ate c0, sobe em linha reta ate c1)."""
    return min(1.0, max(0.0, (col - c0) / float(c1 - c0)))


def entra_laje(col, lin, c0, c1):
    """Mesma regra da fase4 (fases_torre.corredor_do_rei): BAYER4[lin % 4][col % 4] / 16 abaixo
    da fracao. Com a largura da sala multipla de 4 as fases ficam em fase no Bayer."""
    return BAYER4[lin % 4][col % 4] / 16.0 < fracao_lajes(col, c0, c1)


def tapete_em(x, x0, x1, ponta_esq=True, ponta_dir=True):
    """Bloco do tapete na coluna x (como gerar.Mapa.tapete)."""
    if x == x0 and ponta_esq:
        return TAPETE_ESQ
    if x == x1 and ponta_dir:
        return TAPETE_DIR
    return TAPETE_LISO if x % 5 == 3 else TAPETE_MEIO


def comeco_da_fase(fase):
    """(anterior_ate, camera x do 1o quadro) da fase que comeca ao ar livre (tema_anterior).
    A camera centra o pato (+ OFF_X), presa na sala (camera.gd _alvo_livre/_fit)."""
    s = cu.ler(fase)
    ate = float(cu.prop(s, "Parallax", "anterior_ate"))
    w, _ = cu.vec(cu.prop(s, "Level", "room_size"))
    m = re.search(r'\[node name="[^"]+" type="Node2D" parent="Jogador"[^\n]*\]\nposition = (Vector2\([^)]*\))', s)
    px = cu.vec(m.group(1))[0]
    cam = min(max(0.0, px + CAMERA_OFF_X - TELA_W / 2.0), max(0.0, w - TELA_W))
    return ate, cam


def entra(col, c0, c1):
    if col >= c1:
        return True
    if col < c0:
        return False
    avanco = (col - c0 + 1) / float(c1 - c0 + 1)
    return BAYER[(col - c0) % 16] / 16.0 < avanco


def entra_par(col, c0, c1):
    """Como entra(), mas em blocos de 2 colunas (manchas de 32 px)."""
    if col >= c1:
        return True
    if col < c0:
        return False
    g = (col - c0) // 2
    avanco = (g + 1) / float((c1 - c0 + 1) // 2)
    return BAYER[g % 16] / 16.0 < avanco


def garante_ext(s, tres, ident):
    if 'id="%s"' % ident in s:
        return s
    linha = '[ext_resource type="TileSet" path="%s" id="%s"]\n' % (tres, ident)
    i = s.index("\n\n", s.index("[ext_resource")) + 1  # fim do bloco de ext_resource
    return s[:i] + linha + s[i:]


def garante_ext_pedra(s):
    return garante_ext(s, PEDRA_TRES, PEDRA_ID)


def tira_ext(s, ident):
    """Tira o ext_resource 'ident' se nada mais usa ExtResource("ident")."""
    if 'ExtResource("%s")' % ident in s:
        return s
    return re.sub(r'\[ext_resource [^\n]*id="%s"\]\n' % re.escape(ident), "", s)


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
    if fase in PAISAGEM:
        s = cu.poe_prop(s, "Parallax", "hora", str(PAISAGEM[fase][0]))
        s = cu.poe_prop(s, "Parallax", "torre_distancia", str(PAISAGEM[fase][1]))
    if fase in LAJES_SEGUINTE:
        # a proxima fase comeca ao ar livre: x na tela da fachada dela no 1o quadro
        ate, cam = comeco_da_fase(LAJES_SEGUINTE[fase][0])
        s = cu.poe_prop(s, "Parallax", "comeco_seguinte", "%.1f" % (ate - cam))
    else:
        s = cu.tira_prop(s, "Parallax", "comeco_seguinte")
    # chao
    m, head, cells = cu.celulas(s)
    _, _, seg_antigo = cu.celulas(s, "TerrenoSeguinte")
    _, _, umida_antiga = cu.celulas(s, "TerrenoUmido")
    cells.update(seg_antigo)  # rodando de novo: devolve ao Terreno antes de refazer
    cells.update(umida_antiga)
    for q in aberturas:
        cells.pop(q, None)
    w, h = cu.vec(cu.prop(s, "Level", "room_size"))
    cols = int(w // 16)
    tset = cu.prop(s, "Terreno", "tile_set")
    if tipo in ("pedra", "lajes"):
        regra = entra_celula if tipo == "pedra" else entra_laje
        if tipo == "lajes":
            seguinte, f0 = LAJES_SEGUINTE[fase]
            assert cols % 4 == 0, "lajes: largura da sala fora do Bayer 4x4 da fase seguinte"
            assert abs(fracao_lajes(cols - 1, c0, c1) - f0) <= 0.25, "lajes: emenda com %s" % seguinte
        seg = {}
        for (x, y), v in list(cells.items()):
            if regra(x, y, c0, c1) and v[2] not in (8, 9):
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
                # a outra ponta sai da sala: so meio (como gerar.Mapa.tapete com ponta_dir=False)
                ax, ay = tapete_em(x, c0, c1, ponta_dir=False)
                cells[(x, topo_y)] = (0, ax, ay, 0)
        if fase in TAPETE_INICIO:
            # chao do pato no comeco: o tapete vem da borda (sem ponta na esquerda)
            i0, i1 = TAPETE_INICIO[fase]
            m_p = re.search(r'\[node name="Player"[^\n]*\]\nposition = (Vector2\([^)]*\))', s)
            lin = int(cu.vec(m_p.group(1))[1] // 16)
            for x in range(i0, i1 + 1):
                assert (x, lin) in cells and (x, lin - 1) not in cells, "tapete do comeco sem chao"
                ax, ay = tapete_em(x, i0, i1, ponta_esq=False)
                cells[(x, lin)] = (0, ax, ay, 0)
        s = cu.troca_celulas(s, "Terreno", head, cells)
        s = cu.tira_no(s, "TerrenoSeguinte")
        s = cu.tira_no(s, "ChaoSeguinte")
    elif tipo == "brejo":
        s = mescla_brejo(s, fase, head, cells, c0, c1, cols, tset)
    elif tipo == "nenhum":
        s = cu.troca_celulas(s, "Terreno", head, cells)
        for nome in ("TerrenoSeguinte", "ChaoSeguinte", "ChaoAnterior"):
            s = cu.tira_no(s, nome)
    if tipo != "brejo":
        s = cu.tira_no(s, "TerrenoUmido")
        s = cu.tira_no(s, "ChaoAnterior")
        for ident in (UMIDA_ID, BREJO_ID, PEDRA_ID):
            s = tira_ext(s, ident)
    cu.gravar(fase, s)
    print(fase, "ok:", tipo, c0, "..", c1)


def _estrada_em(cells, cols, x, y):
    """Bloco de topo de chao (com vizinhos dos lados) que pode levar a estrada por cima."""
    topo = (x, y - 1) not in cells
    lados = (x - 1, y) in cells and (x + 1, y) in cells or x in (0, cols - 1)
    return topo and lados and cells[(x, y)][2] not in (8, 9)


def mescla_brejo(s, fase, head, cells, b0, b1, cols, tset):
    """Tipo "brejo" (ver o comeco do arquivo): grama -> grama umida -> brejo, coluna a coluna."""
    cfg = MESCLA_BREJO[fase]
    u0, u1 = cfg["umida"]
    e0, e1 = cfg["estrada"]
    umida, brejo = {}, {}
    for (x, y), v in list(cells.items()):
        if v[2] in (8, 9):
            continue  # pontes/troncos e escadas ficam no Terreno
        if entra_mancha(x, y, b0, b1):
            brejo[(x, y)] = (0, 1, 3, 0)  # bloco cheio; o auto-tile do level.gd escolhe o desenho
            del cells[(x, y)]
        elif entra_par(x, u0, u1):
            umida[(x, y)] = (0, 1, 3, 0)
            del cells[(x, y)]
    s = cu.troca_celulas(s, "Terreno", head, cells)
    s = garante_ext(s, UMIDA_TRES, UMIDA_ID)
    s = garante_ext(s, BREJO_TRES, BREJO_ID)
    s = cu.tira_no(s, "ChaoSeguinte")
    s = poe_camada(s, "TerrenoUmido", "Terreno",
                   '[node name="TerrenoUmido" type="TileMapLayer" parent="." groups=["solid_tiles"]]',
                   ["z_index = -800", 'tile_map_data = PackedByteArray("%s")' % cu.empacota(head, umida),
                    'tile_set = ExtResource("%s")' % UMIDA_ID])
    s = poe_camada(s, "TerrenoSeguinte", "TerrenoUmido",
                   '[node name="TerrenoSeguinte" type="TileMapLayer" parent="." groups=["solid_tiles"]]',
                   ["z_index = -800", 'tile_map_data = PackedByteArray("%s")' % cu.empacota(head, brejo),
                    'tile_set = ExtResource("%s")' % BREJO_ID])
    # estrada do comeco: a mesma do fim da fase anterior, sumindo (o contrario do "terra")
    enfeite = {}
    for (x, y) in cells:
        if x < cols and not entra(x, e0, e1) and _estrada_em(cells, cols, x, y):
            ax, ay = TERRA[(x * 5 + y * 3) % len(TERRA)]
            enfeite[(x, y)] = (0, ax, ay, 0)
    s = poe_camada(s, "ChaoAnterior", "TerrenoSeguinte",
                   '[node name="ChaoAnterior" type="TileMapLayer" parent="."]',
                   ["z_index = -799", 'tile_map_data = PackedByteArray("%s")' % cu.empacota(head, enfeite),
                    "tile_set = %s" % tset])
    return s


if __name__ == "__main__":
    for f in (sys.argv[1:] or list(FASES)):
        mescla(f)
