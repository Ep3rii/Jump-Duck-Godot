"""Tiras da vaca: parada, falando e susto (16 quadros cada)."""
from revisao_09_bichos_partes.vaca import vaca

def vac_parado():
    """Rumina, espanta mosca com o rabo (8 posicoes), pasta e mexe a orelha."""
    return [
        vaca(rabo=0, boca="f"),
        vaca(rabo=1, boca="c"),
        vaca(rabo=2, boca="f", by=1, mancha=1),
        vaca(rabo=1, boca="c", by=1, mancha=1, orelha=1),
        vaca(rabo=0, boca="f", hy=2, by=1),
        vaca(rabo=3, boca="m", hy=5, orelha=2),
        vaca(rabo=6, boca="a", hy=7, orelha=2),
        vaca(rabo=3, boca="f", hy=7, orelha=2, capim=True),
        vaca(rabo=0, boca="c", hy=4, capim=True),
        vaca(rabo=7, boca="f", capim=True, mancha=1),
        vaca(rabo=5, boca="c", capim=True, by=1),
        vaca(rabo=4, boca="f", by=1, olho="z", mancha=1),
        vaca(rabo=5, boca="c", orelha=1),
        vaca(rabo=7, boca="f", orelha=1, mancha=1),
        vaca(rabo=0, boca="c", hy=-1, olho="z"),
        vaca(rabo=1, boca="f", hy=-1),
    ]


def vac_fala():
    seq = [("f", 0, 0), ("m", 0, -1), ("a", 1, -1), ("a", 1, -2), ("m", 1, -1), ("f", 0, 0),
           ("m", 0, 1), ("a", 0, 0), ("a", 1, -1), ("m", 1, -2), ("f", 0, -1), ("m", 0, 0),
           ("a", 0, -1), ("a", 0, 0), ("m", 0, 1), ("c", 0, 0)]
    rabos = [0, 1, 2, 1, 0, 7, 3, 7, 0, 1, 5, 4, 5, 1, 0, 7]
    return [vaca(boca=b, hx=hx, hy=hy, rabo=rabos[i], mancha=i // 4 % 2,
                 by=1 if i % 4 == 3 else 0, orelha=1 if i % 5 == 2 else 0,
                 olho="z" if i == 10 else "e")
            for i, (b, hx, hy) in enumerate(seq)]


def vac_susto():
    S = dict(olho="o", eric=True)
    return [
        vaca(olho="o", orelha=1, rabo=4),
        vaca(boca="a", orelha=1, hy=-1, rabo=4, **S),
        vaca(boca="a", orelha=1, by=1, pernas="agacha", rabo=5, **S),
        vaca(boca="m", orelha=2, by=2, pernas="agacha", rabo=4, **S),
        vaca(boca="a", orelha=1, by=-1, pernas="voo", rabo=2, **S),
        vaca(boca="a", orelha=1, by=-2, pernas="voo", rabo=4, mancha=1, **S),
        vaca(boca="m", orelha=2, by=-2, hy=1, pernas="voo", rabo=5, **S),
        vaca(boca="a", orelha=2, by=-1, pernas="voo", rabo=1, **S),
        vaca(boca="a", orelha=2, by=1, pernas="abre", rabo=0, **S),
        vaca(boca="m", orelha=1, bx=1, pernas="abre", rabo=4, mancha=1, **S),
        vaca(boca="a", orelha=1, bx=-1, rabo=5, **S),
        vaca(boca="m", orelha=2, bx=1, rabo=2, **S),
        vaca(boca="a", orelha=1, bx=-1, olho="o", rabo=4),
        vaca(boca="m", olho="o", rabo=1, mancha=1),
        vaca(boca="c", olho="o", by=1, rabo=7),
        vaca(boca="f", orelha=1, olho="o", hy=-1, rabo=0),
    ]
