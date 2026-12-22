"""Pena dourada secreta nas fases feitas fora do gerar.py (ideias extras de 2026-12-13): tutorial,
fase1, fase2 e fase3. Em cada uma acha um trecho de chao livre na faixa de colunas da tabela e
poe um pilar falso de 3x3 (ParedeFalsa: sem colisao, desbota com o pato dentro) com a pena no
meio. As fases da torre ganham a sua pelo proprio gerador (fases_torre_partes.comum).
Idempotente. Rode depois de fase1_longa.py, caminho_longo.py, brejo_longo.py e jacare_longo.py (eles regravam as
cenas).

Uso: python tools/fases/pena_secreta.py [fase ...]   (sem argumento: as quatro)"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cena_util as cu  # noqa: E402
from pena_secreta_partes.busca import lugar  # noqa: E402
from pena_secreta_partes.cena import poe_esconderijo  # noqa: E402

# fase: (colunas da busca, linhas da busca): longe da entrada e das cenas dos testes de caminho
FAIXAS = {
    "tutorial": (range(182, 192), range(21, 5, -1)),  # atras da ultima lombada: so quem olha para tras
    "fase1": (range(420, 426), range(35, 5, -1)),  # atras da lombada do fim
    "fase2": (range(266, 269), range(26, 20, -1)),  # debaixo da passarela do barranco
    "fase3": (range(265, 268), range(12, 2, -1)),  # nicho nas costas da torre partida do aqueduto
}


def main():
    fases = sys.argv[1:] or list(FAIXAS)
    for fase in fases:
        colunas, linhas = FAIXAS[fase]
        s = cu.ler(fase)
        # (a pena de antes ocuparia o proprio esconderijo e mudaria de lugar a cada rodada)
        s = cu.tira_no(cu.tira_no(s, "ParedeFalsa"), "PenaDourada")
        achado = lugar(s, colunas, linhas)
        if achado is None:
            sys.exit("%s: sem parede nem chao para a pena (colunas %s, linhas %s)" % (fase, colunas, linhas))
        cu.gravar(fase, poe_esconderijo(s, *achado))
        print("%s: parede falsa %s, pena em %s" % (fase, achado[0], achado[1]))


if __name__ == "__main__":
    main()
