"""Inimigos comuns em pixel art 16x16 (Endesga 32), 16 quadros por animacao:
  - raposa e jacare: desenhados direto em pixels do jogo (mapa fixo + pernas/cauda/boca em
    codigo) e ampliados 2x, para o reduz2 so amostrar (nada some no contorno refeito);
  - gaviaozinho e aguia: ave() desenha na grade de 32 (o gaviao chefe, em chefes.py, usa a
    mesma ave()); depois em16() faz a reducao aqui mesmo e retoque_ave() redesenha a mao, no
    tamanho do jogo, bico, patas, olho, luz de cima e juntas internas; o mergulho e o bico
    preso da aguia sao desenhados direto em pixels do jogo (aguia_mergulho, aguia_presa).
Grade: 2 px do desenho = 1 px do jogo. Gravados em assets/sprites/arte/ (com --salvar).
Uso: python tools/arte/inimigos.py [--salvar]   (previas em tools/arte/saida/)
As partes ficam em tools/arte/inimigos_partes/ (uma por responsabilidade); aqui so a entrada."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from inimigos_partes.catalogo import pecas  # noqa: E402
from inimigos_partes.desenho_16 import tira  # noqa: E402
from inimigos_partes.previa import folha  # noqa: E402
from pixelkit.canvas import Canvas  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)
ESCALA_GRAVADA = 4  # o save() reduz 4x de volta (1 px do arquivo = 1 px do jogo)


def main():
    # a arte deste script foi refeita por um revisao_*.py; --salvar sozinho regravaria a versao velha
    if "--salvar" in sys.argv and "--antigo" not in sys.argv:
        print("substituido por revisao_02_inimigos.py; use --antigo para forcar")
        return
    p = pecas()
    folha(p, ARTE, OUT)
    if "--salvar" in sys.argv:
        for nome, quadros in p.items():
            t = tira(quadros)
            big = Canvas(t.w * ESCALA_GRAVADA, t.h * ESCALA_GRAVADA)
            big.blit(t, 0, 0, ESCALA_GRAVADA)
            big.save(os.path.join(ARTE, nome + ".png"))
        print("salvo em assets/sprites/arte/:", ", ".join(sorted(p)))
    print("ok")


if __name__ == "__main__":
    main()
