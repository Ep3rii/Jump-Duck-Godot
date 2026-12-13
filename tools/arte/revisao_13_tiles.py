"""Revisao 13: tiles novos do tileset de PEDRA (linhas 10 e 11).

  linha 10 - DEGRAUS FINOS (escada de mao unica: so se pisa por cima, por baixo e pelos lados o
             pato atravessa; colisao em scripts/nucleo/solids.gd, custom data "fino" = true):
    bloco 40 (0,10): sobe para a DIREITA  (/)  -> rampa = 1
    bloco 41 (1,10): sobe para a ESQUERDA (\\) -> rampa = -1
    bloco 42 (2,10): patamar fino (laje reta de 4 px no topo do bloco)
    bloco 43 (3,10): livre (transparente)
    Mesmo desenho dos degraus da linha 9, mas so a laje de cima de cada degrau de 4 px (4 px de
    espessura, sem a pedra cheia embaixo). O topo de cada laje fica na MESMA altura do topo do
    degrau solido correspondente (12, 8, 4, 0), entao o pato sobe e desce igual.
  linha 11 - PISO COM TAPETE (o tapete vermelho com barra dourada embutido no topo do piso,
             mesma altura do piso; cores de cenario/tapete.png):
    bloco 44 (0,11): ponta esquerda do tapete (a pedra do piso continua a esquerda)
    bloco 45 (1,11): meio (com os enfeites dourados)
    bloco 46 (2,11): ponta direita do tapete (a pedra do piso continua a direita)
    bloco 47 (3,11): meio sem os enfeites dourados (variacao para nao repetir)
    O piso embaixo do tapete e o do bloco 5 (topo de pedra); as pontas encostam em blocos de
    piso comuns (5), entao o tapete pode comecar e terminar no meio de um chao de pedra.

Idempotente: usa so as 10 primeiras linhas (160 px) do tileset_pedra.png e refaz as linhas 10-11
(a folha passa a 64x192).
Uso: python tools/arte/revisao_13_tiles.py [--salvar] [--previa]
  --salvar: grava assets/sprites/arte/tileset_pedra.png
  --previa: grava uma previa ampliada (8x) em tools/arte/saida/revisao_13_tiles.png
Sem opcoes nao grava nada."""
import itertools
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.contorno import CONTORNO_PEDRA  # noqa: E402
from pixelkit.paleta import ENDESGA32  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
SAIDA = os.path.join(HERE, "saida")
TILESET = os.path.join(ARTE, "tileset_pedra.png")
TAPETE = os.path.join(ARTE, "cenario", "tapete.png")


def hexc(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


VAZIO = (0, 0, 0, 0)
CONT = hexc(CONTORNO_PEDRA)  # 181425
CLARO = hexc("c0cbdc")
MEIO = hexc("8b9bb4")
ESCURO = hexc("5a6988")
FUNDO = hexc("3a4466")
# tapete (cenario/tapete.png)
T_CONT = hexc("3e2731")
T_OURO_CLARO = hexc("fee761")
T_OURO = hexc("f77622")
T_ROSA = hexc("f6757a")
T_VERM = hexc("e43b44")
T_VINHO = hexc("a22633")
T_AMBAR = hexc("feae34")
T_BRANCO = hexc("ffffff")


def degrau_topo(x):
    """Topo do degrau na coluna x (escada que sobe para a direita): 12, 8, 4, 0."""
    return 12 - 4 * (x // 4)


def bloco_fino_sobe_dir():
    """Laje de 4 px de cada degrau: contorno em cima, claro, meio e contorno embaixo; a quina da
    esquerda (espelho do degrau) e contorno. Dentro do bloco o espelho desce 4 px ate a laje de
    baixo (liga os degraus como a quina da escada solida); entre um bloco e o proximo as lajes
    se encostam pela quina."""
    out = Image.new("RGBA", (16, 16), VAZIO)
    for x in range(16):
        yt = degrau_topo(x)
        col = x % 4
        for d in range(4):
            out.putpixel((x, yt + d), _cor_laje(col, d))
        # espelho ate a laje de baixo
        espelho = range(4, 8) if col == 0 and x > 0 else range(0)
        for d in espelho:
            out.putpixel((x, yt + d), CONT)
    return out


def _cor_laje(col, d):
    """Cor da linha d (0-3) da laje na coluna col (0-3) do degrau de 4 px."""
    if d == 0 or d == 3 or col == 0:
        return CONT
    if col == 3:
        return MEIO if d == 1 else ESCURO  # ponta da direita, mais escura
    return CLARO if d == 1 else MEIO


def bloco_patamar_fino():
    """Laje reta de 4 px no topo, emenda dos dois lados (junta de argamassa a cada 8 px)."""
    out = Image.new("RGBA", (16, 16), VAZIO)
    for x in range(16):
        junta = x % 8 == 7
        out.putpixel((x, 0), CONT)
        out.putpixel((x, 1), FUNDO if junta else CLARO)
        out.putpixel((x, 2), FUNDO if junta else (ESCURO if x % 8 == 6 else MEIO))
        out.putpixel((x, 3), CONT)
    return out


def faixa_tapete(x, y, enfeite):
    """Pixel (x, y) do tapete (8 linhas de altura) num meio que emenda a cada 16 px.
    Linha 0 contorno, 1-2 barra dourada, 3-5 corpo vermelho, 6 franja, 7 contorno."""
    if y == 0 or y == 7:
        return T_CONT
    if y == 1:
        return T_OURO_CLARO
    if y == 2:
        return T_OURO
    marca = enfeite and x % 8 == 4
    if y == 3:
        return T_VERM if marca else T_ROSA
    if y == 4:
        if marca:
            return T_AMBAR
        return T_VINHO if enfeite and x % 8 in (3, 5) else T_VERM
    if y == 5:
        return T_VERM if marca else T_VINHO
    # franja: ambar com fios laranja (e um brilho branco no enfeite)
    if marca and x % 16 == 4:
        return T_BRANCO
    return T_OURO if x % 4 == 1 else T_AMBAR


def _cor_ponta_tapete(tipo, x, y, c):
    """Ajusta a cor c do tapete nas colunas da ponta (contorno e curva da barra dourada)."""
    # borda da ponta do tapete: contorno do tapete na coluna da ponta
    if (tipo == "esq" and x == 3) or (tipo == "dir" and x == 12):
        return T_CONT
    if not ((tipo == "esq" and x == 4) or (tipo == "dir" and x == 11)):
        return c
    if y in (1, 2):
        return T_OURO  # a barra dourada faz a curva na ponta
    if y in (3, 4, 5):
        return T_VINHO
    return c


def _pinta_coluna_tapete(out, tipo, x, enfeite):
    """As 8 linhas de tapete da coluna x (nas pontas, fora do tapete, fica a pedra do piso)."""
    if tipo == "esq" and x < 3:
        return  # pedra do piso (bloco 5) a esquerda
    if tipo == "dir" and x > 12:
        return
    for y in range(8):
        out.putpixel((x, y), _cor_ponta_tapete(tipo, x, y, faixa_tapete(x, y, enfeite)))


def bloco_tapete(sheet, tipo):
    """tipo: 'esq', 'meio', 'dir' ou 'liso'. As 8 linhas de cima sao o tapete; as de baixo,
    a pedra do bloco 5 (topo do piso). Nas pontas a pedra do piso aparece antes do tapete."""
    piso = sheet.crop((16, 16, 32, 32))  # bloco 5: topo de pedra (meio)
    out = piso.copy()
    enfeite = tipo != "liso"
    for x in range(16):
        _pinta_coluna_tapete(out, tipo, x, enfeite)
        # o contorno de pedra (181425) do topo do piso continua por cima do tapete na linha 0
        out.putpixel((x, 0), CONT if (tipo == "esq" and x < 3) or (tipo == "dir" and x > 12)
                     else T_CONT)
    return out


def montar(sheet):
    base = sheet.crop((0, 0, 64, 160))
    novo = Image.new("RGBA", (64, 192), VAZIO)
    novo.paste(base, (0, 0))
    sobe = bloco_fino_sobe_dir()
    novo.paste(sobe, (0, 160))
    novo.paste(sobe.transpose(Image.FLIP_LEFT_RIGHT), (16, 160))
    novo.paste(bloco_patamar_fino(), (32, 160))
    for i, tipo in enumerate(("esq", "meio", "dir", "liso")):
        novo.paste(bloco_tapete(base, tipo), (16 * i, 176))
    return novo


def conferir(img):
    pal = set(ENDESGA32)
    for y, x in itertools.product(range(img.height), range(img.width)):
        p = img.getpixel((x, y))
        if p[3] not in (0, 255):
            raise SystemExit("alfa parcial")
        if p[3] == 255 and tuple(p[:3]) not in pal:
            raise SystemExit("cor fora da Endesga 32: %02x%02x%02x" % p[:3])


def previa(img):
    os.makedirs(SAIDA, exist_ok=True)
    # linhas 9-11 sobre fundo azul + uma montagem de teste (lances cruzando, patamar, tapete)
    fundo = Image.new("RGBA", (64, 48), (60, 120, 200, 255))
    fundo.alpha_composite(img.crop((0, 144, 64, 192)))
    cena = Image.new("RGBA", (160, 96), (60, 120, 200, 255))
    t = lambda i: img.crop(((i % 4) * 16, (i // 4) * 16, (i % 4) * 16 + 16, (i // 4) * 16 + 16))
    for k in range(4):  # lance que sobe para a direita
        cena.alpha_composite(t(40), (16 + 16 * k, 64 - 16 * k))
    for k in range(4):  # lance que sobe para a esquerda (cruza o outro)
        cena.alpha_composite(t(41), (112 - 16 * k, 64 - 16 * k))
    cena.alpha_composite(t(42), (80, 0))
    cena.alpha_composite(t(42), (64, 0))
    for i, b in enumerate([5, 44, 45, 47, 45, 46, 5, 5, 5, 5]):
        cena.alpha_composite(t(b), (16 * i, 80))
    W = max(fundo.width, cena.width)
    tela = Image.new("RGBA", (W, fundo.height + cena.height + 4), (30, 30, 30, 255))
    tela.paste(fundo, (0, 0))
    tela.paste(cena, (0, fundo.height + 4))
    path = os.path.join(SAIDA, "revisao_13_tiles.png")
    tela.resize((tela.width * 8, tela.height * 8), Image.NEAREST).save(path)
    print("previa:", path)


def main():
    sheet = Image.open(TILESET).convert("RGBA")
    if sheet.height < 160:
        raise SystemExit("tileset_pedra.png com menos de 10 linhas")
    novo = montar(sheet)
    conferir(novo)
    if "--previa" in sys.argv:
        previa(novo)
    if "--salvar" in sys.argv:
        novo.save(TILESET)
        print("gravado", TILESET, novo.size)
    elif "--previa" not in sys.argv:
        print("nada gravado (use --salvar e/ou --previa)")


if __name__ == "__main__":
    main()
