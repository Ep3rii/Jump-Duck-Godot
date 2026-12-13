"""Previa do lote 40: folha ampliada com todas as tiras (cada bloco de 16 numa linha) e um GIF por
animacao."""
import os

from pixelkit.canvas import Canvas
from pixelkit.gif import save_gif
from pixelkit.paleta import hexc
from revisao_02_inimigos_partes.grade import salva_png

ESCALA_FOLHA = 4
ESCALA_GIF = 6
MARGEM = 2
FUNDO_GIF = (38, 43, 68)
FPS = {"parado": 8, "fala": 12, "rasteja": 12, "bote": 16, "derrota": 14, "voo": 14,
       "mergulho": 14, "giro": 12}


def _linhas(quadros_por_peca, blocos):
    linhas = []
    for nome, qs in quadros_por_peca.items():
        if not blocos[nome]:
            linhas.append(qs)
        linhas += [qs[ini:ini + 16] for ini, _ in blocos[nome]]
    return linhas


def _fundo(cv):
    """Listras de ceu claro e escuro: mostra o contorno nos dois tipos de fundo."""
    for y in range(cv.h):
        cor = hexc("8b9bb4") if (y // 6) % 2 else hexc("c0cbdc")
        cv.px[y] = [cor] * cv.w


def grava_folha(quadros_por_peca, blocos, caminho):
    linhas = _linhas(quadros_por_peca, blocos)
    largura = max(sum(q.w + MARGEM for q in ln) for ln in linhas) + MARGEM
    altura = sum(ln[0].h + MARGEM for ln in linhas) + MARGEM
    cv = Canvas(largura, altura)
    _fundo(cv)
    y = MARGEM
    for ln in linhas:
        x = MARGEM
        for q in ln:
            cv.blit(q, x, y)
            x += q.w + MARGEM
        y += ln[0].h + MARGEM
    grande = Canvas(largura * ESCALA_FOLHA, altura * ESCALA_FOLHA)
    grande.blit(cv, 0, 0, ESCALA_FOLHA)
    salva_png(grande, caminho)


def grava_gifs(quadros_por_peca, blocos, pasta, prefixo):
    """Um GIF por bloco: <prefixo>_<peca>_<bloco>.gif. Devolve os caminhos."""
    caminhos = []
    for nome, qs in quadros_por_peca.items():
        for ini, rotulo in blocos[nome]:
            caminho = os.path.join(pasta, "%s_%s_%s.gif" % (prefixo, nome, rotulo))
            save_gif(caminho, qs[ini:ini + 16], delay_cs=max(2, 100 // FPS[rotulo]),
                     scale=ESCALA_GIF, bg=FUNDO_GIF)
            caminhos.append(caminho)
    return caminhos
