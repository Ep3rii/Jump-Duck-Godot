"""Gera as animacoes do pato na categoria "plana crocante" a partir dos sprites originais
(tools/arte/originais/spr_player*.png, quadros de 32x32 com origem 16,23):
  1. dobra cada quadro (grade 32 -> 64 px de "meio pixel");
  2. tira o contorno de fora (pixels de contorno que encostam no vazio, inclusive na diagonal)
     e desenha um contorno novo de 1 px em volta do miolo, seguindo so as bordas;
  3. arredonda os degraus de 2 px das curvas (a ponta da cauda fica viva);
  4. encaixa todos os quadros no mesmo ponto do pato parado aprovado (sem tremer) e amplia 4x.
Uso: python tools/arte/pato.py correndo   (gera a tira em assets/sprites/arte/ so com --salvar;
     sem isso, so as previas em tools/arte/saida/).
As partes ficam em tools/arte/pato_partes/: reconstrucao (este processo), e a corrida, a limpeza
do contorno e o pulo com a asa na grade de 32, de onde o pato16.py tira as poses aprovadas. As
versoes intermediarias (corrida de 8 quadros, pulos v2/v3, variantes de asa, dano e morte na
grade de 32) sairam: ficavam depois do main() e nada mais as chamava."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.canvas import Canvas  # noqa: E402
from pixelkit.gif import save_gif  # noqa: E402
from pato_partes.reconstrucao import build, upscale  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(HERE, "saida")
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
os.makedirs(OUT, exist_ok=True)


def main():
    anim = sys.argv[1] if len(sys.argv) > 1 else "correndo"
    frames, fps = build(anim)
    big = [upscale(f, 4) for f in frames]
    strip = Canvas(128 * len(big), 128)
    for i, b in enumerate(big):
        strip.blit(b, i * 128, 0)
    strip.save(os.path.join(OUT, "pato_%s.png" % anim))
    prev = Canvas(strip.w * 2 + 16 * (len(big) - 1), 256)
    for i, b in enumerate(big):
        prev.blit(b, i * (256 + 16), 0, 2)
    prev.save(os.path.join(OUT, "pato_%s_quadros_2x.png" % anim))
    save_gif(os.path.join(OUT, "pato_%s.gif" % anim), big, delay_cs=int(round(100 / fps)), scale=2,
             bg=(191, 228, 250))
    if "--salvar" in sys.argv:
        strip.save(os.path.join(ARTE, "pato_%s.png" % anim))
        print("salvo em assets/sprites/arte/pato_%s.png" % anim)
    print("ok", anim, len(frames), "quadros a", fps, "fps")


if __name__ == "__main__":
    main()
