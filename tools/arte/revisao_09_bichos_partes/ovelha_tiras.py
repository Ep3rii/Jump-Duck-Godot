"""Tiras da ovelha: parada, falando e susto (16 quadros cada)."""
from revisao_09_bichos_partes.ovelha import ovelha

def ove_parado():
    """Rumina, pasta (baixa ate o capim e volta mastigando), mexe a orelha, pisca."""
    return [
        ovelha(boca="f"),
        ovelha(boca="c", cacho=1),
        ovelha(boca="f", by=1, cacho=1),
        ovelha(boca="c", by=1, orelha=1),
        ovelha(boca="f", hy=2, by=1),
        ovelha(boca="m", hy=4, orelha=2),
        ovelha(boca="a", hy=5, orelha=2, cacho=1),
        ovelha(boca="f", hy=5, orelha=2, capim=True, rabo=1),
        ovelha(boca="c", hy=2, capim=True, cacho=1),
        ovelha(boca="f", capim=True, rabo=1),
        ovelha(boca="c", capim=True, by=1, rabo=1),
        ovelha(boca="f", by=1, olho="z", cacho=1),
        ovelha(boca="c", orelha=1, topete=1),
        ovelha(boca="f", orelha=1, topete=1, cacho=1, rabo=1),
        ovelha(boca="c", hy=-1),
        ovelha(boca="f", topete=2, rabo=1),
    ]


def ove_fala():
    seq = [("f", 0, 0), ("m", 0, -1), ("a", -1, -1), ("a", 0, -2), ("m", -1, -1), ("f", 0, 0),
           ("m", 0, 1), ("a", -1, 0), ("a", 0, -1), ("m", -1, -2), ("f", 0, -1), ("m", -1, 0),
           ("a", 0, -1), ("a", -1, 1), ("m", -1, 1), ("c", 0, 0)]
    return [ovelha(boca=b, hx=hx, hy=hy, cacho=i // 4 % 2, by=1 if i % 4 == 3 else 0,
                   orelha=1 if i % 5 == 2 else 0, topete=(i % 3 == 1) * 1, rabo=i % 2,
                   olho="z" if i == 10 else "e")
            for i, (b, hx, hy) in enumerate(seq)]


def ove_susto():
    S = dict(olho="o", eric=True)
    return [
        ovelha(olho="o", orelha=1, topete=2),
        ovelha(boca="a", orelha=1, hy=-1, topete=2, **S),
        ovelha(boca="a", orelha=1, by=1, pernas="agacha", cacho=1, **S),
        ovelha(boca="m", orelha=2, by=2, pernas="agacha", topete=1, **S),
        ovelha(boca="a", orelha=1, by=-1, pernas="voo", topete=2, rabo=1, **S),
        ovelha(boca="a", orelha=1, by=-2, pernas="voo", cacho=1, **S),
        ovelha(boca="m", orelha=2, by=-2, hy=1, pernas="voo", topete=2, **S),
        ovelha(boca="a", orelha=2, by=-1, pernas="voo", rabo=1, **S),
        ovelha(boca="a", orelha=2, by=1, pernas="abre", cacho=1, **S),
        ovelha(boca="m", orelha=1, bx=1, pernas="abre", topete=2, **S),
        ovelha(boca="a", orelha=1, bx=-1, rabo=1, **S),
        ovelha(boca="m", orelha=2, bx=1, cacho=1, **S),
        ovelha(boca="a", orelha=1, bx=-1, olho="o", topete=1),
        ovelha(boca="m", orelha=0, olho="o", rabo=1),
        ovelha(boca="c", olho="o", by=1, cacho=1),
        ovelha(boca="f", orelha=1, olho="o", hy=-1, topete=1),
    ]
