"""Cenario do por do sol em 6 degraus de luz: ceu em faixas, montanhas, nuvens, ninho e o alto
da torre repintados por tabelas de cores da paleta (nada de multiplicar cor no jogo)."""
import os

from PIL import Image

from revisao_08_cutscene_partes.cores import c
from revisao_08_cutscene_partes.repintura import DEGRAUS, cores_hex, empilha, repinta

ALTURA_TELA = 216
# ceu de cada degrau, do alto para o horizonte: (cor, linha da tela onde a faixa comeca)
CEU = [
    [("d77643", 0), ("e4a672", 44), ("feae34", 80), ("fee761", 108), ("ead4aa", 132)],
    [("be4a2f", 0), ("d77643", 40), ("f77622", 76), ("feae34", 104), ("fee761", 130)],
    [("b55088", 0), ("e43b44", 40), ("f77622", 74), ("feae34", 102), ("fee761", 128)],
    [("68386c", 0), ("b55088", 38), ("e43b44", 70), ("f6757a", 100), ("feae34", 126)],
    [("3a4466", 0), ("68386c", 36), ("b55088", 68), ("e43b44", 98), ("f6757a", 124)],
    [("181425", 0), ("262b44", 34), ("3a4466", 64), ("68386c", 94), ("b55088", 122)],
]
TRANSICAO = 4  # linhas alternadas (pontilhado de linha) entre uma faixa e a seguinte


def _cor_ceu(faixas, y):
    idx = max(i for i, (_, y0) in enumerate(faixas) if y >= y0)
    cor = faixas[idx][0]
    if idx + 1 < len(faixas):
        y1 = faixas[idx + 1][1]
        if y1 - TRANSICAO <= y < y1 and (y - y1) % 2 == 0:
            cor = faixas[idx + 1][0]
    return cor


def ceu_poente():
    im = Image.new("RGBA", (DEGRAUS, ALTURA_TELA), (0, 0, 0, 0))
    px = im.load()
    for k, faixas in enumerate(CEU):
        for y in range(ALTURA_TELA):
            px[k, y] = c(_cor_ceu(faixas, y))
    return im


# trocas de cor por degrau (cor original -> cor do degrau k), so cores da paleta
MONTANHAS = {  # neve, encosta, sombra
    "ffffff": ["e8b796", "f6757a", "f6757a", "b55088", "68386c", "3a4466"],
    "c0cbdc": ["8b9bb4", "8b9bb4", "5a6988", "5a6988", "3a4466", "262b44"],
    "8b9bb4": ["5a6988", "5a6988", "3a4466", "3a4466", "262b44", "181425"],
}
NUVENS = {
    "ffffff": ["ead4aa", "e8b796", "f6757a", "f6757a", "b55088", "68386c"],
    "c0cbdc": ["e8b796", "f6757a", "b55088", "b55088", "68386c", "3a4466"],
}
RAMPA_PEDRA = ["ffffff", "c0cbdc", "8b9bb4", "5a6988", "3a4466", "262b44"]
RAMPA_MUSGO = ["63c74d", "3e8948", "265c42", "193c3e"]
PISO_DEGRAU = [0, 0, 1, 1, 2, 2]   # quantos tons a laje do piso escurece em cada degrau
MURO_DEGRAU = [1, 1, 2, 2, 3, 3]   # o muro do fundo fica sempre mais escuro que o piso
NINHO = {
    "e4a672": ["e4a672", "e4a672", "c28569", "c28569", "b86f50", "b86f50"],
    "b86f50": ["b86f50", "b86f50", "b86f50", "733e39", "733e39", "733e39"],
    "733e39": ["733e39", "733e39", "733e39", "733e39", "733e39", "3e2731"],
    "3e2731": ["3e2731"] * 6,
}


def _escurece(hexcor, n):
    for rampa in (RAMPA_PEDRA, RAMPA_MUSGO):
        if hexcor in rampa:
            return rampa[min(len(rampa) - 1, rampa.index(hexcor) + n)]
    return hexcor  # o contorno 181425 e o que nao esta numa rampa ficam



def camada_poente(arte, nome, tabela):
    im = Image.open(os.path.join(arte, nome + ".png")).convert("RGBA")
    falta = cores_hex(im) - set(tabela)
    if falta:
        print("  aviso: %s tem cores sem troca (ficam iguais): %s" % (nome, sorted(falta)))
    return empilha([repinta(im, lambda h, k=k: tabela[h][k] if h in tabela else h)
                    for k in range(DEGRAUS)])


# alto da torre da cutscene final (o mesmo arranjo de cutscene.gd): x de -32 a 352 no mundo,
# y de FLOOR_Y - 32 (108) a FLOOR_Y + 48 (188); muro com ameias ao fundo e lajes do piso
TORRE_X0, TORRE_Y0, TORRE_W, TORRE_H = -32, 108, 384, 80


def _torre_degrau(tile, k):
    muro = {i: repinta(tile(i), lambda h, k=k: _escurece(h, MURO_DEGRAU[k])) for i in (5, 13, 25)}
    piso = {i: repinta(tile(i), lambda h, k=k: _escurece(h, PISO_DEGRAU[k])) for i in (5, 13)}
    im = Image.new("RGBA", (TORRE_W, TORRE_H), (0, 0, 0, 0))
    for i in range(-2, 22):
        x = i * 16 - TORRE_X0
        if i % 2 == 0:  # ameia (miolo + topo de coluna)
            im.alpha_composite(muro[13], (x, 16))
            im.alpha_composite(muro[25], (x, 0))
        else:           # vao entre ameias: capa do muro
            im.alpha_composite(muro[5], (x, 16))
        im.alpha_composite(piso[5], (x, 32))
        im.alpha_composite(piso[13], (x, 48))
        im.alpha_composite(piso[13], (x, 64))
    return im


def topo_torre_poente(arte):
    tiles = Image.open(os.path.join(arte, "tileset_pedra.png")).convert("RGBA")

    def tile(idx):
        x, y = (idx % 4) * 16, (idx // 4) * 16
        return tiles.crop((x, y, x + 16, y + 16))
    return empilha([_torre_degrau(tile, k) for k in range(DEGRAUS)])


def poente(arte):
    return {
        "fundo/ceu_poente": ceu_poente(),
        "fundo/montanhas_poente": camada_poente(arte, "fundo/montanhas", MONTANHAS),
        "fundo/nuvem_grande_poente": camada_poente(arte, "fundo/nuvem_grande", NUVENS),
        "fundo/nuvem_media_poente": camada_poente(arte, "fundo/nuvem_media", NUVENS),
        "fundo/topo_torre_poente": topo_torre_poente(arte),
        "ninho_poente": camada_poente(arte, "ninho", NINHO),
    }
