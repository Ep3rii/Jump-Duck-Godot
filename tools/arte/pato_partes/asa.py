"""Pulo na grade de 32: subida, apice e queda com a asinha nas costas. A asa escolhida (variante
"AC") e pequena e so aparece quando bate; fica separada do corpo por cores leves (sombra
cinza-clara embaixo dela e um tom quase branco na parte de baixo), com contorno escuro so na
borda de fora."""
from pato_partes.corrida import run_frame
from pato_partes.cores import OUTLINE, VIZINHOS_4, WHITE, WHITE_SET, WING_LIGHT, WING_SHADOW
from pato_partes.limpeza import clean_feet_outline, thin_blocks_area

# poligonos da asa presa no ombro, por variante: dobrada no flanco, meio aberta, levantada
WING_VARIANTS = {
    # A: pequena e arredondada
    "A": {
        "dobrada": [(15, 15), (14, 17), (9, 18), (6, 17), (8, 15), (12, 14)],
        "meia": [(15, 15), (13, 17), (8, 16), (4, 13), (7, 12), (12, 13)],
        "alta": [(15, 15), (13, 17), (11, 16), (8, 11), (8, 8), (11, 9), (13, 12)],
    },
    # B: com tres penas na ponta (borda de tras recortada)
    "B": {
        "dobrada": [(16, 14), (15, 17), (10, 19), (8, 18), (6, 19), (5, 17), (3, 17), (6, 15), (11, 13)],
        "meia": [(16, 14), (14, 17), (8, 16), (5, 16), (4, 14), (1, 13), (2, 11), (5, 11), (11, 12)],
        "alta": [(16, 14), (14, 17), (11, 15), (8, 11), (6, 11), (6, 8), (4, 6), (6, 4), (9, 5), (13, 10)],
    },
    # C: a asa da versao 3, mas sem a asa dobrada (corpo limpo como o original)
    "C": {
        "dobrada": None,
        "meia": [(16, 14), (14, 17), (7, 16), (1, 12), (4, 11), (11, 12)],
        "alta": [(16, 14), (14, 17), (11, 15), (7, 9), (6, 4), (9, 5), (13, 10)],
    },
}
# escolhida: asa pequena (A) que so aparece quando bate (C); fechada, o corpo fica limpo
WING_VARIANTS["AC"] = {
    "dobrada": None,
    "meia": WING_VARIANTS["A"]["meia"],
    "alta": WING_VARIANTS["A"]["alta"],
}

# (pernas (dx_frente, ergue_frente, dx_tras, ergue_tras), balanco, asa)
# subindo (4, para no ultimo): impulso -> encolhendo -> encolhido
JUMP3 = [((2, 1, -4, 0), 0, "dobrada"),
         ((2, 2, -3, 1), 0, "dobrada"),
         ((2, 3, -2, 3), 0, "dobrada"),
         ((2, 4, -2, 4), 0, "dobrada")]
# apice (2, para no ultimo): asa bate e os pes comecam a descer. O pato ja ocupa a grade inteira:
# subir o corpo corta a cabeca, entao o corpo fica no lugar.
APEX3 = [((2, 3, -2, 3), 0, "meia"),
         ((2, 2, -2, 1), 0, "alta")]


def add_wing3(cv, pose, formas):
    """Asa sem linha escura por dentro: onde a asa fica sobre o corpo, a separacao e feita com
    cores leves. O contorno escuro so aparece na borda de fora (asa sobre o vazio)."""
    if pose is None:
        return cv
    w = set(cv.mask_poly(formas[pose]))
    cy = sum(y for _, y in w) / len(w)
    ring = {(x + dx, y + dy) for (x, y) in w for dx, dy in VIZINHOS_4
            if (x + dx, y + dy) not in w and 0 <= x + dx < 32 and 0 <= y + dy < 32}
    for (x, y) in ring:
        c = cv.px[y][x]
        if c is None:
            cv.px[y][x] = OUTLINE                      # borda de fora
        elif c in WHITE_SET and y > cy:
            cv.px[y][x] = WING_SHADOW                  # sombra embaixo da asa
        # em cima/dos lados sobre o corpo: nada (o tom da asa ja demarca)
    bottom = max(y for _, y in w)
    for (x, y) in w:
        cv.px[y][x] = WING_LIGHT if y >= bottom - 1 else WHITE
    return cv


def air3(body, legs, bob, wing, formas):
    dxf, lf, dxb, lb = legs
    cv = run_frame(body, (dxf, lf, dxb, lb, bob))
    cv = add_wing3(cv, wing, formas)
    cv = clean_feet_outline(cv)
    return thin_blocks_area(cv, 2, 22, 0, 17)


def air_variant(body, legs, bob, wing, variant):
    """Quadro no ar com a asa da variante; a pose que a variante nao tem fica sem asa."""
    shapes = WING_VARIANTS[variant]
    formas = {k: v for k, v in shapes.items() if v is not None}
    w = wing if (wing is None or shapes.get(wing) is not None) else None
    return air3(body, legs, bob, w, formas)
