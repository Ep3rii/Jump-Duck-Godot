"""Alcance do pulo do pato: porte fiel da fisica de scripts/jogador/player.gd (_step_alive, _move_x,
_move_y, _mask, buffer de pulo, pulo duplo) num mundo de blocos de 16 px, para os geradores
de fase revalidarem os pulos obrigatorios sem abrir o Godot.

Uso:
    python tools/fases/alcance_pulo.py            # tabela com o pulo atual (SPD_PULO)
    python tools/fases/alcance_pulo.py --antigo   # tabela com o pulo antigo (-4.0)
    python tools/fases/alcance_pulo.py --compara  # as duas lado a lado
    python tools/fases/alcance_pulo.py --arco     # desenha o arco do pulo simples e do duplo

Como modulo (outros scripts de tools/fases), direto das partes:
    from alcance_pulo_partes.fisica import SPD_PULO, Pato, bate_estrito   # fisica e constantes
    from alcance_pulo_partes import medidas
    medidas.altura_simples()          # px que o pe sobe no pulo simples
    medidas.altura_dupla()            # px que o pe sobe com o 2o pulo no melhor quadro
    medidas.vao_max(queda_blocos, pulos)   # maior vao (px) atravessado caindo/subindo N blocos
    medidas.sobe(n_blocos, pulos)     # True se da para subir N blocos encostado na parede

Fisica portada (60 passos por segundo, um passo = um _physics_process):
  1. spdh = move * SPD_PLAYER (2 px/quadro; o pato NAO tem corrida: andar = correr);
  2. _move_x: se a mascara na posicao nova bate num solido, encosta pixel a pixel e zera spdh;
  3. no chao (mascara 1 px abaixo bate): pulos = 2; no ar: spdv = min(spdv + 0.25, 6);
  4. buffer de pulo: apertar poe 6 quadros; com buffer > 0 e pulos > 0: spdv = SPD_PULO, pulos -1
     (sair andando da beirada NAO gasta pulo: ainda ha 2 no ar);
  5. _move_y: se bate, arredonda o y, encosta pixel a pixel e zera spdv; senao y += spdv.
  Mascara: Rect2(round(x) - 7, round(y) - 15, 15, 15) olhando para a direita (pe = y), e a
  intersecao e estrita (encostar a borda nao conta), igual ao Rect2.intersects do Godot.
Fora do porte: escadas diagonais (_sobe_degrau), degraus finos, vento, agua, cipo e caixas.
O quique do pisao e SPD_PULO * 0.8; pular da agua e do cipo usa SPD_PULO (com 1 pulo sobrando).
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alcance_pulo_partes.fisica import SPD_PULO, SPD_PULO_ANTIGO  # noqa: E402
from alcance_pulo_partes.saida import arco, tabela  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--antigo", action="store_true", help="usa o pulo antigo (-4.0)")
    ap.add_argument("--compara", action="store_true", help="atual e antigo")
    ap.add_argument("--arco", action="store_true", help="desenha o arco do pulo")
    a = ap.parse_args()
    lista = [(SPD_PULO, "ATUAL")]
    if a.antigo:
        lista = [(SPD_PULO_ANTIGO, "ANTIGO")]
    if a.compara:
        lista = [(SPD_PULO, "ATUAL"), (SPD_PULO_ANTIGO, "ANTIGO")]
    for spd, nome in lista:
        tabela(spd, nome)
        if a.arco:
            arco(spd)
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
