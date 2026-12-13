"""Tiras do porco: parado, falando e susto (16 quadros cada)."""
from revisao_09_bichos_partes.porco import porco

def por_parado():
    """Respira, mexe orelha, abana o rabinho, funga e fuça o chao."""
    return [
        porco(rabo=0),
        porco(rabo=1),
        porco(rabo=2, by=1),
        porco(rabo=3, by=1, orelha=3),
        porco(rabo=0, orelha=3),
        porco(rabo=1, boca="u", hy=-1),
        porco(rabo=2, hy=-1, olho="z"),
        porco(rabo=4, boca="u"),
        porco(rabo=0, hy=2),
        porco(rabo=1, hy=4, hx=1, orelha=2),
        porco(rabo=5, hy=4, hx=1, orelha=2, boca="m"),
        porco(rabo=2, hy=2, orelha=2),
        porco(rabo=3, by=1, orelha=1),
        porco(rabo=4, by=1),
        porco(rabo=5, olho="z"),
        porco(rabo=4, orelha=1),
    ]


def por_fala():
    seq = [("f", 0, 0, 0), ("m", 0, -1, 1), ("a", 0, -1, 4), ("a", 1, -2, 2),
           ("m", 1, -1, 0), ("f", 0, 0, 3), ("m", 0, 1, 5), ("a", 0, 0, 1),
           ("a", 0, -2, 5), ("m", 1, -2, 2), ("f", 0, -1, 0), ("m", 0, 0, 3),
           ("a", 0, -1, 5), ("a", 0, 0, 1), ("m", 0, 1, 4), ("u", 0, 0, 2)]
    return [porco(boca=b, hx=hx, hy=hy, rabo=r, orelha=(3 if i % 6 == 3 else 1 if i % 6 == 0 and i else 0),
                  by=1 if i % 4 == 3 else 0, olho="z" if i == 10 else "e")
            for i, (b, hx, hy, r) in enumerate(seq)]


def por_susto():
    S = dict(olho="o", eric=True)
    return [
        porco(olho="o", orelha=1, rabo=4),
        porco(boca="a", orelha=1, rabo=1, hy=-1, **S),
        porco(boca="a", orelha=1, rabo=4, by=1, pernas="agacha", **S),
        porco(boca="m", orelha=3, rabo=1, by=2, pernas="agacha", **S),
        porco(boca="a", orelha=3, rabo=5, by=-1, pernas="voo", **S),
        porco(boca="a", orelha=1, rabo=4, by=-2, pernas="voo", **S),
        porco(boca="m", orelha=1, rabo=1, by=-2, hy=1, pernas="voo", **S),
        porco(boca="a", orelha=2, rabo=5, by=-1, pernas="voo", **S),
        porco(boca="a", orelha=2, rabo=0, by=1, pernas="abre", **S),
        porco(boca="m", orelha=1, rabo=4, bx=1, pernas="abre", **S),
        porco(boca="a", orelha=3, rabo=1, bx=-1, **S),
        porco(boca="m", orelha=1, rabo=5, bx=1, **S),
        porco(boca="a", orelha=3, rabo=2, bx=-1, olho="o"),
        porco(boca="m", orelha=1, rabo=3, olho="o"),
        porco(boca="u", orelha=0, rabo=4, olho="o", by=1),
        porco(boca="f", orelha=1, rabo=0, olho="o", hy=-1),
    ]
