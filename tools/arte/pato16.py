"""Animacoes do pato em 16x16 com pelo menos 15 quadros cada (16 por animacao).
Os quadros intermediarios saem dos mesmos numeros que desenham as poses aprovadas
(tools/arte/pato_partes/: posicao e altura de cada pe, subida do corpo, pose da asa), interpolados
na grade de 32 e reduzidos para 16 pelo pixelkit (contorno de 1 px refeito, paleta Endesga 32).
Depois o acabamento() repinta em 16 o que a reducao estraga: bico 3x2 laranja, olho #181425,
contorno #262b44, pes #feae34/#f77622 e furos. Dano e morte saem do pato parado acabado,
tingido ja com cores da Endesga 32 (olho fechado de dor; olho em X e pes pedalando na morte).
A pata (cutscene_arte.py) usa estes mesmos quadros.
Em 16x16 cada pe so anda de 1 em 1 pixel, entao parte dos quadros fica igual a vizinha: o
script conta e imprime quantos desenhos diferentes cada animacao tem.
Uso: python tools/arte/pato16.py [--salvar]   (previa e GIFs em tools/arte/saida/)
As partes ficam em tools/arte/pato16_partes/ (cores, grade, acabamento, interpolacao, parado,
movimento, dano e morte, mergulho, olhar, coragem, catalogo); aqui so a entrada."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.canvas import Canvas  # noqa: E402
from pixelkit.gif import save_gif  # noqa: E402
from pato16_partes.catalogo import pecas  # noqa: E402  (previa16.py chama pato16.pecas())
from pato16_partes.cores import N  # noqa: E402
from pato16_partes.grade import distintos, tira  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)
FUNDO_DA_FOLHA = (118, 194, 246, 255)


def main():
    # a arte deste script foi refeita por um revisao_*.py; --salvar sozinho regravaria a versao velha
    if "--salvar" in sys.argv and "--antigo" not in sys.argv:
        print("substituido por revisao_01_pato.py; use --antigo para forcar")
        return
    p = pecas()
    linhas = []
    for nome, qs in p.items():
        print("%-14s %d quadros, %d desenhos diferentes" % (nome, len(qs), distintos(qs)))
        linhas.append(tira(qs))
        save_gif(os.path.join(OUT, "%s_16.gif" % nome), qs, delay_cs=6, scale=8, bg=(118, 194, 246))
    folha = Canvas(16 * N + 4, len(linhas) * 18 + 2)
    for y in range(folha.h):
        for x in range(folha.w):
            folha.px[y][x] = FUNDO_DA_FOLHA
    for i, t in enumerate(linhas):
        folha.blit(t, 2, 2 + i * 18)
    big = Canvas(folha.w * 6, folha.h * 6)
    big.blit(folha, 0, 0, 6)
    big.save(os.path.join(OUT, "pato16_quadros.png"))
    if "--salvar" in sys.argv:
        for nome, qs in p.items():
            t = tira(qs)
            big = Canvas(t.w * 8, t.h * 8)  # o save() reduz 4x e depois 2x (identidade aqui)
            big.blit(t, 0, 0, 8)
            big.save(os.path.join(ARTE, nome + ".png"))
        print("salvo em assets/sprites/arte/")
    print("ok")


if __name__ == "__main__":
    main()
