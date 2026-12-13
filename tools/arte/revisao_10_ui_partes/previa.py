"""Folha de previa do lote 10 (saida/revisao_10.png, ampliada 3x): logo, kit montado em tamanhos
reais, textos na fonte grande, atlas da fonte, bolhas e botoes de toque."""
import os

from PIL import Image

from revisao_10_ui_partes.fonte_grande import fg_texto
from revisao_10_ui_partes.imagens import amplia, img, rgba, sobre, tira
from revisao_10_ui_partes.kit_ui import nove

LARGURA, ALTURA = 400, 420
TEXTOS_FONTE_GRANDE = [("QUACK!", 1), ("NÃO FOI DESSA VEZ", 0), ("OPÇÕES CRÉDITOS", 0),
                       ("ABCDEFGHIJKLM", 0), ("NOPQRSTUVWXYZ", 1), ("0123456789?/%", 0)]


def _previa_kit(folha, kt, meta_d, y):
    """Menu montado com as pecas do kit esticadas no 9-slice."""
    pecas = {n: (q, m) for n, q, m in kt}
    painel = nove(*pecas["painel"], 200, 120)
    folha.alpha_composite(img(painel), (4, y))
    pl = nove(*pecas["placa"], 70, 21)
    folha.alpha_composite(img(pl), (69, y + 2))
    folha.alpha_composite(img(fg_texto("FASES", 2, meta_d)), (84, y + 4))
    folha.alpha_composite(img(nove(*pecas["botao"], 164, 27)), (22, y + 28))
    folha.alpha_composite(img(fg_texto("CONTINUAR", 0, meta_d)), (70, y + 32))
    folha.alpha_composite(img(nove(*pecas["botao_sel"], 164, 27)), (22, y + 58))
    folha.alpha_composite(img(fg_texto("CONTINUAR", 2, meta_d)), (70, y + 62))
    folha.alpha_composite(img(nove(*pecas["botao_peq"], 120, 12)), (22, y + 88))
    folha.alpha_composite(img(nove(*pecas["botao_peq_sel"], 120, 12)), (22, y + 102))
    tr = nove(*pecas["trilho_sel"], 82, 10)
    folha.alpha_composite(img(tr), (110, y + 88 - 0))
    for b in range(10):
        folha.alpha_composite(img(pecas["seg_cheio" if b < 6 else "seg_vazio"][0]),
                              (111 + b * 8, y + 89))
    folha.alpha_composite(img(nove(*pecas["campo"], 60, 9)), (150, y + 103))
    folha.alpha_composite(img(nove(*pecas["campo_sel"], 40, 9)), (150, y + 113 - 0))


def _previa_bolhas_e_toque(folha, bol, toq, y):
    """Bolhas (duas linhas), botoes de toque e o direcional com cada braco apertado por cima;
    devolve a altura final usada."""
    folha.alpha_composite(sobre(tira(bol[0]), "193c3e"), (4, y))
    folha.alpha_composite(sobre(tira(bol[1]), "193c3e"), (4, y + 10))
    y += 22
    folha.alpha_composite(sobre(toq[0], "3e8948"), (4, y))
    y += 84
    base = img(toq[1][0])
    for k in range(1, 5):
        b = base.copy()
        b.alpha_composite(img(toq[1][k]))
        folha.alpha_composite(sobre(b, "3e8948"), (4 + (k - 1) * 52, y))
    return y


def previa(lg, kt, atlas, meta, bol, toq, pasta):
    meta_d = {ch: (i, w) for ch, i, w in meta}
    # ceu do menu atras do logo
    folha = Image.new("RGBA", (LARGURA, ALTURA), rgba("3a4466"))
    y = 4
    for f in range(0, 16, 4):
        folha.alpha_composite(sobre(img(lg[f]), "0099db"), (4 + (f // 4) * 132 % 396, y))
    y += 36
    _previa_kit(folha, kt, meta_d, y)
    x0 = 210
    for k, (texto, variante) in enumerate(TEXTOS_FONTE_GRANDE):
        folha.alpha_composite(sobre(img(fg_texto(texto, variante, meta_d)), "193c3e"), (x0, y + k * 20))
    y += 128
    folha.alpha_composite(atlas, (4, y))
    y += atlas.height + 4
    y = _previa_bolhas_e_toque(folha, bol, toq, y)
    folha = folha.crop((0, 0, LARGURA, min(ALTURA, y + 52)))
    amplia(folha, 3).save(os.path.join(pasta, "revisao_10.png"))
