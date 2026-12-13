"""Fim de fase nas cenas feitas a mao (as que o gerar.py nao grava): tutorial, fase1, fase2,
fase3 e fase8. Idempotente (pode rodar de novo).

Para cada fase:
  - Saida vira a PLACA COM SETA (saida.gd): tira o "portal" antigo; some a decoracao SetaSaida
    (a placa agora e a propria saida);
  - Level: tira portal_inicio e liga entrada_andando (o pato entra andando pela borda);
  - Parallax: tema (pecas da propria fase) e tema_seguinte (paisagem que muda no fim);
  - chao do fim se mescla com o da proxima fase:
      "pedra":  as ultimas colunas do Terreno passam para a camada solida "TerrenoSeguinte"
                (pedra_solida.tres), em quadriculado CELULA A CELULA (Bayer 4x4: cada vez mais
                pedra conforme a coluna avanca, sem listras verticais) e depois inteiras;
      "terra":  camada de enfeite "ChaoSeguinte" (nao solida, por cima do Terreno) no topo do
                chao, em quadriculado; level.gd troca os blocos pelos de topo de terra batida
                (cenario/estrada.png, tools/arte/revisao_16_estrada.py) e tira os tufos do
                ambiente de cima dela;
      "tapete": o topo da plataforma da saida vira piso com tapete (pedra, linha 11); com
                TAPETE_INICIO, o chao do comeco tambem (o fim da fase anterior, fase7, termina
                no tapete ate a borda);
      "lajes":  fim do brejo -> base da torre (fase3 -> fase4, que COMECA ao ar livre na lama
                com lajes de pedra): lajes de pedra ("TerrenoSeguinte", pedra_solida.tres) na
                lama, celula a celula no MESMO Bayer 4x4 da fase4 (corredor_do_rei._pedra_na_lama),
                cada vez mais ate a borda; a fracao na ultima coluna emenda com a da coluna 0
                da fase4 (ver LAJES_SEGUINTE). O Parallax ganha comeco_seguinte (parallax.gd):
                na placa a paisagem fica igual ao primeiro quadro da fase4;
      "brejo":  transicao GRADUAL fazenda -> brejo (fase1, a fase 2 do jogo). O Terreno continua
                com o tileset de grama (a fase segue sendo FAZENDA para o ambiente.gd). Primeiro
                colunas inteiras vao para a camada solida "TerrenoUmido" (grama_umida_solida.tres),
                em blocos de 2 colunas na ordem de Bayer (manchas de 32 px, cada vez mais; a terra
                dos dois tilesets e quase igual, so o topo muda). Depois a lama do brejo
                ("TerrenoSeguinte", brejo_solida.tres, terra bem mais escura) entra CELULA A
                CELULA em manchas irregulares (entra_mancha: coluna inteira fazia listras e o
                Bayer 4x4 um xadrez de 16 px) e depois inteira. No COMECO, a camada de enfeite
                "ChaoAnterior" continua a estrada do fim da fase anterior e some aos poucos
                (level.gd troca os blocos pela estrada). Colunas em MESCLA_BREJO;
      "nenhum": o chao ja e o da proxima fase (fase2 -> fase3: brejo e brejo); so a paisagem muda;
  - aberturas: celulas tiradas da parede para o pato entrar/sair andando (a Moldura, fora da
    sala, continua segurando o pato).

Uso: python tools/fases/mescla_fim.py [fase ...]
As partes ficam em tools/fases/mescla_fim_partes/ (tabelas, regras, chao, mescla).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mescla_fim_partes.config import FASES  # noqa: E402
from mescla_fim_partes.mescla import mescla  # noqa: E402


def main():
    for f in (sys.argv[1:] or list(FASES)):
        mescla(f)


if __name__ == "__main__":
    main()
