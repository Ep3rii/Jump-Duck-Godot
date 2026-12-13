"""Chefes na pixel art quadradinha (lote 2): jacare gigante (Fase 3) e gaviao chefe (Fase final).
Tamanho: 64x64 por quadro na grade (32x32 no jogo); o jacare gigante tem 144x64 (72x32 no jogo,
bem comprido) e a tira dele tem 5 linhas, uma por estagio de dano (como todo quadro dele e uma
ampliacao 2x, o reduz2 so amostra e o QUADRO_32 do pixelkit nao atrapalha). O
gaviao chefe segue a mesma ideia: 96x96 na grade (48x48 no jogo, gordo), todas as poses desenhadas direto em
pixel do jogo e ampliadas 2x, e a tira tem 5 linhas de dano (G_NIVEIS).
Estilo: formas simples em blocos (retangulos de cantos arredondados), contorno de 1 px na cor
escura do material, cor so para detalhe (olho, dente, bochecha, estrelas).
Uso: python tools/arte/chefes.py [--salvar]   (previas em tools/arte/saida/)
As partes ficam em tools/arte/chefes_partes/ (uma por responsabilidade); aqui so a entrada."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from chefes_partes.catalogo import pecas  # noqa: E402
from inimigos_partes.desenho_16 import tira  # noqa: E402
from pixelkit.canvas import Canvas  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)
ESCALA_PREVIA = 2


def main():
    # a arte deste script foi refeita por um revisao_*.py; --salvar sozinho regravaria a versao velha
    if "--salvar" in sys.argv and "--antigo" not in sys.argv:
        print("substituido por revisao_05_chefes.py; use --antigo para forcar")
        return
    p = pecas()
    for nome, qs in p.items():
        t = tira(qs)
        big = Canvas(t.w * ESCALA_PREVIA, t.h * ESCALA_PREVIA)
        big.blit(t, 0, 0, ESCALA_PREVIA)
        big.save(os.path.join(OUT, "%s.png" % nome))
    if "--salvar" in sys.argv:
        for nome, qs in p.items():
            tira(qs).save(os.path.join(ARTE, nome + ".png"))
        print("salvo:", ", ".join(sorted(p)))
    print("ok")


if __name__ == "__main__":
    main()
