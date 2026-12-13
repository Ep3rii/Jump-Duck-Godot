"""Revisao de arte, lote 2: inimigos comuns redesenhados direto em pixels do jogo (1:1),
16 desenhos REALMENTE diferentes em cada animacao, com aviso (grito) e derrota.

Pecas (gravadas com --salvar em assets/sprites/arte/, 1 px do arquivo = 1 px do jogo):
  raposa.png       736x17   quadro 23x17  trote 0-15, derrota 16-31 (achata, quica, gira, de costas, some)
  jacare.png      1536x14   quadro 32x14  nado 0-15, mordida 16-31, derrota 32-47 (vira e afunda)
  gaviaozinho.png 1728x29   quadro 27x29  voo 0-15, rasante 16-31, grito 32-47, derrota 48-63
                                          (PIVO (13,14))
  aguia.png       3552x37   quadro 37x37  voo 0-15, mergulho 16-31, presa no chao 32-47,
                                          grito 48-63, presa na parede 64-79, derrota 80-95
                                          (PIVO (18,18), PIVO_PRESA (27,28), PIVO_PAREDE (33,18))
  As aves sao desenhadas num quadro grande e recortadas com 1 px vazio em volta da uniao de todos
  os quadros (nada cortado); o script FALHA (e nao grava) se algum desenho encostar na borda.
  tontura.png      192x12   quadro 12x12  3 estrelinhas girando (centro (6,6) = topo da cabeca)

Estilo: o das pecas boas recentes (fazenda.py, torre_rei.py, animais.py): cores chapadas da
Endesga 32, luz de cima/esquerda, contorno de 1 px na cor da familia (3e2731 nos bichos; o
jacare segue o verde-escuro 193c3e do jacare chefe), juntas internas em meio-tom.
As aves sao um "boneco" de poligonos (corpo, cabeca, cauda, duas asas de dois segmentos com
penas na borda de tras): cada quadro tem os angulos proprios, entao nada e repetido e da para
girar o boneco inteiro (rasante, mergulho, presa, rodopio da derrota) sem girar pixels.

Uso: python tools/arte/revisao_02_inimigos.py [--salvar]
     previa em tools/arte/saida/revisao_02.png e GIFs revisao_02_*.gif
As partes ficam em tools/arte/revisao_02_inimigos_partes/ (grade, boneco de ave, raposa, jacare,
tontura, montagem, conferencia, previa); aqui so a entrada e a ordem de gravacao."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_02_inimigos_partes.catalogo import BLOCOS, pecas  # noqa: E402
from revisao_02_inimigos_partes.conferencia import confere, confere_borda  # noqa: E402
from revisao_02_inimigos_partes.grade import salva_png, tira  # noqa: E402
from revisao_02_inimigos_partes.previa import previa  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)


def main():
    p = pecas()
    ok = True
    for nome, blocos in BLOCOS.items():
        ok &= confere(nome, p[nome], blocos)
        ok &= confere_borda(nome, p[nome])
    previa(p, OUT)
    if "--salvar" in sys.argv and ok:
        for nome, quadros in p.items():
            salva_png(tira(quadros), os.path.join(ARTE, nome + ".png"))
        print("salvo em assets/sprites/arte/:", ", ".join(sorted(p)))
    print("ok" if ok else "ATENCAO: bloco com quadro repetido ou desenho cortado na borda")
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
