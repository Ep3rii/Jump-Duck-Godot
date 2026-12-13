"""Lote 4: objetos das fases em pixel art quadradinha (geometria simples, contorno de 1 px na cor
escura do material, cor so para detalhe). Quase tudo desenhado direto em 16x16 (pixels do jogo,
cores da Endesga 32) e entregue 2x na grade de 32 (ver x2()); o vento horizontal e o brilho
ainda sao desenhados na grade de 32.
  porta.png      5 quadros 32x32: topo, meio, base, fechadura (por cima), batente aberto
  placa.png      2 quadros 32x32: placa de pressao solta e apertada
  saida.png      4 quadros 40x96: bandeira de saida tremulando
  checkpoint.png 4 quadros 28x56: apagado e 3 acesos tremulando
  cipo.png       2 quadros 32x32: trecho de cipo (folhas balancando), repete na vertical
  pedra_cai.png  2 quadros 32x32: pedra inteira e rachada
  vento.png      2 quadros 24x24: lufada horizontal e vertical
  dica.png       1 quadro 32x40: placa de madeira das dicas
  seta.png       1 quadro 40x48: placa de saida (seta)
  junco.png      2 quadros 32x56: moita de juncos balancando
  brilho.png     5 quadros 32x32: brilho de coletar
  portao_fazenda.png 16 quadros 32x96: barranco de grama que sobe e fecha a arena (lagoa)
  portao_torre.png   16 quadros 32x96: grade de ferro levadica que desce (torre)
Uso: python tools/arte/objetos.py [--salvar]   (previa em tools/arte/saida/objetos.png)
As pecas ficam em tools/arte/objetos_partes/ (uma por responsabilidade); aqui so a entrada."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from objetos_partes.catalogo import pecas  # noqa: E402
from objetos_partes.previa import folha, tira  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)


def main():
    # a arte deste script foi refeita por um revisao_*.py; --salvar sozinho regravaria a versao velha
    if "--salvar" in sys.argv and "--antigo" not in sys.argv:
        print("substituido por revisao_06_mecanismos.py (portoes: revisao_05_chefes.py); use --antigo para forcar")
        return
    p = pecas()
    folha(p, OUT)
    if "--salvar" in sys.argv:
        for nome, qs in p.items():
            tira(qs).save(os.path.join(ARTE, nome + ".png"))
        print("salvo:", ", ".join(sorted(p)))
    print("ok")


if __name__ == "__main__":
    main()
