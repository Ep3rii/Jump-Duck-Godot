"""Coragem (fim da cutscene inicial): agacha, estica o peito, olha para o alto, ergue a asa e
franze a sobrancelha (2 px de contorno acima do olho). Toca uma vez e segura a pose final."""
from pato16_partes.cores import BRANCO, CONT, MERGULHO_COR
from pato16_partes.grade import copia, move, olhos16, tapa_furos
from pato16_partes.olhar import olhar_pose
from pato16_partes.parado import base_parado

CORAGEM_ASA = {  # asa erguida sobre as costas (linha: (x0, pixels)); a linha 6 vira o encaixe
    "alta": {2: (3, "AA"), 3: (2, "ABBA"), 4: (2, "ABBBA"), 5: (2, "ABBBA"), 6: (3, "BBB")},
    "baixa": {3: (3, "AA"), 4: (2, "ABBA"), 5: (2, "ABBBA"), 6: (3, "BBB")},
}
CORAGEM_SEQ = "bbcccTTWTTWTTTTT"


def sobrancelha(cv):
    out = copia(cv)
    olho = olhos16(cv)
    if not olho:
        return out
    x, y = olho[0]
    for xx in (x - 1, x):
        if out.px[y - 1][xx] == BRANCO:
            out.px[y - 1][xx] = CONT
    return out


def com_asa(cv, tipo):
    out = copia(cv)
    pixels = ((y, x0 + i, ch) for y, (x0, linha) in CORAGEM_ASA[tipo].items() for i, ch in enumerate(linha))
    for y, x, ch in pixels:
        out.px[y][x] = MERGULHO_COR[ch]
    return out


def coragem():
    base = sobrancelha(base_parado())
    agacha = move(base, 0, 16, 0, 12, 0, 1)
    tapa_furos(agacha)
    alto = sobrancelha(olhar_pose("cima_meio"))
    poses = {"b": base, "c": agacha, "T": com_asa(alto, "baixa"), "W": com_asa(alto, "alta")}
    return [copia(poses[c]) for c in CORAGEM_SEQ]
