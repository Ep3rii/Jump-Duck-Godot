"""O texto inteiro de scenes/fase2.tscn a partir das tabelas."""
from brejo_longo_partes import objetos, relevo
from brejo_longo_partes.terreno import monta_paredoes
from fase_longa_partes.montador import Montador

TEMA_BREJO = 3
FUNDO_SOBE = 5  # blocos: os montes na altura da linha d'agua
CAMERA_Y = -16.0  # mostra a agua embaixo do pato


def monta_cena(antiga, celulas):
    """'antiga': a cena atual (so os unique_id dos nos que continuam)."""
    m = Montador("fase2", relevo, objetos, antiga)
    m.cabecalho()
    m.level_e_fundo(TEMA_BREJO, FUNDO_SOBE, CAMERA_Y)
    m.camada("Terreno", celulas, "lama", -800)
    # na frente da agua (-480), senao a linha d'agua passaria por cima das paredes
    m.camada("ParedoesDoCanal", monta_paredoes(), "lama", -470)
    m.agua_e_decoracao()
    m.mecanicas()
    m.itens()
    m.entidades()
    m.sapo(*objetos.SAPO)
    m.pato_e_camera()
    return m.texto()
