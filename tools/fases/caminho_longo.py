"""Fase 2 do jogo (O CAMINHO, scenes/fase1.tscn): monta a fase inteira a partir deste script.

Pedido de 2026-12-21: pelo menos 5 minutos na primeira jogada, sem placa nem aguia, em quatro trechos
de ritmo diferente:
  1. estrada         corrida leve com raposas e buracos; um atalho de lajes por cima (flor); a carroca que
                     desce a ladeira e vira degrau numa vala larga demais para pular;
  2. bosque          vale com caminho alto e baixo, ziguezague de lajes sobre um laguinho (cair nao
                     machuca), clareira com copas, a toca das raposas em tres andares (clara, decisao do
                     dono) com saida por uma arvore oca, e o muro que pede uma caixa;
  3. ponte quebrada  o momento marcante: vao sem fundo, pilares e plataformas que andam, a ultima
                     dupla se cruzando no ar, e tres tabuas penduradas que balancam;
  4. beira do brejo  a luz cai, cobras, o muro que pede duas caixas empilhadas, a lagoa e a lama funda
                     (so atrasa, decisao do dono).

O chao vai de grama a grama umida e a lama do brejo (mescla_fim.py, chamado daqui, com as colunas de
mescla_fim_partes/config.py) e o fundo, do Caminho ao Brejo.

Idempotente. Uso: python tools/fases/caminho_longo.py            grava scenes/fase1.tscn
                  python tools/fases/caminho_longo.py --previa   so mostra o mapa ascii e confere
Rode depois: python tools/fases/pena_secreta.py fase1
As partes ficam em tools/fases/caminho_longo_partes/ (relevo, objetos, terreno, novidades,
cena, conferencia, mapa)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cena_util as cu  # noqa: E402
from caminho_longo_partes.cena import monta_cena  # noqa: E402
from caminho_longo_partes.conferencia import confere  # noqa: E402
from caminho_longo_partes.mapa import mapa  # noqa: E402
from caminho_longo_partes.objetos import GUARDAS  # noqa: E402
from caminho_longo_partes.relevo import COLS  # noqa: E402
from caminho_longo_partes.terreno import monta_terreno  # noqa: E402
from guardas_caixa import poe_guardas  # noqa: E402
from mescla_fim_partes.mescla import mescla  # noqa: E402

FASE = "fase1"
COLUNAS_POR_FAIXA = 110


def principal(gravar):
    celulas = monta_terreno()
    for c0 in range(0, COLS, COLUNAS_POR_FAIXA):
        print("colunas %d.." % c0)
        print(mapa(celulas, c0, min(COLS, c0 + COLUNAS_POR_FAIXA) - 1))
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
