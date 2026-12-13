"""Revisao de arte, lote 34: DECORACAO DA TORRE (enche a Escadaria e o Vento Forte, fase6/fase7).

Pecas novas (1 px do arquivo = 1 px do jogo, so Endesga 32, alfa 0/255; as animadas tem 16
quadros DISTINTOS). Nada colide: e tudo enfeite de scripts/cenario/decoracao.gd (tipos 24..36). Ancora:
CHAO = origem no meio da base (a ultima linha, o contorno, assenta no chao); PAREDE/TETO = origem
no meio da borda de cima (o ponto onde a peca fica presa); TEIA = origem no canto de cima.

  cenario/estante.png        32x48  x2 estatico   estante de livros (madeira 733e39/b86f50,
                             lombadas coloridas, frascos e livros deitados; 2 arrumacoes,
                             escolhidas pela posicao). CHAO. Contorno 3e2731.
  cenario/barril.png         16x18  x2 estatico   barril em pe com aros de ferro; o 2o tem a
                             coroa do Rei pintada. CHAO. Contorno 3e2731.
  cenario/barris_pilha.png   40x32  x1 estatico   tres barris deitados (fundos redondos com aro,
                             tabuas e batoque) com calcos. CHAO. Contorno 3e2731.
  cenario/armadura.png       30x46  x16 anim      armadura de pe num pedestal, com tabardo do Rei
                             e alabarda; a pluma do elmo e a flamula da alabarda balancam no
                             vento da torre (fases diferentes). CHAO (o meio da base e o meio do
                             pedestal, x 12 do quadro). Contorno 181425.
  cenario/correntes.png      24x48  x16 anim      duas correntes que balancam como pendulo (uma
                             com gancho, outra com argola), presas no alto. TETO.
  cenario/corrente_elo.png   24x16  x1 estatico   trecho reto das mesmas duas correntes (repete
                             para cima: correntes mais longas). Contorno 181425.
  cenario/tapecaria.png      24x56  x16 anim      tapecaria longa do Rei (carmim com borda de ouro,
                             gaviao coroado, losangos e franja com borlas) ondulando no vento.
                             PAREDE (o meio da vara). Contorno 3e2731.
  cenario/caixotes.png       32x32  x2 estatico   caixotes de fundo empilhados (madeira escura, com
                             tabuas deitadas e cantoneiras de ferro: NAO e a caixa de pegar, que e
                             clara com X). CHAO. Contorno 3e2731.
  cenario/retrato_rei.png    24x30  x1 estatico   retrato do Rei Gaviao (de perfil, coroa e capa
                             vermelha) em moldura de ouro, pendurado num prego por um arame.
                             PAREDE (o prego, x 12 y 0). Contorno 3e2731.
  cenario/janela_grade.png   24x32  x16 anim      janela em arco com grade de ferro: ceu da noite
                             com lua, estrelas piscando e uma nuvem passando. PAREDE. Contorno
                             181425. Solta uma luz fria fraca (decoracao.gd luzes()).
  cenario/teia.png           32x32  x16 anim, 2 linhas: linha 0 = canto de cima a ESQUERDA
                             (origem no canto de cima a esquerda), linha 1 = espelhada (canto de
                             cima a direita, origem no canto de cima a direita). Fios 8b9bb4/
                             c0cbdc com uma gota de orvalho correndo pelo fio e uma aranha que
                             desce e sobe. Sem contorno nos fios (familia None, como efeito).
  cenario/velas.png          16x16  x16 anim      tres velas de alturas diferentes com cera
                             escorrida e chamas que tremem cada uma num tempo. CHAO. Contorno
                             3e2731. Acende o escuro (luzes()).
  cenario/candelabro.png     18x40  x16 anim      candelabro de ferro de pe com tres velas. CHAO.
                             Contorno 181425. Acende o escuro (luzes()).
  cenario/escudo.png         28x28  x3 estatico   escudo de parede com duas espadas cruzadas atras
                             (3 brasoes: gaviao do Rei, cruz, faixa), escolhido pela posicao.
                             PAREDE (o meio do topo da peca). Contorno 181425.

Uso: python tools/arte/revisao_34_torre_decor.py [--salvar]
  sem argumento: previa ampliada em tools/arte/saida/revisao_34_torre_decor.png (+ _quadros.png)
  --salvar: grava os PNGs acima (so se paleta, alfa e quadros distintos passarem).
As pecas ficam em tools/arte/revisao_34_torre_decor_partes/ (uma por peca, mais cores, grade,
catalogo, montagem e previa); aqui so a entrada e a ordem de gravacao.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_34_torre_decor_partes.catalogo import pecas  # noqa: E402
from revisao_34_torre_decor_partes.montagem import confere_peca, tira  # noqa: E402
from revisao_34_torre_decor_partes.previa import previa  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)


def main():
    ps = pecas()
    ok_tudo = True
    imgs = {}
    for nome, (gs, linhas, anim) in ps.items():
        im = tira(gs, linhas)
        imgs[nome] = im
        ok, texto = confere_peca(nome, gs, linhas, anim, im)
        ok_tudo = ok_tudo and ok
        print(texto)
    previa(ps, ARTE, OUT)
    print("previa: tools/arte/saida/revisao_34_torre_decor.png (+ _quadros.png)")
    if "--salvar" not in sys.argv:
        return
    if not ok_tudo:
        print("NAO gravei: corrija os avisos acima")
        return
    for nome, im in imgs.items():
        dest = os.path.join(ARTE, nome + ".png")
        im.save(dest)
        print("gravado", os.path.relpath(dest, ROOT))


if __name__ == "__main__":
    main()
