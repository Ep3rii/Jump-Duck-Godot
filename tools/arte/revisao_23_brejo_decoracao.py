"""Revisao de arte, lote 23 (BREJO): decoracao do brejo e detalhes do ambiente.

Pecas (1 px do arquivo = 1 px do jogo, so Endesga 32, alfa 0/255; laco de 16 quadros distintos
nas animadas). Origem de cada uma em scripts/cenario/decoracao.gd (tipos novos 17..23):
  cenario/arvore_morta.png   48x64 x16  arvore seca retorcida (madeira 3e2731/733e39/b86f50) com
                             barba-de-velho (musgo pendurado 3e8948/265c42) balancando nos galhos.
                             Pe no meio da base do quadro.
  cenario/taboa.png          16x28 x16  moita de taboa (folhas finas e as espigas marrons c28569/
                             733e39) balancando com o vento; contorno de folha 193c3e.
  cenario/cogumelos.png      16x10 x3   tres grupinhos de cogumelos do brejo (estaticos, escolhidos
                             pela posicao): pardos, claros e um com chapeu verde-musgo.
  cenario/toco.png           24x16 x2   toco cortado com aneis e musgo (2 variacoes, estaticas).
  cenario/vitoria_regia.png  32x8  x16  folha redonda boiando com borda virada e uma flor rosa que
                             abre e fecha; a linha 5 do quadro e a linha d'agua (origem na
                             superficie, scripts/cenario/decoracao.gd).
  folhas_agua.png            16x6  x16  duas folhinhas boiando que giram devagar e balancam com a
                             agua (scripts/cenario/agua.gd espalha em alguns tiles do brejo; a linha 3 do
                             quadro e a linha d'agua).
  ambiente/decalques_brejo.png  8x8, 16 por linha (como decalques_chao.png):
                             linha 0 capim ralo do brejo (base em (4,7)), linha 1 broto de junco,
                             linha 2 estaticos: 0 cogumelinho, 1 pocinha, 2 raiz saindo do chao,
                             3 pedra molhada com musgo.
  ambiente/vagalume.png      8x8 x16  vaga-lume: corpo escuro e a luz fee761/feae34 pulsando
                             (acende, brilha com a auréola de 1 px, apaga). Centro (4,4).

Uso: python tools/arte/revisao_23_brejo_decoracao.py [--salvar]
  sem argumento: previa ampliada em tools/arte/saida/revisao_23_brejo_decoracao.png
As partes ficam em tools/arte/revisao_23_brejo_decoracao_partes/ (cores, grade, uma peca por
modulo, decalques, catalogo); aqui so a entrada e a ordem de gravacao.
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_23_brejo_decoracao_partes.catalogo import pecas  # noqa: E402
from revisao_23_brejo_decoracao_partes.cores import N  # noqa: E402
from revisao_23_brejo_decoracao_partes.decalques import decalques  # noqa: E402
from revisao_23_brejo_decoracao_partes.grade import distintos, tira  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)


def main():
    ps = pecas()
    ims = {}
    for nome, gs in ps.items():
        d = distintos(gs)
        print("%-24s %2d quadros, %2d distintos" % (nome, len(gs), d))
        if len(gs) == N:
            assert d == N, nome
        ims[nome] = tira(gs)
    ims["ambiente/decalques_brejo"] = decalques()
    z = 4
    W = max(i.width for i in ims.values())
    H = sum(i.height + 6 for i in ims.values())
    prev = Image.new("RGBA", (W, H), (90, 105, 136, 255))
    y = 0
    for im in ims.values():
        prev.alpha_composite(im, (0, y))
        y += im.height + 6
    prev.resize((W * z, H * z), Image.NEAREST).save(os.path.join(OUT, "revisao_23_brejo_decoracao.png"))
    if "--salvar" in sys.argv:
        for nome, im in ims.items():
            im.save(os.path.join(ARTE, nome + ".png"))
        print("gravados:", ", ".join(ims))


if __name__ == "__main__":
    main()
