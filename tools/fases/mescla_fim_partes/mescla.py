"""mescla(fase): placa de saida, entrada andando, paisagem e chao do fim de uma fase feita a mao
(ver a docstring do mescla_fim.py)."""
import cena_util as cu
from mescla_fim_partes.chao import (chao_brejo, chao_lajes, chao_nenhum, chao_pedra, chao_tapete,
                                    chao_terra)
from mescla_fim_partes.config import (BREJO_ID, FASES, LAJES_SEGUINTE, PAISAGEM, PEDRA_ID,
                                      TRANSICAO, UMIDA_ID)
from mescla_fim_partes.texto_cena import comeco_da_fase, tira_ext

# tipo do chao -> funcao que refaz o chao do fim (mesma assinatura em mescla_fim_partes.chao)
CHAO_POR_TIPO = {"pedra": chao_pedra, "lajes": chao_lajes, "terra": chao_terra,
                 "tapete": chao_tapete, "brejo": chao_brejo, "nenhum": chao_nenhum}


def _placa_e_entrada(s, entrada):
    s = cu.tira_prop(s, "Saida", "portal")
    s = cu.tira_no(s, "SetaSaida")
    s = cu.tira_prop(s, "Level", "portal_inicio")
    if entrada:
        s = cu.poe_prop(s, "Level", "entrada_andando", "true")
    return s


def _paisagem(s, fase, tema, seguinte):
    s = cu.poe_prop(s, "Parallax", "tema", str(tema))
    s = cu.poe_prop(s, "Parallax", "tema_seguinte", str(seguinte))
    if fase in TRANSICAO:
        s = cu.poe_prop(s, "Parallax", "transicao", "%.1f" % TRANSICAO[fase])
    if fase in PAISAGEM:
        s = cu.poe_prop(s, "Parallax", "hora", str(PAISAGEM[fase][0]))
        s = cu.poe_prop(s, "Parallax", "torre_distancia", str(PAISAGEM[fase][1]))
    if fase not in LAJES_SEGUINTE:
        return cu.tira_prop(s, "Parallax", "comeco_seguinte")
    # a proxima fase comeca ao ar livre: x na tela da fachada dela no 1o quadro
    ate, cam = comeco_da_fase(LAJES_SEGUINTE[fase][0])
    return cu.poe_prop(s, "Parallax", "comeco_seguinte", "%.1f" % (ate - cam))


def _celulas_do_chao(s, aberturas):
    """(cabecalho, celulas) do Terreno com as camadas de mescla devolvidas e sem as aberturas."""
    _, head, cells = cu.celulas(s)
    _, _, seg_antigo = cu.celulas(s, "TerrenoSeguinte")
    _, _, umida_antiga = cu.celulas(s, "TerrenoUmido")
    cells.update(seg_antigo)  # rodando de novo: devolve ao Terreno antes de refazer
    cells.update(umida_antiga)
    for q in aberturas:
        cells.pop(q, None)
    return head, cells


def _tira_camadas_de_mescla(s):
    s = cu.tira_no(s, "TerrenoUmido")
    s = cu.tira_no(s, "ChaoAnterior")
    for ident in (UMIDA_ID, BREJO_ID, PEDRA_ID):
        s = tira_ext(s, ident)
    return s


def mescla(fase):
    entrada, tema, seguinte, (tipo, c0, c1), aberturas = FASES[fase]
    s = cu.ler(fase)
    s = _placa_e_entrada(s, entrada)
    s = _paisagem(s, fase, tema, seguinte)
    head, cells = _celulas_do_chao(s, aberturas)
    w, h = cu.vec(cu.prop(s, "Level", "room_size"))
    cols = int(w // 16)
    tset = cu.prop(s, "Terreno", "tile_set")
    if tipo in CHAO_POR_TIPO:
        s = CHAO_POR_TIPO[tipo](s, fase, head, cells, c0, c1, cols, tset)
    if tipo != "brejo":
        s = _tira_camadas_de_mescla(s)
    cu.gravar(fase, s)
    print(fase, "ok:", tipo, c0, "..", c1)
