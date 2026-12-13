"""Monta o mapa da aventura camada por camada, de tras para a frente."""
from pixelkit.canvas import Canvas
from revisao_38_mapa_aventura_partes import brejo, enfeites, terreno
from revisao_38_mapa_aventura_partes.fazenda import camada_da_fazenda
from revisao_38_mapa_aventura_partes.medidas import AREA_LOGO, COR, TOPO_FAIXA_BAIXO
from revisao_38_mapa_aventura_partes.papel import cola_camada, folha_de_pergaminho
from revisao_38_mapa_aventura_partes.torre import camada_da_torre
from revisao_38_mapa_aventura_partes.trilha import pinta_pontinhos, posicoes_dos_pontinhos


def _chao_completo() -> Canvas:
    """Chao com campos, estrada, riacho, brejo e lago (tudo dentro do contorno do chao)."""
    chao = terreno.camada_do_chao()
    terreno.pinta_campos(chao)
    terreno.pinta_riacho(chao)
    brejo.escurece_brejo(chao)
    brejo.pinta_pocas(chao)
    brejo.pinta_lago(chao)
    terreno.pinta_estrada(chao)
    brejo.pinta_taboas(chao)
    return chao


def monta_mapa() -> tuple[Canvas, list[tuple[int, int]]]:
    """(mapa 320x180 opaco, cantos dos pontinhos da trilha)."""
    folha = folha_de_pergaminho()
    enfeites.pinta_poente(folha)
    for camada in (enfeites.camada_do_ceu(), enfeites.camada_da_rosa_dos_ventos(),
                   enfeites.camada_das_arvores(), _chao_completo(), camada_da_fazenda(),
                   camada_da_torre()):
        cola_camada(folha, camada)
    pontinhos = posicoes_dos_pontinhos()
    pinta_pontinhos(folha, pontinhos)
    _confere_reservas(folha)
    return folha, pontinhos


def _confere_reservas(folha: Canvas) -> None:
    """O logo e a faixa de baixo sao do jogo: ali so pode haver papel (e a moldura)."""
    papel = {COR["papel"], COR["papel_mancha"], COR["papel_borda"], COR["papel_queimado"], COR["moldura"]}
    x0, y0, x1, y1 = AREA_LOGO
    invadidos = [(x, y) for y in range(y0, y1) for x in range(x0, x1) if folha.get(x, y) not in papel]
    invadidos += [(x, y) for y in range(TOPO_FAIXA_BAIXO, folha.h) for x in range(folha.w)
                  if folha.get(x, y) not in papel]
    if invadidos:
        raise ValueError("desenho invadiu a area do logo ou a faixa de baixo: %d px, ex. %s"
                         % (len(invadidos), invadidos[:5]))
