"""Fase 3 do jogo (O BREJO, scenes/fase2.tscn): monta a fase inteira a partir deste script.

Proposta aprovada em 2026-12-21: pelo menos 5 minutos na primeira jogada, sem aguia e sem texto que
entregue a solucao, em quatro trechos que ensinam a agua:
  1. margem               um lago raso sem perigo, troncos boiando e o primeiro jacare;
  2. raizes de mangue     mergulhos cada vez maiores e, no fim, o tunel que so se vence de bolha em bolha;
  3. aldeia de palafitas  passarelas, tabuas podres, a canoa a remo (fica onde o pato a deixar, decisao do
                          dono), a chave do portao e a caixa que boia ate o barranco;
  4. canal escuro         caverna em penumbra, sem chuva; os vaga-lumes marcam onde ha ar e o braco fundo
                          pede as bolhas.
Alongada no mesmo dia: todas as fases, menos a 1, tem de durar 5 minutos.

Idempotente. Uso: python tools/fases/brejo_longo.py            grava scenes/fase2.tscn
                  python tools/fases/brejo_longo.py --previa   so mostra o mapa ascii e confere
Rode depois: python tools/fases/pena_secreta.py fase2
As partes ficam em tools/fases/brejo_longo_partes/ (tabelas) e fase_longa_partes/ (montagem comum)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brejo_longo_partes import objetos, relevo  # noqa: E402
from brejo_longo_partes.cena import monta_cena  # noqa: E402
from brejo_longo_partes.terreno import monta_paredoes, monta_terreno  # noqa: E402
from fase_longa_partes.entrada import gera  # noqa: E402


def principal(gravar):
    terreno = monta_terreno()
    gera("fase2", relevo, objetos, terreno | monta_paredoes(), lambda antiga: monta_cena(antiga, terreno), gravar)


if __name__ == "__main__":
    principal("--previa" not in sys.argv)
