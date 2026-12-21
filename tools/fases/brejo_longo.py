"""Fase 3 do jogo (O BREJO, scenes/fase2.tscn): monta a fase inteira a partir deste script.

Proposta aprovada em 2026-12-21: pelo menos 5 minutos na primeira jogada, sem aguia e sem texto que
entregue a solucao, em quatro trechos que ensinam a agua:
  1. margem               um lago raso sem perigo, troncos boiando e o primeiro jacare;
  2. raizes de mangue     mergulhos cada vez maiores; no ultimo, por cima (lajes) ou por baixo (flor);
  3. aldeia de palafitas  passarelas, tabuas podres, cobras e a caixa que boia ate o barranco;
  4. canal escuro         caverna em penumbra, sem chuva; os vaga-lumes marcam onde ha ar.

Idempotente. Uso: python tools/fases/brejo_longo.py            grava scenes/fase2.tscn
                  python tools/fases/brejo_longo.py --previa   so mostra o mapa ascii e confere
Rode depois: python tools/fases/pena_secreta.py fase2
As partes ficam em tools/fases/brejo_longo_partes/."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cena_util as cu  # noqa: E402
from brejo_longo_partes.cena import monta_cena  # noqa: E402
from brejo_longo_partes.conferencia import confere, mergulhos  # noqa: E402
from brejo_longo_partes.mapa import mapa  # noqa: E402
from brejo_longo_partes.objetos import GUARDAS  # noqa: E402
from brejo_longo_partes.relevo import COLS  # noqa: E402
from brejo_longo_partes.terreno import monta_paredoes, monta_terreno  # noqa: E402
from guardas_caixa import poe_guardas  # noqa: E402
from mescla_fim_partes.mescla import mescla  # noqa: E402

FASE = "fase2"
COLUNAS_POR_FAIXA = 110


def principal(gravar):
    celulas = monta_terreno()
    for c0 in range(0, COLS, COLUNAS_POR_FAIXA):
        print("colunas %d.." % c0)
        print(mapa(celulas | monta_paredoes(), c0, min(COLS, c0 + COLUNAS_POR_FAIXA) - 1))
    print("folego:", ", ".join("%s %.0f%% (%.0f%%)" % (nome, 100 * parte, 100 * sobra) for nome, parte, sobra in mergulhos()))
    erros = confere(celulas)
    for erro in erros:
        print("ERRO:", erro)
    if not gravar:
        return
    if erros:
        sys.exit("nao gravei: corrija os erros acima")
    cu.gravar(FASE, poe_guardas(monta_cena(cu.ler(FASE), celulas), GUARDAS))
    mescla(FASE)
    print("gravado:", cu.caminho(FASE))


if __name__ == "__main__":
    principal("--previa" not in sys.argv)
