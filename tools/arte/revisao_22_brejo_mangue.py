"""Revisao de arte, lote 22 (BREJO): RAIZES DE MANGUE, a peca grande organica que troca a coluna
de pedra de nadar por baixo da fase 3 (fase2.tscn). Mesmo desafio: o mangue e solido da
superficie para cima (e um pouco para baixo d'agua) e aberto embaixo, para passar mergulhando.

Pecas (1 px do arquivo = 1 px do jogo, so Endesga 32, alfa 0/255), todas com 48 px de largura:
o MIOLO solido tem 32 px (x 8..39 do quadro = os 2 blocos de colisao de scripts/objetos/raizes_mangue.gd)
e 8 px de cada lado sao raizes finas que se abrem para fora (enfeite, nao colidem).
  cenario/mangue_tronco.png  48x16, 2 quadros (variacoes que emendam na vertical): tronco
                             retorcido com casca 733e39/b86f50, luz c28569 do lado esquerdo,
                             sulcos 3e2731, musgo e raizes aereas finas descendo pelos lados.
  cenario/mangue_base.png    48x32, 16 quadros: a linha d'agua fica na linha 16 do quadro. O tronco
                             se abre em raizes-escora em arco que entram na agua; entre elas, dentro
                             do miolo, a sombra do emaranhado (3e2731). Da linha 16 para baixo tudo
                             fica afogado (265c42/193c3e). Mexe: a nata 3e8948 batendo nas raizes e
                             as marolas saindo dos dois lados.
  cenario/mangue_raizes.png  48x16, 1 quadro (emenda na vertical): emaranhado afogado do miolo
                             (fundo 193c3e, raizes 265c42/3e8948) com as raizes finas dos lados.
  cenario/mangue_pontas.png  48x16, 16 quadros: o fim do emaranhado (borda irregular em cima) e as
                             pontas das raizes penduradas no vao de mergulho, balancando 1 px cada
                             uma no seu tempo. Fica logo ABAIXO do solido (nao colide).
Contorno de madeira 3e2731 fora d'agua e 193c3e (familia folha) dentro d'agua.

Uso: python tools/arte/revisao_22_brejo_mangue.py [--salvar]
  sem argumento: previa ampliada em tools/arte/saida/revisao_22_brejo_mangue.png (com o mangue
  montado numa agua do brejo, como na fase 3)
  --salvar: grava os 4 PNGs em assets/sprites/arte/cenario/
As partes ficam em tools/arte/revisao_22_brejo_mangue_partes/ (cores, grade, formas, tronco,
base, emaranhado, montagem); aqui so a entrada e a ordem de gravacao.
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_22_brejo_mangue_partes.base import base  # noqa: E402
from revisao_22_brejo_mangue_partes.cores import N  # noqa: E402
from revisao_22_brejo_mangue_partes.emaranhado import pontas, raizes  # noqa: E402
from revisao_22_brejo_mangue_partes.grade import distintos, img, tira  # noqa: E402
from revisao_22_brejo_mangue_partes.montagem import montagem  # noqa: E402
from revisao_22_brejo_mangue_partes.tronco import tronco  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)


def main():
    t = tira([tronco(0), tronco(1)])
    bq = [base(f) for f in range(N)]
    pq = [pontas(f) for f in range(N)]
    r = img(raizes())
    for nome, qs in (("mangue_base", bq), ("mangue_pontas", pq)):
        d = distintos(qs)
        print("%-14s %d desenhos distintos" % (nome, d))
        assert d == N, nome
    b = tira(bq)
    p = tira(pq)
    z = 4
    cenas = [montagem(t, b, r, p, f, ARTE) for f in (0, 6, 11)]
    W = sum(cn.width for cn in cenas) + 8 * len(cenas)
    H = max(cn.height for cn in cenas)
    prev = Image.new("RGBA", (max(W, b.width), H + 32 + 8 + 16 + 8), (40, 40, 40, 255))
    x = 0
    for cn in cenas:
        prev.alpha_composite(cn, (x, 0))
        x += cn.width + 8
    prev.alpha_composite(b, (0, H + 8))
    prev.alpha_composite(p, (0, H + 8 + 32 + 4))
    prev.resize((prev.width * z, prev.height * z), Image.NEAREST).save(
        os.path.join(OUT, "revisao_22_brejo_mangue.png"))
    if "--salvar" in sys.argv:
        d = os.path.join(ARTE, "cenario")
        t.save(os.path.join(d, "mangue_tronco.png"))
        b.save(os.path.join(d, "mangue_base.png"))
        r.save(os.path.join(d, "mangue_raizes.png"))
        p.save(os.path.join(d, "mangue_pontas.png"))
        print("gravados cenario/mangue_tronco, mangue_base, mangue_raizes e mangue_pontas")


if __name__ == "__main__":
    main()
