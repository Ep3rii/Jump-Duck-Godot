"""Montagem das tiras e das folhas gravadas: {arquivo relativo: (imagem, {linha: [quadros]})}."""
from itertools import product

from PIL import Image
from revisao_12_ambiente_partes.bichos import borboleta, libelula
from revisao_12_ambiente_partes.bolha import bolha
from revisao_12_ambiente_partes.cores import AMAR, AMAR_L, LARANJA
from revisao_12_ambiente_partes.decalques import FLORES, florzinha, musgo_pendurado, tufo
from revisao_12_ambiente_partes.domo import domo
from revisao_12_ambiente_partes.estaticos import entulho, musgo_chao, pedrinha_chao, teia
from revisao_12_ambiente_partes.grade import N
from revisao_12_ambiente_partes.particulas import folha, pedrinha_voa, pelo, pena


def tira(quadros):
    w = len(quadros[0][0])
    h = len(quadros[0])
    im = Image.new("RGBA", (w * len(quadros), h), (0, 0, 0, 0))
    for i, y, x in product(range(len(quadros)), range(h), range(w)):
        q = quadros[i]
        if q[y][x] is not None:
            im.putpixel((i * w + x, y), q[y][x])
    return im


def folha_de_linhas(linhas, largura):
    h = sum(l.size[1] for l in linhas)
    im = Image.new("RGBA", (largura, h), (0, 0, 0, 0))
    y = 0
    for l in linhas:
        im.paste(l, (0, y))
        y += l.size[1]
    return im


def _decalques():
    dec = {
        "tufo_baixo": [tufo(f, False) for f in range(N)],
        "tufo_alto": [tufo(f, True) for f in range(N)],
    }
    for nome in FLORES:
        dec["flor_" + nome] = [florzinha(f, nome) for f in range(N)]
    dec["musgo_curto"] = [musgo_pendurado(f, False) for f in range(N)]
    dec["musgo_longo"] = [musgo_pendurado(f, True) for f in range(N)]
    return dec


def pecas():
    """{arquivo relativo: (imagem, {nome da linha: [quadros]})}"""
    borb = {"amarela": [borboleta(f, AMAR_L, AMAR, AMAR) for f in range(N)],
            "laranja": [borboleta(f, AMAR, LARANJA, LARANJA) for f in range(N)]}
    lib = {"libelula": [libelula(f) for f in range(N)]}
    dec = _decalques()
    estaticos = [pedrinha_chao(), entulho(), teia(), musgo_chao()]
    bol = {"pequena": [bolha(f, 3) for f in range(N)],
           "media": [bolha(f, 5) for f in range(N)],
           "grande": [bolha(f, 7) for f in range(N)],
           "domo": [domo(f) for f in range(N)]}
    par = {"folha_verde": [folha(f, True) for f in range(N)],
           "folha_amarela": [folha(f, False) for f in range(N)],
           "pena": [pena(f) for f in range(N)],
           "pelo_laranja": [pelo(f, False) for f in range(N)],
           "pelo_branco": [pelo(f, True) for f in range(N)],
           "pedrinha": [pedrinha_voa(f) for f in range(N)]}
    out = {}
    out["ambiente/borboleta.png"] = (folha_de_linhas([tira(v) for v in borb.values()], 128), borb)
    out["ambiente/libelula.png"] = (folha_de_linhas([tira(v) for v in lib.values()], 128), lib)
    linhas = [tira(v) for v in dec.values()] + [tira(estaticos)]
    out["ambiente/decalques_chao.png"] = (folha_de_linhas(linhas, 128), dec)
    out["bolhas.png"] = (folha_de_linhas([tira(v) for v in bol.values()], 256), bol)
    out["particulas.png"] = (folha_de_linhas([tira(v) for v in par.values()], 128), par)
    return out, estaticos
