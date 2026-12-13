"""Revisao de arte, lote 17: caixa de texto (falas, placas de leitura, legendas).

Tudo em pixels do jogo (1 px do arquivo = 1 px do jogo), so Endesga 32, alfa 0/255, luz de
cima/esquerda. Pecas (assets/sprites/arte/ui/):

  ui/caixa_texto.png  150x25, celulas de 25x25 lado a lado (tabela PECAS abaixo, copiada em
                      scripts/interface/caixa_texto/moldura_caixa.gd PECAS):
                        0 caixa de MADEIRA (fazenda/brejo): moldura de tabuas pregadas, contorno
                          3e2731 (familia da madeira), miolo marrom escuro rebaixado;
                        1 caixa de PEDRA (torre): moldura de blocos de pedra com rebites dourados,
                          contorno 181425 (pedra/UI), miolo azul-noite rebaixado;
                        2 aba de nome de MADEIRA e 3 aba de PEDRA (13x13: placa pequena onde vai o
                          nome de quem fala, em amarelo);
                        4 bico de MADEIRA e 5 bico de PEDRA (8x5: ponta do balao das placas,
                          pendurada embaixo da caixa).
                      As caixas sao 9-slice LADRILHADO (nao esticado): cantos 6x6 (o de baixo/
                      direita tem +1 px da sombra), e as bordas e o miolo se repetem de 12 em 12
                      px (as emendas das tabuas/pedras tem periodo 6, entao repetir nao mostra
                      costura). Sombra de 1 px (181425) embaixo e a direita.
  ui/icone_ler.png    144x10, 16 quadros de 9x10: seta para CIMA amarela (contorno 181425) que
                      aparece sobre a placa com o pato perto: "aperte CIMA para ler". Ela pula
                      1 px e um brilho branco corre pela seta (laco de 16 desenhos distintos).
  ui/seta_avancar.png 112x8, 16 quadros de 7x8: setinha para BAIXO branca (contorno 181425) no
                      canto da caixa quando a fala espera o jogador apertar PULO/ENTER. Desce e
                      sobe 2 px com um brilho correndo (16 desenhos distintos, laco).
  ui/fonte_pequena.png fonte pequena das caixas de texto: maiusculas de 5 px de altura (3 px de
                      largura na maioria; M e W 5, N 4), acentos de 2 linhas em cima (1 linha
                      de folga) e cedilha/virgula 2 linhas abaixo. Celula de 6x10 (letra da
                      linha 3 a 7), uma linha so, branca (o jogo tinge). As larguras vao para
                      scripts/interface/pixel_font/glifos_fonte_pequena.gd (bloco "FONTE PEQUENA", reescrito pelo --salvar).

Uso: python tools/arte/revisao_17_caixa.py [--salvar]
  previa: tools/arte/saida/revisao_17.png (folha ampliada) e GIFs revisao_17_*.gif
  --salvar: grava os PNG 1:1 (so se paleta e quadros passarem) e atualiza o bloco da fonte
            pequena em scripts/interface/pixel_font/glifos_fonte_pequena.gd
As partes ficam em tools/arte/revisao_17_caixa_partes/ (cores, grade, caixas, 9-slice, icones,
fonte, texto, conferencia, previa); aqui so a entrada e a ordem de gravacao.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_17_caixa_partes.conferencia import relatorio  # noqa: E402
from revisao_17_caixa_partes.fonte import atualiza_bloco_gd, fonte_pequena  # noqa: E402
from revisao_17_caixa_partes.grade import tira  # noqa: E402
from revisao_17_caixa_partes.icones import icone_ler, seta_avancar  # noqa: E402
from revisao_17_caixa_partes.nove_fatias import folha_caixas  # noqa: E402
from revisao_17_caixa_partes.previa import previa  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
PIXEL_FONT_GD = os.path.join(ROOT, "scripts", "interface", "pixel_font", "glifos_fonte_pequena.gd")
os.makedirs(OUT, exist_ok=True)


def _grava(folha, ler, avancar, fonte, larguras):
    ui = os.path.join(ARTE, "ui")
    os.makedirs(ui, exist_ok=True)
    folha.save(os.path.join(ui, "caixa_texto.png"))
    tira(ler).save(os.path.join(ui, "icone_ler.png"))
    tira(avancar).save(os.path.join(ui, "seta_avancar.png"))
    fonte.save(os.path.join(ui, "fonte_pequena.png"))
    atualiza_bloco_gd(PIXEL_FONT_GD, larguras)
    print("gravados ui/caixa_texto.png, ui/icone_ler.png, ui/seta_avancar.png, "
          "ui/fonte_pequena.png e o bloco FONTE PEQUENA de scripts/interface/pixel_font/glifos_fonte_pequena.gd")


def main():
    folha = folha_caixas()
    ler = icone_ler()
    avancar = seta_avancar()
    fonte, larguras = fonte_pequena()
    ok = relatorio(folha, ler, avancar, fonte)
    previa(folha, ler, avancar, fonte, larguras, os.path.join(ARTE, "fonte.png"), OUT)
    print("previa: tools/arte/saida/revisao_17.png (+ revisao_17_ler.gif, revisao_17_avancar.gif)")
    if "--salvar" not in sys.argv:
        return
    if not ok:
        print("NAO gravei: corrija os avisos acima")
        return
    _grava(folha, ler, avancar, fonte, larguras)


if __name__ == "__main__":
    main()
