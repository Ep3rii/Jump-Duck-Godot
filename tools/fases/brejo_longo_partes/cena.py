"""O texto inteiro de scenes/fase2.tscn a partir das tabelas."""
from brejo_longo_partes import objetos, relevo
from brejo_longo_partes.relevo import T
from brejo_longo_partes.terreno import monta_fundo_do_arco, monta_paredoes
from fase1_longa_partes.texto_cena import pos
from fase_longa_partes.montador import Montador

TEMA_BREJO = 3
FUNDO_SOBE = 5  # blocos: os montes na altura da linha d'agua
Z_FUNDO_DO_ARCO = -985
TOM_DO_ARCO = (0.6, 0.56, 0.62)
CENAS = ("coluna_de_bolhas", "canoa", "porta", "chave")
CAMERA_Y = -16.0  # mostra a agua embaixo do pato


def _bolhas_canoa_e_portao(m):
    for nome, coluna, altura, blocos in relevo.BOLHAS:
        m.poe("Mecanicas", "coluna_de_bolhas", nome, coluna * T, relevo.pe(altura), [("tiles_h", blocos)])
    nome, coluna, lago = relevo.CANOA
    margens = next((c0, c1 + 1) for no, c0, c1 in relevo.LAGOS if no == lago)
    m.cena.no(nome, None, "Mecanicas", "cena_canoa", props=[
        ("position", pos(coluna * T, relevo.pe(0))), ("margens", pos(margens[0] * T, margens[1] * T))])
    m.poe("Mecanicas", "porta", "PortaoDaAldeia", relevo.PORTAO * T, relevo.pe(relevo.altura_em(relevo.PORTAO)), [("trancada", True)])


def monta_cena(antiga, celulas):
    """'antiga': a cena atual (so os unique_id dos nos que continuam)."""
    m = Montador("fase2", relevo, objetos, antiga, CENAS)
    m.cabecalho()
    m.level_e_fundo(TEMA_BREJO, FUNDO_SOBE, CAMERA_Y)
    m.parede_do_fundo("FundoDoArco", monta_fundo_do_arco(), "lama", Z_FUNDO_DO_ARCO, TOM_DO_ARCO)
    m.camada("Terreno", celulas, "lama", -800)
    # na frente da agua (-480), senao a linha d'agua passaria por cima das paredes
    m.camada("ParedoesDoCanal", monta_paredoes(), "lama", -470)
    m.agua_e_decoracao()
    m.mecanicas()
    _bolhas_canoa_e_portao(m)
    m.itens()
    coluna, altura = objetos.CHAVE
    m.poe("Itens", "chave", "ChaveDaAldeia", m.x(coluna), relevo.pe(altura))
    m.entidades()
    m.sapo(*objetos.SAPO)
    m.pato_e_camera()
    return m.texto()
