"""Revalida os pulos obrigatorios das fases feitas a mao (fazenda e brejo) com a fisica do pato
(porte de scripts/jogador/player.gd em tools/fases/alcance_pulo.py, mais agua, escadas e cipos).

Monta o mundo a partir da cena (.tscn): celulas das camadas "solid_tiles" (escadas = 4 degraus
de 4 px, igual a solids.gd), agua (nos filhos de Agua), troncos boiando, raizes de mangue,
plataformas (as duas pontas do trajeto) e a moldura (paredes nas bordas da sala).
Depois faz uma busca: a partir do chao onde o pato comeca, anda para os dois lados ate parar
(parede ou beirada) e, de pontos desse trecho, simula pulos (simples, duplo com o 2o pulo em
cada quadro, pulo reto e depois de lado, sair andando da beirada e pular no ar). Cada pouso e um
novo trecho. Pousos com queda que machuca (player/andar_pular_pato.gd FALL_DAMAGE_HEIGHT) ficam marcados.
Ligacoes que a fisica nao cobre (cipo, caixa, plataforma que anda) entram como LIGACOES manuais
(cada uma conferida com uma simulacao propria em quem chama).

Uso:  python tools/fases/revalida_pulos.py <fase> [--mapa]
      (como modulo, direto das partes: from revalida_pulos_partes.mundo import Mundo;
       m = Mundo.da_cena("tutorial"); ...; revalida_pulos_partes/alcanca.py e relatorio.py)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from revalida_pulos_partes.relatorio import relatorio  # noqa: E402

if __name__ == "__main__":
    relatorio(sys.argv[1])
