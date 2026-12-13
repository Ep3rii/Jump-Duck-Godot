"""Revisao de arte, lote 32: jacare gigante redesenhado (boca longa, mordida presa no tronco).

Regrava assets/sprites/arte/chefe_jacare.png INTEIRO (nao copia nada dos lotes 5 e 14, que
ficam so como historico: NAO rode revisao_05_chefes.py / revisao_14_jacare.py com --salvar
depois deste, eles gravariam a tira antiga por cima).

Quadro de 88x36 (era 72x32): focinho comprido de jacare de verdade (cranio de 12 px + focinho de
16 px, afinando ate a ponta, com a narina em calombo e o 4o dente de baixo aparecendo por fora
da boca fechada) e 4 linhas livres em cima e embaixo para nada sair do quadro (salto inclinado,
estrelas, cauda batendo). Barriga na linha 30 (PIVO = (44, 30) em scripts/chefes/jacare_chefe.gd) em
TODOS os quadros do corpo parado: nado, mordida, preso e desmaiado nao sobem nem descem o corpo.
O desenho vai da coluna 2 a 85 (2 px de folga dos lados para o recuo do dano).

112 quadros por linha, 16 por estado (QUADROS em scripts/chefes/jacare_chefe.gd):
    0..15 nado      uma onda corre pela cauda (amplitude crescendo ate a ponta), cristas
                    subindo e descendo cada uma na sua fase, patas remando em fase oposta,
                    cabeca respirando 1 px, pisca 1 vez; marola na ponta da cauda
   16..31 salto     uma pose por fase do arco: 16 = saindo da agua (focinho para cima) .. 31 =
                    caindo (focinho para baixo); boca aberta, patas esticadas, pingos caindo
   32..47 mordida   o aviso do bote: a boca abre em 16 passos (32 = fechada, tambem usado no
                    estalo da mordida que acerta o pato; 47 = escancarada, igual ao preso)
   48..63 preso     a boca CRAVADA no tronco: maxila paralela por cima da madeira e mandibula
                    por baixo, o miolo da boca VAZIO da coluna VAO_PRESO em diante (o tronco de
                    verdade aparece ali, entre os dentes) e os dentes de cima descendo 2 px por
                    cima da madeira; a cabeca fica parada (presa) e o resto se debate: cauda
                    chicoteando, patas chutando, corpo puxando para tras ate 2 px, olhos
                    rodando / apertados, gotas de esforco e 3 estrelinhas de atordoado em volta
                    da cabeca (a que passa atras da cabeca some)
   64..79 dano      o pisao (tocado 1 vez no estado ferido): impacto com o POW, corpo amassado,
                    olhos apertados em ">", boca escancarada gritando com os dentes a mostra,
                    cabeca jogada para cima, recuo de 2 px, lagrimas espirrando, sacode a
                    cabeca com os olhos rodando e volta piscando, bravo
   80..95 desmaio   tocado 1 vez na derrota: leva o golpe (olhos em X), cambaleia, a cabeca
                    tomba, as cristas do dorso deitam, a lingua cai para fora e as estrelas se
                    juntam em cima da cabeca, terminando na pose do desmaiado
  96..111 desmaiado laco: boiando de brucos, olhos em X, lingua balancando, 3 estrelas em
                    orbita, bolhinha saindo da narina e a ponta da cauda boiando. O dorso das
                    colunas 28..59 fica PLANO na linha 18 (12 px acima da barriga) e parado nos
                    16 quadros: e a plataforma do desmaiado (PLAT_MEIA 16 / PLAT_TOPO 12).

5 linhas (marcas dos golpes levados, sem barra de vida e sem curativo): 0 inteiro; 1 galo rosa
na nuca; 2 + crista lascada, rachadura na cauda e um dente a menos; 3 + olho roxo; 4 + o verde
apagado (sem o tom de luz), mais cristas quebradas e gota de suor.

1 px do arquivo = 1 px do jogo, so cores da Endesga 32, alfa 0 ou 255. Contorno do corpo em
193c3e (CONTORNO_FOLHA), a mesma EXCECAO CONSCIENTE dos lotes 5 e 14 (o jacare comum usa o mesmo
verde-escuro); estrelas 181425, gotas 124e89. Boca aberta: garganta escura 3e2731 (262b44
no fundo, perto da dobradica), lingua rosa f6757a/b55088 so em cima da mandibula e dentes brancos.

Uso: python tools/arte/revisao_32_jacare.py [--salvar]
  previa: tools/arte/saida/revisao_32_jacare.png (linhas 0 e 4, 3x), revisao_32_preso_tronco.png
  (o preso montado sobre o tronco boiando e a agua, como no jogo) e GIFs revisao_32_*.gif;
  --salvar grava assets/sprites/arte/chefe_jacare.png (9856x180).
As partes ficam em tools/arte/revisao_32_jacare_partes/ (medidas, pose, corpo, rosto, efeitos,
estados, conferencia, imagens); aqui so a entrada e a ordem de gravacao."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.gif import save_gif  # noqa: E402
from revisao_32_jacare_partes.conferencia import confere  # noqa: E402
from revisao_32_jacare_partes.imagens import png_da_tira, previa, previa_preso  # noqa: E402
from revisao_32_jacare_partes.medidas import BLOCOS, ESTAGIOS, H, QUADROS, W  # noqa: E402
from revisao_32_jacare_partes.tira import tira  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
PNG = os.path.join(ARTE, "chefe_jacare.png")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)
MAXIMO_PROBLEMAS_LISTADOS = 60


def main():
    linhas = tira()
    probs = confere(linhas)
    for pr in probs[:MAXIMO_PROBLEMAS_LISTADOS]:
        print("PROBLEMA:", pr)
    print("%d problemas" % len(probs))
    previa(linhas, os.path.join(OUT, "revisao_32_jacare.png"))
    previa_preso(linhas, os.path.join(OUT, "revisao_32_preso_tronco.png"),
                 os.path.join(ARTE, "tronco_boiando.png"))
    for b, nome in enumerate(BLOCOS):
        save_gif(os.path.join(OUT, "revisao_32_%s.gif" % nome), linhas[0][b * 16:(b + 1) * 16],
                 delay_cs=8, scale=4, bg=(58, 68, 102))
    if "--salvar" in sys.argv:
        png_da_tira(linhas, PNG)
        print("gravado", PNG, (W * QUADROS, H * ESTAGIOS))


if __name__ == "__main__":
    main()
