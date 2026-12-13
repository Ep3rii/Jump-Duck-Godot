"""Revisao de arte, lote 6: mecanismos e objetos de fase (porta, fechadura, pedra que cai, placa
de pressao, cipo, junco, vento, checkpoint e placa de dica).

Tudo desenhado JA em pixels do jogo (1 px do arquivo = 1 px do jogo), so com cores da Endesga 32,
alfa 0 ou 255, luz de cima/esquerda e contorno externo de 1 px na cor da familia
(pixelkit.CONTORNO 3e2731 para objetos/madeira, CONTORNO_FOLHA 193c3e para cipo e hastes do junco,
CONTORNO_PEDRA 181425 para a pedra da torre). Toda animacao tem 16 desenhos realmente diferentes.

  porta_abrir.png     16 quadros 16x48: porta de madeira girando para dentro do batente
                      (0 fechada .. 15 aberta, so o batente). Faixa de 16 px de cima = topo, do
                      meio = meio (repete em portas altas), de baixo = base (como porta.png).
  fechadura_abrir.png 16 quadros 16x16: cadeado parado (0), chave girando, estalo, arco abrindo,
                      cadeado caindo e sumindo (15 = so o brilho final).
  pedra_cai.png       2 linhas x 16 quadros 16x16: linha 0 rachadura crescendo (0 inteira),
                      linha 1 o bloco se desfazendo em lascas (tocada ao contrario na volta).
  placa.png           16 quadros 16x16: botao afundando com quique (0-7, 7 = apertada) e voltando
                      (8-15); 0 = solta.
  cipo.png            16 quadros 16x16: trecho que emenda na vertical (y=0/15), folhas e flor
                      balancando em fases diferentes.
  junco.png           16 quadros 16x28: 3 hastes com fase de vento propria, 2 taboas.
  vento.png           2 linhas x 16 quadros 12x12: linha 0 risco horizontal (aponta para a
                      direita), linha 1 vertical (para cima). O risco nasce, enrola uma espiral e
                      se desfaz.
  checkpoint.png      33 quadros 14x28: 0 apagado, 1-16 bandeira subindo o mastro (vermelha vira
                      verde), 17-32 tremulando no alto.
  dica.png            16 quadros 16x20: placa de dica (0 parada) balancando de leve com um brilho
                      correndo pela tabua.

Uso: python tools/arte/revisao_06_mecanismos.py [--salvar]
  previa em tools/arte/saida/revisao_06.png e GIFs em tools/arte/saida/revisao_06_<peca>.gif;
  --salvar grava os PNG 1:1 em assets/sprites/arte/.
As partes ficam em tools/arte/revisao_06_mecanismos_partes/ (cores, grade, uma peca por modulo,
catalogo, conferencia, imagens); aqui so a entrada e a ordem de gravacao.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_06_mecanismos_partes.catalogo import pecas  # noqa: E402
from revisao_06_mecanismos_partes.conferencia import conferir  # noqa: E402
from revisao_06_mecanismos_partes.imagens import folha, gif, tira_img  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")


def main():
    os.makedirs(OUT, exist_ok=True)
    p = pecas()
    total = 0
    for nome, linhas in p.items():
        total += len(conferir(nome, linhas))
        for li, qs in enumerate(linhas):
            esc = 10 if len(qs[0]) <= 20 else 6
            gif(OUT, nome + ("" if len(linhas) == 1 else "_%d" % li), qs, esc)
    folha(p, OUT)
    if "--salvar" in sys.argv:
        for nome, linhas in p.items():
            tira_img(linhas).save(os.path.join(ARTE, nome + ".png"))
        print("salvo:", ", ".join(sorted(p)))
    print("ok" if total == 0 else "%d avisos" % total)


if __name__ == "__main__":
    main()
