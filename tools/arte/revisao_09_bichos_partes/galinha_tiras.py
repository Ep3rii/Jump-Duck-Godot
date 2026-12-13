"""Tiras da galinha: parada, falando, susto e fugindo (16 quadros cada)."""
from revisao_09_bichos_partes.galinha import galinha

def gal_parado():
    """Laco de 16: olha, bica o chao, cisca, ajeita a asa; rabo e respiracao sempre mudando."""
    return [
        galinha(rabo=0),
        galinha(rabo=4, hx=1),
        galinha(rabo=2, hx=1, by=1, pernas="pe"),
        galinha(rabo=2, hx=1, olho="z", by=1),
        galinha(rabo=0, hy=1),
        galinha(rabo=4, hx=1, hy=3),
        galinha(rabo=2, hx=1, hy=4, by=1, bico="m", pernas="bica"),
        galinha(rabo=5, hx=1, hy=5, by=1, pernas="bica"),
        galinha(rabo=2, hx=1, hy=2),
        galinha(rabo=0, pernas="cisca1"),
        galinha(rabo=3, hx=-1, pernas="cisca2"),
        galinha(rabo=3, hx=-1, olho="z"),
        galinha(rabo=0, asa=1, by=1),
        galinha(rabo=1, asa=2, by=1),
        galinha(rabo=1, asa=1),
        galinha(rabo=4, hy=-1),
    ]


def gal_fala():
    """Cocorico: bico abre e fecha, cabeca sobe e desce, rabo balanca."""
    seq = [("f", 0, 0, 0), ("m", 0, -1, 4), ("a", 1, -1, 2), ("g", 1, -2, 2),
           ("a", 1, -1, 4), ("m", 0, 0, 0), ("f", 0, 1, 3), ("m", 1, 0, 0),
           ("a", 0, -1, 5), ("g", 1, -2, 5), ("a", 1, 0, 2), ("f", 1, 0, 4),
           ("m", 0, -1, 1), ("a", -1, -2, 4), ("m", 0, -1, 2), ("f", 0, 0, 1)]
    out = []
    for i, (bico, hx, hy, rabo) in enumerate(seq):
        out.append(galinha(bico=bico, hx=hx, hy=hy, rabo=rabo, by=1 if i % 4 == 2 else 0,
                           olho="z" if i == 11 else "e"))
    return out


def gal_susto():
    """Leva um susto: arregala, arrepia, agacha, pulinho desenhado, cai e treme."""
    S = dict(olho="o", crista="s", eric=True)
    return [
        galinha(olho="o", rabo=4, hy=-1),
        galinha(rabo=5, hy=-2, asa=1, bico="g", **S),
        galinha(rabo=5, by=1, hy=-1, asa=2, pernas="agacha", bico="a", **S),
        galinha(rabo=1, by=2, hy=-1, asa=1, pernas="agacha", **S),
        galinha(rabo=5, by=-1, hy=-1, asa=3, pernas="voo", bico="g", **S),
        galinha(rabo=5, by=-2, hy=-1, asa=2, pernas="voo", bico="g", **S),
        galinha(rabo=1, by=-2, hy=0, asa=4, pernas="voo", bico="a", **S),
        galinha(rabo=5, by=-1, hy=0, asa=3, pernas="aterrissa", bico="a", **S),
        galinha(rabo=2, by=1, hy=0, asa=5, pernas="agacha", bico="m", **S),
        galinha(rabo=5, by=0, bx=1, asa=1, bico="a", **S),
        galinha(rabo=1, by=0, bx=-1, asa=0, bico="g", **S),
        galinha(rabo=5, by=1, bx=1, asa=2, bico="a", **S),
        galinha(rabo=2, by=0, bx=-1, asa=1, bico="m", olho="o", crista="s"),
        galinha(rabo=4, by=0, bx=0, asa=4, bico="a", olho="o", crista="s"),
        galinha(rabo=0, by=1, bx=0, asa=0, bico="m", olho="o"),
        galinha(rabo=4, by=0, hy=-1, olho="o", crista="d"),
    ]


def gal_corre():
    """Fuga: duas passadas (pernas em 8 fases, uma de perto e uma de longe) e uma batida de asa
    inteira em 16 quadros; corpo inclinado para a frente, cabeca balanca na pisada."""
    asas = [1, 2, 3, 3, 2, 2, 1, 1, 0, 4, 5, 5, 4, 4, 0, 0]
    out = []
    for i in range(16):
        fp = i % 8
        fl = (i + 4) % 8
        pisa = fp in (0, 1) or fl in (0, 1)
        out.append(galinha(bx=0, by=(1 if pisa else 0), hx=1, hy=(1 if fp in (1, 5) else 0),
                           bico="a" if i % 4 in (1, 2) else "m", olho="o",
                           crista="d", rabo=3 if i % 2 else 1, asa=asas[i],
                           pernas=("corre", fp, fl), eric=i % 8 in (3, 4)))
    return out
