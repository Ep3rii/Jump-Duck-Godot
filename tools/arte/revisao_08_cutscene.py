"""Revisao de arte, lote 8: cutscenes e a Pata (1 px do arquivo = 1 px do jogo, Endesga 32).

Pecas (todas desenhadas direto em pixels do jogo, luz de cima/esquerda):
  pata.png            96 quadros 16x16 (contorno 262b44, o mesmo do pato):
                        0-15 parada, 16-31 andando, 32-47 feliz (pulinhos), 48-63 agarrada
                        (pendurada nas garras), 64-79 recebe (abraca o buque), 80-95 pulo alegre
  casal_final.png     16 quadros 36x16: o pato (quadros de pato_parado.png) e a Pata de bico
                        encostado, pes a 18 px, coracaozinho subindo
  sombra_gaviao.png   16 quadros 48x8: sombra do gaviao no chao (193c3e em pontilhado)
  exclamacao.png      16 quadros 16x16: '!' de susto (estalo, tremida e some), contorno 3e2731
  coracao_grande.png  16 quadros 32x32: o coracao do encontro crescendo (16 tamanhos)
  flor_unica.png      16 quadros 16x16: a flor que o pato da (caule 193c3e, flor 3e2731)
  buque_pequeno.png   16 quadros 16x16: 3 flores embrulhadas
  fundo/ceu_poente.png        6 colunas de 1 px x 216: o ceu de cada degrau de luz (0 = tarde,
                              5 = noite), faixas da paleta com transicao em linhas alternadas
  fundo/montanhas_poente.png, fundo/nuvem_grande_poente.png, fundo/nuvem_media_poente.png,
  fundo/topo_torre_poente.png, ninho_poente.png
                      a camada original repintada em 6 degraus de luz, empilhados na vertical
                      (linha k = degrau k). As cores de cada degrau saem de tabelas da paleta (nada
                      de multiplicar cor no jogo). Sao geradas a partir dos PNG atuais de cada
                      camada: se o lote dos fundos refizer montanhas/nuvens/tileset_pedra, rode
                      este script de novo.
  pata_poente, casal_final_poente, pato_parado_poente, pato_correndo_poente, pato_entrega_poente,
  flor_unica_poente, buque_pequeno_poente, buque_grande_poente
                      os personagens com a luz do poente: a tira inteira repintada nos 6 degraus
                      (empilhados), pela tabela LUZ_PERSONAGEM (so cores da paleta; os contornos
                      nao mudam). As do pato e do buque_grande saem dos PNG atuais (lote 1 e
                      fazenda.py): se forem refeitas, rode este script de novo.
O buque_grande (fazenda.py) ja tem 16 desenhos distintos e nao e regravado aqui.

Uso: python tools/arte/revisao_08_cutscene.py [--salvar]
  previa: tools/arte/saida/revisao_08.png, revisao_08_poente.png, revisao_08_cena_poente.png
          (a cena final em cada degrau) e revisao_08_<peca>.gif
  --salvar: grava os PNG 1:1 (PIL) em assets/sprites/arte/

As pecas ficam em tools/arte/revisao_08_cutscene_partes/ (uma por responsabilidade); aqui so a
entrada."""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_08_cutscene_partes.catalogo import pecas  # noqa: E402
from revisao_08_cutscene_partes.cores import PAL  # noqa: E402
from revisao_08_cutscene_partes.grade import N  # noqa: E402
from revisao_08_cutscene_partes.imagens import confere, gif, tira_img  # noqa: E402
from revisao_08_cutscene_partes.poente_cenario import ALTURA_TELA, poente  # noqa: E402
from revisao_08_cutscene_partes.poente_personagens import poente_personagens  # noqa: E402
from revisao_08_cutscene_partes.previa import folha_previa, previa_cena, previa_poente  # noqa: E402
from revisao_08_cutscene_partes.repintura import DEGRAUS  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)


def confere_animacoes(p):
    for k, nome in enumerate(("parada", "andando", "feliz", "agarrada", "recebe", "pulo")):
        bloco = p["pata"][k * N:(k + 1) * N]
        confere("pata/" + nome, bloco)
        gif(OUT, "pata_" + nome, bloco, 90 if k in (0, 4) else 60)
    for nome in ("casal_final", "sombra_gaviao", "exclamacao", "coracao_grande", "flor_unica",
                 "buque_pequeno"):
        confere(nome, p[nome])
        fundo = (62, 137, 72) if nome == "sombra_gaviao" else (118, 194, 246)
        gif(OUT, nome, p[nome], 80, 5 if nome == "coracao_grande" else 8, fundo)


def confere_poente(pn):
    for nome, im in pn.items():
        w, h = im.size
        px = im.load()
        ruins = [px[x, y] for y in range(h) for x in range(w)
                 if px[x, y][3] not in (0, 255) or (px[x, y][3] and px[x, y][:3] not in PAL)]
        print("%-28s %dx%d%s" % (nome, w, h, "  FORA DA PALETA/ALFA: %d px" % len(ruins) if ruins else ""))


def main():
    p = pecas(ARTE)
    confere_animacoes(p)
    folha = folha_previa(p)
    folha.resize((folha.size[0] * 4, folha.size[1] * 4), Image.NEAREST).save(
        os.path.join(OUT, "revisao_08.png"))
    pn = poente(ARTE)
    pp = poente_personagens(p, ARTE)
    previa_cena(pn, pp).resize((DEGRAUS * 96 * 3, 100 * 3), Image.NEAREST).save(
        os.path.join(OUT, "revisao_08_cena_poente.png"))
    previa_poente(pn).resize((DEGRAUS * 64 * 3, ALTURA_TELA * 3), Image.NEAREST).save(
        os.path.join(OUT, "revisao_08_poente.png"))
    pn.update(pp)
    confere_poente(pn)
    if "--salvar" in sys.argv:
        for nome, qs in p.items():
            tira_img(qs).save(os.path.join(ARTE, nome + ".png"))
        for nome, im in pn.items():
            im.save(os.path.join(ARTE, nome + ".png"))
        print("salvo:", ", ".join(sorted(list(p) + list(pn))))
    print("ok")


if __name__ == "__main__":
    main()
