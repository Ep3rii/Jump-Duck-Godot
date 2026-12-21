"""Revisao de arte, lote 3: itens e coletaveis (1:1, Endesga 32, contorno da familia).

Pecas (todas desenhadas pixel a pixel em 1:1; 1 px do arquivo = 1 px do jogo):
  chave          256x16  16 quadros: chave comum de prata em pe girando no eixo vertical (frente,
                         perfil fino, verso; a espessura aparece do lado que gira para longe) e
                         cintilar nos quadros 1-2. Quadro 0 = pose de frente do HUD.
  chave_dourada  256x16  16 quadros: a chave do Rei (cabeca com rubi) no mesmo giro, 16 poses
                         unicas, rubi pulsando, brilho nos quadros 1-2. Quadro 0 = pose do HUD.
  vida           256x16  16 quadros: coracao de vida extra, batida dupla (cresce 1 px por vez) e
                         pausa com um reflexo passando. Laco.
  flor           256x16  16 quadros: rosa plantada (base do caule fixa em y=15), cabeca e folhas
                         balancando com fases proprias e uma estrelinha girando em volta.
  brilho         256x16  16 quadros (sem laco): ponto que abre em cruz, vira anel e solta faiscas
                         que caem e somem. Sem contorno (efeito).
  brilho_mini    128x8   16 fases da estrelinha de item: ponto, cruz, xis, cruz, ponto, some.
  coracao_hud    320x72  3 linhas de 16 quadros de 20x24 (o coracao com folga): 0 ganhar (enche de baixo para cima), 1 perder
                         (racha, as metades caem, fica o vazio), 2 pulsar (ultima vida, laco).
                         Comeca/termina nos desenhos do coracao.png (cheio = quadro 0, vazio = 1).
  estrela_ganha  256x16  16 quadros (sem laco): estrela vazia enchendo, flash, faiscas e assenta
                         no desenho de estrela.png quadro 0.
  estrela        32x16   cheia e vazia, agora com contorno 3e2731 nas duas.
  feno           16x16   o mesmo fardo, contorno externo 3e2731 (como a caixa); 733e39 so dentro.

Uso: python tools/arte/revisao_03_itens.py [--salvar]
  previa em tools/arte/saida/revisao_03.png e GIFs revisao_03_<peca>.gif; --salvar grava os PNG
  1:1 em assets/sprites/arte/ com PIL (sem passar pelo reduz2 do pixelkit).
As pecas ficam em tools/arte/revisao_03_itens_partes/ (uma por responsabilidade); aqui so a entrada."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.gif import save_gif  # noqa: E402
from revisao_03_itens_partes.catalogo import pecas  # noqa: E402
from revisao_03_itens_partes.previa import FUNDOS, grade_img, previa  # noqa: E402
from revisao_03_itens_partes.quadros import N, distintos, lado  # noqa: E402
from torre_rei_partes.cores import PAL  # noqa: E402
from torre_rei_partes.imagens import canvas  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")


def main():
    os.makedirs(OUT, exist_ok=True)
    p = pecas(ARTE)
    for nome, linhas in p.items():
        for li, qs in enumerate(linhas):
            confere_e_anima(nome, li, qs, len(linhas) > 1)
    previa(p, OUT)
    if "--salvar" in sys.argv:
        for nome, linhas in p.items():
            grade_img(linhas).save(os.path.join(ARTE, nome + ".png"))
        print("salvo em assets/sprites/arte/:", ", ".join(sorted(p)))
    print("ok")


def confere_e_anima(nome, li, qs, varias_linhas):
    """Paleta de todos os quadros; nas animacoes, quadros distintos e o GIF de previa."""
    for px in (px for qd in qs for row in qd for px in row):
        assert px is None or px in PAL, (nome, px)
    if len(qs) < N:
        return
    d = distintos("%s[%d]" % (nome, li), qs)
    print("%-14s linha %d: %2d quadros, %2d distintos" % (nome, li, len(qs), d))
    w, h = lado(qs[0])
    save_gif(os.path.join(OUT, "revisao_03_%s%s.gif" % (nome, "_%d" % li if varias_linhas else "")),
             [canvas(q) for q in qs], delay_cs=8, scale=12 if w > 8 else 20,
             bg=FUNDOS[0])


if __name__ == "__main__":
    main()
