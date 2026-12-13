"""Poses com flores (lotes 8 e 10): oferece a flor, pega a flor do chao e entrega o buque."""
from revisao_01_pato_partes.asas import ASAS
from revisao_01_pato_partes.boneco import pato
from revisao_01_pato_partes.cores import AMAR, AMAR_CL, B, FOLHA_CONT, N, ROSA, VERDE, VERDE_ESC, VERM, c
from revisao_01_pato_partes.grade16 import mapa_pts, pinta
from revisao_01_pato_partes.pose import FR, P


FLOR_CORES = {"r": ROSA, "v": VERM, "y": AMAR, "g": VERDE, "k": VERDE_ESC, "c": FOLHA_CONT,
              "o": c("3e2731"), "w": B, "l": AMAR_CL}
FLOR = ["oro", "ryr", "oro"]   # cabeca da flor (3x3) com contorno escuro nos cantos


def flor_pts(x, y, haste=2, cor="r"):
    """Flor pequena: cabeca 3x3 em (x, y) (canto de cima) e haste verde de 'haste' px."""
    linhas = [s.replace("r", cor) for s in FLOR]
    pts = mapa_pts(x, y, linhas, FLOR_CORES)
    for k in range(haste):
        pts.append((x + 1, y + 3 + k, VERDE_ESC))
    return pts


def flor_deitada(x, y, haste=2, cor="r"):
    """Flor na horizontal (segurada pela asa): cabeca 3x3 em (x, y), haste para a esquerda."""
    linhas = [s.replace("r", cor) for s in FLOR]
    pts = mapa_pts(x, y, linhas, FLOR_CORES)
    for k in range(1, haste + 1):
        pts.append((x - k, y + 1, VERDE_ESC))
    return pts


def flor_pendurada(x, y, cor="r"):
    """Flor presa no bico: haste de 1 px em (x+1, y) e a cabeca 3x3 embaixo."""
    linhas = [s.replace("r", cor) for s in FLOR]
    return [(x + 1, y, VERDE_ESC)] + mapa_pts(x, y + 1, linhas, FLOR_CORES)


OFERECE = dict(
    ext=[0, 1, 2, 3, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4],
    tremor=[0, 1, 0, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0, 0, 1, 0],
    olh=["o", "o", "o", "o", "o", "o", "meio", "p", "meio", "o", "o", "o", "o", "o", "meio", "o"],
    cau=["n", "c", "c", "n", "c", "cc", "cc", "c", "cc", "cc", "cc", "c", "n", "b", "b", "b"],
    hy=[0, 0, 0, 1, 2, 2, 2, 1, 0, 1, 1, 0, 0, 1, 2, 2],
)


def oferece_flor(par=None):
    # estende a asa para a frente com a flor na ponta (a flor fica embaixo do bico), olha, pisca
    # timido e segura com a asa tremendo de leve; enquanto segura, a cabeca inclina devagar, a
    # cauda abana e a flor treme, sempre com alguma parte em outra posicao.
    par = par or OFERECE
    ext, tremor, olh, cau, hy = par["ext"], par["tremor"], par["olh"], par["cau"], par["hy"]
    out = []
    for i in range(N):
        e = ext[i]
        wing = {3: (6, "G" * (3 + e // 2) + "B" * (1 + (e + 1) // 2)), 4: (8, "GG" + "B" * (1 + e // 2))}
        ASAS["_of%d" % i] = wing
        ponta = 6 + 3 + e // 2 + 1 + (e + 1) // 2      # primeira coluna depois da asa
        g = pato(P(asa="_of%d" % i, cauda=cau[i], olho=olh[i], hy=hy[i], pt=(5, 5, 14, FR),
                   pf=(8, 8, 14, FR), bico="f"))
        fx = min(ponta + 1, 13)
        flor = flor_deitada(fx, 8 + tremor[i], haste=max(1, fx - ponta + 1))
        out.append(pinta(g, flor))
    return out


def pega_flor():
    # abaixa a cabeca na frente do peito ate a flor no chao, pega pela haste, ergue com a flor
    # pendurada no bico e a recolhe junto ao peito com a asa (fecha os olhos, feliz)
    seq = [
        # by hx hy bico flor
        (0, 0, 0, "f", "chao"), (0, 0, 1, "f", "chao"), (1, 1, 2, "f", "chao"), (1, 1, 3, "m", "chao"),
        (1, 1, 4, "a", "chao"), (1, 1, 4, "f", "bico"), (1, 1, 3, "f", "bico"), (1, 1, 2, "f", "bico"),
        (0, 0, 1, "f", "bico"), (0, 0, 0, "f", "bico"), (0, 0, 0, "f", "bico2"), (0, 0, 0, "f", "peito"),
        (0, 0, 0, "f", "peito2"), (0, 0, 0, "f", "peito3"), (0, 0, 0, "f", "peito4"), (0, 0, 0, "f", "peito5"),
    ]
    olh = ["o"] * 16
    olh[4] = "meio"
    olh[13] = olh[14] = "feliz"
    cau = ["n", "c", "c", "cc", "cc", "c", "c", "n", "n", "b", "n", "c", "c", "n", "b", "n"]
    out = []
    for i, (by, hx, hy, bi, fl) in enumerate(seq):
        asa = "frente_baixa" if fl.startswith("peito") else ("f0" if i % 2 else "f2")
        g = pato(P(by=by, hx=hx, hy=hy, bico=bi, asa=asa, cauda=cau[i], olho=olh[i],
                   pt=(5, 5, 14, FR), pf=(8, 8, 14, FR)))
        hxo = 8 + hx + 4
        by_ = by + hy + 4             # linha de cima do bico
        if fl == "chao":
            pts = flor_pts(13, 11, haste=2)
        elif fl in ("bico", "bico2"):
            pts = flor_pendurada(hxo, by_ + 2 + (1 if fl == "bico2" else 0))
        else:
            k = int(fl[-1]) if fl[-1].isdigit() else 1
            pts = flor_pts(12 - (k >= 3), 7 + (k % 2), haste=3)
        out.append(pinta(g, pts))
    return out


BUQUE = [
    ".ovo.",
    "orvyo",
    "vyroy",
    ".ogo.",
    "..k..",
    "..k..",
]
ENTREGA = dict(
    ext=[0, 1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3],
    inc=[0, 1, 2, 2, 1, 2, 2, 1, 0, 0, 1, 1, 0, 0, 1, 2],
    olh=["o", "o", "o", "o", "fechado", "feliz", "feliz", "feliz", "o", "o", "meio", "p", "o", "feliz",
         "feliz", "o"],
    cau=["n", "c", "c", "cc", "cc", "cc", "c", "cc", "cc", "c", "n", "b", "n", "c", "c", "n"],
    trem=[0, 1, 0, 1, 0, 0, 1, 1, 1, 0, 1, 0, 1, 1, 0, 1],
)


def entrega(par=None):
    # estende o buque com as asas, inclina a cabeca, espera e sorri (^^); na espera a cabeca,
    # a cauda, o olhar e o buque mudam a cada quadro.
    par = par or ENTREGA
    ext, inc, olh, cau, trem = par["ext"], par["inc"], par["olh"], par["cau"], par["trem"]
    out = []
    for i in range(N):
        e = ext[i]
        wing = {3: (6, "G" * (2 + e) + "B" * (1 + e // 2)), 4: (8, "GG" + "B" * (1 + e // 2))}
        ASAS["_en%d" % i] = wing
        g = pato(P(asa="_en%d" % i, hy=inc[i], hx=0, cauda=cau[i], olho=olh[i],
                   pt=(5, 5, 14, FR), pf=(8, 8, 14, FR)))
        bxq = min(9 + e, 11)
        byq = 7 + (1 if e < 2 else 0) + trem[i]
        out.append(pinta(g, mapa_pts(bxq, byq, BUQUE, FLOR_CORES)))
    return out
