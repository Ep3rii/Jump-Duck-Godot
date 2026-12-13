"""Personagens no por do sol: pato, Pata, casal, flor e buques repintados por degrau."""
import os

from PIL import Image

from revisao_08_cutscene_partes.imagens import tira_img
from revisao_08_cutscene_partes.repintura import DEGRAUS, cores_hex, empilha, repinta

# ---- personagens no por do sol: pato, Pata, casal, flor e buques repintados por degrau, por
# UMA tabela de cores da paleta (LUZ_PERSONAGEM; a mesma cor vira a mesma cor em todos). A luz
# quente pega primeiro nos brancos e cinzas (degraus 1 a 3: dourado, laranja, rosado); as cores
# fortes so escurecem um tom no crepusculo (4) e mais um na noite (5). Os contornos de familia
# nao mudam: a silhueta fica igual em todos os degraus. Degrau 0 = as cores originais.
CONTORNOS = {"262b44", "3e2731", "193c3e", "181425"}
LUZ_PERSONAGEM = {
    # corpo dos patos, papel do buque
    "ffffff": ["ffffff", "ead4aa", "e8b796", "e8b796", "c0cbdc", "8b9bb4"],
    "c0cbdc": ["c0cbdc", "e4a672", "c28569", "c28569", "8b9bb4", "5a6988"],
    "8b9bb4": ["8b9bb4", "8b9bb4", "8b9bb4", "8b9bb4", "5a6988", "3a4466"],
    "e8b796": ["e8b796", "e8b796", "e4a672", "e4a672", "c28569", "68386c"],
    "c28569": ["c28569", "c28569", "b86f50", "b86f50", "733e39", "733e39"],
    # bico, pes, miolo das flores
    "fee761": ["fee761", "fee761", "feae34", "feae34", "e4a672", "b86f50"],
    "feae34": ["feae34", "feae34", "f77622", "f77622", "d77643", "b86f50"],
    "f77622": ["f77622", "f77622", "d77643", "d77643", "be4a2f", "733e39"],
    "be4a2f": ["be4a2f", "be4a2f", "be4a2f", "be4a2f", "733e39", "3e2731"],
    # laco, bochecha, petalas
    "ff0044": ["ff0044", "ff0044", "ff0044", "ff0044", "e43b44", "a22633"],
    "e43b44": ["e43b44", "e43b44", "e43b44", "e43b44", "a22633", "68386c"],
    "a22633": ["a22633", "a22633", "a22633", "a22633", "733e39", "3e2731"],
    "f6757a": ["f6757a", "f6757a", "f6757a", "f6757a", "b55088", "68386c"],
    "b55088": ["b55088", "b55088", "b55088", "b55088", "68386c", "3a4466"],
    "68386c": ["68386c", "68386c", "68386c", "68386c", "3a4466", "262b44"],
    "2ce8f5": ["2ce8f5", "2ce8f5", "2ce8f5", "2ce8f5", "0099db", "124e89"],
    "0099db": ["0099db", "0099db", "0099db", "0099db", "124e89", "3a4466"],
    "124e89": ["124e89", "124e89", "124e89", "124e89", "3a4466", "262b44"],
    # folhas e caules
    "63c74d": ["63c74d", "63c74d", "63c74d", "3e8948", "3e8948", "265c42"],
    "3e8948": ["3e8948", "3e8948", "3e8948", "265c42", "265c42", "193c3e"],
    "265c42": ["265c42", "265c42", "265c42", "265c42", "193c3e", "193c3e"],
}
PERSONAGENS_POENTE = ["pata", "casal_final", "pato_parado", "pato_correndo", "pato_entrega",
                      "flor_unica", "buque_pequeno", "buque_grande"]


def luz_cor(hexcor, k):
    if hexcor in CONTORNOS or hexcor not in LUZ_PERSONAGEM:
        return hexcor
    return LUZ_PERSONAGEM[hexcor][k]


def personagem_poente(im):
    """Tira original -> 6 degraus empilhados (linha k = degrau k)."""
    return empilha([repinta(im, lambda h, k=k: luz_cor(h, k)) for k in range(DEGRAUS)])


def poente_personagens(p, arte):
    """As pecas novas saem do desenho deste script; as dos outros lotes (pato_*, buque_grande)
    dos PNG atuais: se o lote do pato refizer pato_parado/correndo/entrega, rode de novo."""
    out = {}
    for nome in PERSONAGENS_POENTE:
        if nome in p:
            im = tira_img(p[nome])
        elif os.path.exists(os.path.join(arte, nome + ".png")):
            im = Image.open(os.path.join(arte, nome + ".png")).convert("RGBA")
        else:
            print("  aviso: %s.png nao existe; sem %s_poente" % (nome, nome))
            continue
        falta = cores_hex(im) - set(LUZ_PERSONAGEM) - CONTORNOS
        if falta:
            print("  aviso: %s tem cores sem troca (ficam iguais): %s" % (nome, sorted(falta)))
        out[nome + "_poente"] = personagem_poente(im)
    return out
