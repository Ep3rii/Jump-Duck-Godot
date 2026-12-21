"""Fase 4 do jogo (O JACARE GIGANTE, scenes/fase3.tscn): monta a fase inteira a partir deste script.

Proposta aprovada em 2026-12-21: pelo menos 5 minutos na primeira jogada sem contar a luta, sem aguia nem
texto que entregue a solucao. O brejo tem dono, e ele se mostra aos poucos:
  1. territorio   troncos mordidos, ossos, jacares comuns e uma sombra enorme que so passa;
  2. aqueduto     subida pelas ruinas (pedras que caem, plataformas e a caixa da torre partida);
  3. travessia    tres lagos so de troncos: bolhas, tremor e a bocada que parte o tronco (1 coracao);
  4. covil        caverna quieta, sem chuva; checkpoint e a ultima vida;
  arena           a luta de sempre, so ARENA_ANDOU colunas mais a frente.

Idempotente. Uso: python tools/fases/jacare_longo.py            grava scenes/fase3.tscn
                  python tools/fases/jacare_longo.py --previa   so mostra o mapa ascii e confere
Rode depois: python tools/fases/pena_secreta.py fase3
As partes ficam em tools/fases/jacare_longo_partes/ (tabelas) e fase_longa_partes/ (montagem comum)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fase_longa_partes.entrada import gera  # noqa: E402
from jacare_longo_partes import objetos, relevo  # noqa: E402
from jacare_longo_partes.cena import monta_cena  # noqa: E402
from jacare_longo_partes.terreno import monta_paredoes, monta_pedras, monta_terreno  # noqa: E402


def principal(gravar):
    terreno = monta_terreno()
    todas = terreno | monta_pedras() | monta_paredoes()
    gera("fase3", relevo, objetos, todas, lambda antiga: monta_cena(antiga, terreno), gravar)


if __name__ == "__main__":
    principal("--previa" not in sys.argv)
