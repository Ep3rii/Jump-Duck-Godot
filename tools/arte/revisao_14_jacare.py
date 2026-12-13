"""Revisao de arte, lote 14: jacare gigante -- dano mais expressivo e desmaio.

Acrescenta 3 blocos de 16 quadros a tira chefe_jacare.png (quadros de 72x32, 5 linhas de dano,
JG_ESTAGIOS). Os quadros 0..95 (tools/arte/revisao_05_chefes.py) ficam EXATAMENTE como estao
(sao copiados pixel a pixel do PNG gravado); a tira passa de 96 para 144 quadros por linha:

   96..111 dano      o pisao novo (tocado 1 vez no estado ferido, HURT_TIME): impacto com a
                     estrela do "POW", corpo esmagado (escala vertical ate 0,62) e boca escancarada,
                     lagrimas espirrando dos olhos apertados, rebote esticado, galo crescendo no
                     alto da cabeca, olhos rodando com 3 estrelinhas em orbita, sacode a cabeca
                     e volta piscando
  112..127 desmaio   tocado 1 vez na derrota: leva o golpe (olhos em X), estica, cambaleia para os
                     dois lados, os olhos reviram, a cabeca tomba na agua com respingo, a lingua
                     cai para fora e as estrelinhas se juntam em cima da cabeca
  128..143 desmaiado laco: boiando de bruços no lugar (o dorso achatado e a plataforma em que o
                     pato anda, scripts/chefes/jacare_chefe.gd), olhos em X, lingua balancando, 3
                     estrelas em orbita, bolhinha saindo da narina e a ponta da cauda boiando.
                     O tronco (colunas 22..50, linhas 16..27) fica parado nos 16 quadros: o pato
                     em cima nao "flutua" com o desenho.

1 px do arquivo = 1 px do jogo, so cores da Endesga 32, alfa 0 ou 255. Contorno do corpo em
193c3e (JV_ESC), a mesma EXCECAO CONSCIENTE do lote 5 (o jacare comum usa o mesmo verde-escuro);
estrelas com contorno 181425 e gotas com 124e89, como nos blocos antigos.

Uso: python tools/arte/revisao_14_jacare.py [--salvar]
  previa: tools/arte/saida/revisao_14_jacare.png (linhas 0 e 4 dos 3 blocos novos, 3x) e GIFs
  revisao_14_jacare_*.gif; --salvar grava assets/sprites/arte/chefe_jacare.png com 144 quadros.
As partes ficam em tools/arte/revisao_14_jacare_partes/ (medidas, corpo, efeitos, dano, desmaio,
tira); aqui so a entrada e a ordem de gravacao."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from PIL import Image  # noqa: E402
from chefes_partes.jacare_cores import JG_ESTAGIOS  # noqa: E402
from pixelkit.gif import save_gif  # noqa: E402
from revisao_05_chefes_partes.conferencia import confere  # noqa: E402
from revisao_05_chefes_partes.cores import JH, JW  # noqa: E402
from revisao_05_chefes_partes.imagens import previa  # noqa: E402
from revisao_14_jacare_partes.medidas import BLOCOS_NOVOS, QUADROS, QUADROS_ANTES  # noqa: E402
from revisao_14_jacare_partes.tira import blocos_novos, canvas_de, grava, tronco  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
PNG = os.path.join(ARTE, "chefe_jacare.png")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)
FUNDO_GIF = (90, 110, 140)


def _previas(antigo, novos):
    """Linhas 0 e 4 dos blocos novos, mais o 1o e o ultimo quadro antigo de referencia."""
    blocos = []
    for li in (0, 4):
        ref = [canvas_de(antigo, q * JW, li * JH) for q in (0, 48)]
        blocos += [("%s %d" % (nome, li), novos[li][b * 16:(b + 1) * 16]) for b, nome in enumerate(BLOCOS_NOVOS)]
        blocos.append(("ref %d" % li, ref))
    previa(blocos, os.path.join(OUT, "revisao_14_jacare.png"), 3)
    for b, nome in enumerate(BLOCOS_NOVOS):
        for li in (0, 4):
            save_gif(os.path.join(OUT, "revisao_14_jacare_%s_%d.gif" % (nome, li)),
                     novos[li][b * 16:(b + 1) * 16], delay_cs=7, scale=3, bg=FUNDO_GIF)


def _confere(novos):
    probs = confere("chefe_jacare+", novos, BLOCOS_NOVOS)
    # o tronco do laco desmaiado (onde o pato pisa) e o mesmo nos 16 quadros
    for d in range(JG_ESTAGIOS):
        if len({tronco(c) for c in novos[d][32:48]}) != 1:
            probs.append("linha %d: o tronco do desmaiado mexe (a plataforma tem de ficar parada)" % d)
    return probs


def main():
    salvar = "--salvar" in sys.argv
    antigo = Image.open(PNG).convert("RGBA")
    n_antes = antigo.width // JW
    if n_antes < QUADROS_ANTES or antigo.height != JH * JG_ESTAGIOS:
        print("chefe_jacare.png inesperado: %dx%d" % antigo.size)
        return 1
    novos = [blocos_novos(d) for d in range(JG_ESTAGIOS)]
    probs = _confere(novos)
    _previas(antigo, novos)
    if probs:
        print("PROBLEMAS:")
        for p in probs:
            print("  -", p)
    else:
        print("conferencia: 16 desenhos distintos por bloco, na paleta, tronco do desmaiado parado")
    if salvar:
        if probs:
            print("nao salvo: corrija os problemas acima")
            return 1
        grava(antigo, novos, PNG)
        print("salvo: chefe_jacare.png (%d quadros por linha)" % QUADROS)
    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
