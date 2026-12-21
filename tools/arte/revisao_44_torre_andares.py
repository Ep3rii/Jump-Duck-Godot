"""Revisao de arte, lote 44: VARIEDADE NOS ANDARES DA TORRE (uma parede de fundo por fase e
decoracoes novas).

Paredes de fundo, 64x64, emendam nos quatro lados, nos mesmos tons escuros da fundo/parede.png
(262b44, 3a4466, 181425) e com um toque de matiz por andar:
  fundo/parede_corredor.png   fase 5: cantaria grande com moldura no pe de cada fiada
  fundo/parede_trono.png      fase 6: paineis com losangos
  fundo/parede_escadaria.png  fase 7: tijolo miudo gasto, com falhas e musgo raro
  fundo/parede_vento.png      fase 8: blocos irregulares rachados, com frestas
  fundo/parede_poco.png       fase 9: seixos umidos com escorridos de limo

Decoracoes (nada colide). PAREDE = origem no meio da borda de cima; CHAO = no meio da base:
  cenario/quadros.png          24x24  x3 parados  fazenda, torre, gaviao. PAREDE (prego em x 12)
  cenario/janela_quebrada.png  24x32  x16 anim    vidro quebrado e cortina ao vento. PAREDE
  cenario/gaiola.png           20x32  x16 anim    gaiola pendurada com uma pena. PAREDE/TETO
  cenario/vaso.png             16x20  x2 parados  com planta seca; quebrado. CHAO
  cenario/mesa_mapa.png        40x24  x1 parado   mapa aberto e castical apagado. CHAO
Contorno 3e2731 (quadros, vaso, mesa) ou 181425 (janela, gaiola).

Uso: python tools/arte/revisao_44_torre_andares.py [--salvar]
  sem argumento: previas em tools/arte/saida/revisao_44_{paredes,decoracoes,quadros}.png
  --salvar: grava os PNGs acima (so se paleta, alfa e quadros distintos passarem)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_34_torre_decor_partes.montagem import confere_peca, tira  # noqa: E402
from revisao_44_torre_andares_partes.catalogo import pecas  # noqa: E402
from revisao_44_torre_andares_partes.previa import previa  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")


def main():
    os.makedirs(OUT, exist_ok=True)
    ps = pecas()
    imgs = {nome: tira(quadros, linhas) for nome, (quadros, linhas, _) in ps.items()}
    conferidas = [confere_peca(nome, *ps[nome], imgs[nome]) for nome in ps]
    print("\n".join(texto for _, texto in conferidas))
    previa(ps, ARTE, OUT)
    print("previas: tools/arte/saida/revisao_44_{paredes,decoracoes,quadros}.png")
    if "--salvar" not in sys.argv:
        return
    if not all(passou for passou, _ in conferidas):
        print("NAO gravei: corrija os avisos acima")
        return
    for nome, img in imgs.items():
        img.save(os.path.join(ARTE, nome + ".png"))
        print("gravado assets/sprites/arte/%s.png" % nome)


if __name__ == "__main__":
    main()
