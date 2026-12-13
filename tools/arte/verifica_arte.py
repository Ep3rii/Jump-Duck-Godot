"""Verificador da arte do jogo (aceite da revisao de arte; NAO edita nenhum PNG).

Para cada PNG de assets/sprites/arte/ (inclusive cenario/ e fundo/) confere:
  1) paleta: todo pixel opaco e uma cor da Endesga 32 (pixelkit.ENDESGA32);
  2) alfa: so 0 ou 255 (nada de meia transparencia; o dither e feito no jogo);
  3) quadros: em cada bloco de 16 quadros de uma animacao, pelo menos 15 desenhos DISTINTOS
     (iguais pixel a pixel contam como repetidos). Tambem avisa quando dois quadros diferentes sao
     o MESMO desenho so deslocado (translacao inteira), que nao conta como desenho novo;
  4) contorno: na beirada externa da silhueta (pixels opacos que encostam no vazio ligado a borda
     do quadro), a cor dominante deve ser a do contorno da FAMILIA (pixelkit.CONTORNOS) e cobrir
     pelo menos LIMITE_CONTORNO da beirada;
  5) poente: <nome>_poente.png (os 6 degraus de luz empilhados) herda o catalogo de <nome> e
     cada faixa tem de ter o MESMO alfa de <nome>.png (so a cor muda; a silhueta nao);
  6) tamanho: quadros por linha da tira (5o campo opcional do CATALOGO, o mesmo numero que o
     script do jogo espera) e tamanho exato da imagem (TAMANHO_EXATO, ex.: os tilesets).

Uso: python tools/arte/verifica_arte.py [nome ...] [--so-reprovados] [--detalhe] [--estrito]
  nome: filtra pelos caminhos que contem o texto (ex.: pato_ cenario/trono)
  --so-reprovados: lista so as pecas com algum problema
  --detalhe: mostra os indices dos quadros repetidos e as cores da beirada
  --estrito: sai com codigo 1 se houver algum reprovado (para usar em script)
Sem --estrito sempre devolve codigo 0 (e um relatorio; quem decide e quem le).

CATALOGO (verifica_arte_partes/catalogo.py) diz, por peca, o tamanho do quadro, as linhas da tira, a familia do contorno,
se e animacao em laco de 16 e (opcional) quantos quadros a tira tem por linha. Peca nova sem entrada no catalogo: o quadro e deduzido (quadrado
pela altura, se a largura for multipla dela) e ela aparece como "sem catalogo" no relatorio.
As partes ficam em tools/arte/verifica_arte_partes/ (regras, catalogo, quadros, poente,
verificacao, relatorio); aqui so a entrada.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from verifica_arte_partes.regras import LIMITE_CONTORNO, MIN_DISTINTOS, N  # noqa: E402
from verifica_arte_partes.relatorio import imprime_peca, imprime_por_regra, lista_pecas  # noqa: E402
from verifica_arte_partes.verificacao import verifica  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")


def main(argv):
    filtros = [a for a in argv if not a.startswith("--")]
    so_rep = "--so-reprovados" in argv
    detalhe = "--detalhe" in argv
    estrito = "--estrito" in argv
    pecas = lista_pecas(ARTE, filtros)
    reprovados = {}
    n_av = 0
    print("Verificador da arte: %d PNGs em assets/sprites/arte" % len(pecas))
    print("regras: Endesga 32, alfa 0/255, >= %d distintos por bloco de %d, contorno da familia"
          " >= %d%% da beirada, alfa do _poente = base, tamanhos do catalogo" % (
              MIN_DISTINTOS, N, round(100 * LIMITE_CONTORNO)))
    print("-" * 78)
    for rel, path in pecas:
        r = verifica(rel, path)
        ok = not r["problemas"]
        n_av += len(r["avisos"])
        if not ok:
            reprovados[rel] = r["problemas"]
        if not (so_rep and ok):
            imprime_peca(r, ok, detalhe)
    print("-" * 78)
    print("RESUMO: %d aprovados, %d reprovados, %d avisos" % (
        len(pecas) - len(reprovados), len(reprovados), n_av))
    imprime_por_regra(reprovados)
    return 1 if (estrito and reprovados) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
