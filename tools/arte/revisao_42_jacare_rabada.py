"""Revisao de arte, lote 42: a rabada do jacare gigante (bate a cauda na agua e solta uma onda).

Grava 2 tiras novas, montadas com as MESMAS partes do lote 32 (revisao_32_jacare_partes: corpo,
rosto, boca, cores e marcas de dano), para o chefe casar pixel a pixel com chefe_jacare.png:

assets/sprites/arte/chefe_jacare_rabada.png  quadro 88x36, 16 por linha, 5 linhas (as mesmas
    marcas de dano de chefe_jacare.png), pivo (44, 30), olhando para a direita. Meio boiando
    (a linha d'agua fica 8 px acima da barriga, B - 8):
     0..5  preparo  a cauda sobe curvando do quadril ate a ponta ficar 17 px no alto, cabeca
                    baixa, patas firmando, boca rosnando entreaberta, agua pingando da cauda
     6..9  batida   a cauda desce de chicote ate a linha d'agua: espuma abrindo para os lados,
                    espirro de gotas subindo, olhos apertados e a boca rugindo
    10..15 volta    a cauda balanca amortecida e volta a boiar, as gotas caem, pisca e fica bravo
assets/sprites/arte/onda_jacare.png  quadro 32x16, 16 quadros, pivo (16, 16) na linha d'agua: a
    onda que corre na superficie para a direita (crista com espuma enrolando, faixas claras
    correndo, borrifo da crista); laco de 16. Contorno 124e89 em cima e nos lados.

1 px do arquivo = 1 px do jogo, so Endesga 32, alfa 0 ou 255.

Uso: python tools/arte/revisao_42_jacare_rabada.py [--salvar]
  previa: tools/arte/saida/revisao_42_rabada.png (as 5 linhas, 3x, agua abaixo da linha d'agua),
  revisao_42_onda.png (6x) e GIFs revisao_42_rabada.gif / revisao_42_onda.gif;
  --salvar grava as duas tiras em assets/sprites/arte/.
As partes ficam em tools/arte/revisao_42_jacare_rabada_partes/."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.gif import save_gif  # noqa: E402
from revisao_32_jacare_partes.medidas import ESTAGIOS  # noqa: E402
from revisao_42_jacare_rabada_partes.conferencia import confere_tira  # noqa: E402
from revisao_42_jacare_rabada_partes.imagens import grava_tira, previa  # noqa: E402
from revisao_42_jacare_rabada_partes.onda import QUADROS_ONDA, onda_quadro  # noqa: E402
from revisao_42_jacare_rabada_partes.rabada import rabada  # noqa: E402
from revisao_42_jacare_rabada_partes.respingo import LINHA_DAGUA  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
PNG_RABADA = os.path.join(ARTE, "chefe_jacare_rabada.png")
PNG_ONDA = os.path.join(ARTE, "onda_jacare.png")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)
QUADROS_RABADA = 16
MAXIMO_PROBLEMAS_LISTADOS = 60
FUNDO_GIF = (58, 68, 102)


def main():
    linhas = [[rabada(i, d) for i in range(QUADROS_RABADA)] for d in range(ESTAGIOS)]
    ondas = [[onda_quadro(f) for f in range(QUADROS_ONDA)]]
    probs = confere_tira("rabada", linhas, True) + confere_tira("onda", ondas, False)
    for pr in probs[:MAXIMO_PROBLEMAS_LISTADOS]:
        print("PROBLEMA:", pr)
    print("%d problemas" % len(probs))
    previa(linhas, os.path.join(OUT, "revisao_42_rabada.png"), 3, LINHA_DAGUA)
    previa(ondas, os.path.join(OUT, "revisao_42_onda.png"), 6)
    save_gif(os.path.join(OUT, "revisao_42_rabada.gif"), linhas[0], delay_cs=8, scale=4, bg=FUNDO_GIF)
    save_gif(os.path.join(OUT, "revisao_42_onda.gif"), ondas[0], delay_cs=8, scale=6, bg=FUNDO_GIF)
    if "--salvar" in sys.argv:
        grava_tira(linhas, PNG_RABADA)
        grava_tira(ondas, PNG_ONDA)
        print("gravado", PNG_RABADA, "e", PNG_ONDA)


if __name__ == "__main__":
    main()
