"""Revisao de arte, lote 9: bichos da fazenda (galinha, porco, ovelha, vaca) e o balaozinho '...'.

Cada bicho e montado por PARTES (corpo, cabeca, rabo, asa/orelha, pernas) numa grade de
caracteres na escala do jogo (1 px do mapa = 1 px do jogo). O desenho final sai do render() de
animais_partes/mapa.py: luz de cima/esquerda automatica nos materiais com rampa e contorno de 1 px em volta
da silhueta, na cor da familia 'bicho' (3e2731, pixelkit.CONTORNO). So cores da Endesga 32.
Todos olham para a DIREITA (o jogo espelha) e pisam na ultima linha do quadro (pivo do jogo:
meio da largura, ultima linha), igual as tiras antigas.

Tiras gravadas (cada uma com 16 quadros, 16 desenhos diferentes, em laco):
  <bicho>.png        parado (respira, pisca, rabo, orelha, bica/fuça/pasta)  -> animal.gd, cutscene
  <bicho>_fala.png   falando (boca abrindo e cabeca balancando)              -> animal.gd
  <bicho>_susto.png  susto (olhos arregalados, pelos/penas eriçados, pulinho) -> cutscene (lote 8)
  galinha_corre.png  galinha fugindo (pernas em ciclo, asas batendo)          -> cutscene (lote 8)
  balao_fala.png     16x16: balaozinho '...' com os pontos acendendo e o balao subindo 1 px
A tira parada continua com o nome antigo e 16 quadros (cutscene_inicial.gd conta 16 quadros).

Uso: python tools/arte/revisao_09_bichos.py [--salvar]
  previa: tools/arte/saida/revisao_09.png (folha ampliada) + GIFs revisao_09_<tira>.gif
  --salvar: grava as tiras 1:1 em assets/sprites/arte/ (PIL direto)
As partes ficam em tools/arte/revisao_09_bichos_partes/ (grade, um modulo por bicho e as tiras
dele, balao, catalogo, conferencia, previa); aqui so a entrada e a ordem de gravacao."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from animais_partes.imagens import salva_folha, tira_pil  # noqa: E402
from revisao_09_bichos_partes.catalogo import N, pecas  # noqa: E402
from revisao_09_bichos_partes.conferencia import confere_com_verificador, relata_tira  # noqa: E402
from revisao_09_bichos_partes.previa import grava_gif  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
ESCALA_FOLHA = 5


def main():
    os.makedirs(OUT, exist_ok=True)
    p = pecas()
    tiras = {}
    ok = True
    for nome, qs in p.items():
        ok = relata_tira(nome, qs) and ok
        tiras[nome] = tira_pil(qs)
        grava_gif(OUT, nome, qs)
    salva_folha(tiras, N, ESCALA_FOLHA, os.path.join(OUT, "revisao_09.png"))
    # conferencia com o verificador do lote 0 (catalogo das tiras novas injetado)
    ok = confere_com_verificador(tiras, os.path.join(OUT, "revisao_09_tiras")) and ok
    if "--salvar" in sys.argv:
        for nome, t in tiras.items():
            t.save(os.path.join(ARTE, nome + ".png"))
        print("salvo em assets/sprites/arte/: " + ", ".join(n + ".png" for n in tiras))
    print("ok" if ok else "COM ERROS")


if __name__ == "__main__":
    main()
