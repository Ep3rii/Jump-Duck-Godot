"""Pecas da torre do Rei Gaviao (o vilao que sequestrou a Pata; o pato sobe ate a sala do topo),
desenhadas direto em pixels do jogo (1 px do arquivo = 1 px do jogo), so com cores da Endesga 32,
contorno escuro de 1 px e luz vindo de cima/esquerda (mesmo jeito do fazenda.py).
Cada forma e uma MASCARA (conjunto de pixels) pintada com a rampa do material (claro, medio,
escuro): o tom claro sai sozinho na borda de cima/esquerda e o escuro na de baixo/direita; o
contorno de 1 px sai sozinho em volta da silhueta.
  porta_trono_grande 16 quadros 64x96: porta dupla de madeira escura com ferragens douradas,
                     emblema do gaviao e fechadura dourada. 0 = trancada; 1-3 = a fechadura
                     brilha, gira e solta; 4-15 = as folhas abrem para dentro; 15 = toda aberta
  chave_dourada      16 quadros 16x16: a chave especial (cabeca com rubi) girando e brilhando
  torre_muito_longe  1 quadro 12x45: a torre do fundo ainda mais longe (parallax)
  trono              16 quadros 48x48: trono de pedra e ouro, almofada vermelha, asas no
                     espaldar; um brilho corre no ouro e as joias pulsam
  estandarte         16 quadros 16x48: estandarte vermelho com gaviao dourado balancando
                     (origem: centro de CIMA, pende do suporte)
  tapete             16 quadros 16x8: trecho de tapete vermelho com barra dourada que emenda
                     com ele mesmo; um brilho dourado corre na barra (tambem emenda no tempo)
Origem: centro de baixo (menos o estandarte).
Uso: python tools/arte/torre_rei.py [--salvar]
  previa: tools/arte/saida/torre_rei.png (folha ampliada) e tools/arte/saida/torre_rei_<nome>.gif
  --salvar: grava as tiras 1:1 (PIL direto): porta_trono_grande e chave_dourada em
  assets/sprites/arte/, trono/estandarte/tapete em assets/sprites/arte/cenario/ e
  torre_muito_longe em assets/sprites/arte/fundo/
As pecas ficam em tools/arte/torre_rei_partes/ (uma por responsabilidade); aqui so a entrada."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.gif import save_gif  # noqa: E402
from torre_rei_partes.catalogo import pecas  # noqa: E402
from torre_rei_partes.imagens import canvas, conferir, tira_img  # noqa: E402
from torre_rei_partes.previa import FUNDO_PREVIA, PAREDE, folha  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
CENARIO = os.path.join(ARTE, "cenario")
FUNDO = os.path.join(ARTE, "fundo")
OUT = os.path.join(HERE, "saida")

DESTINO = {
    "porta_trono_grande": ARTE, "chave_dourada": ARTE, "torre_muito_longe": FUNDO,
    "trono": CENARIO, "estandarte": CENARIO, "tapete": CENARIO,
}
# Pecas que hoje sao gravadas por um revisao_*.py: o --salvar daqui pula essas (senao regravaria a
# versao velha por cima da nova). As funcoes das partes continuam valendo (revisao_03/04 importam).
OBSOLETOS = {"chave_dourada": "revisao_03", "trono": "revisao_04"}


def main():
    p = pecas()
    os.makedirs(OUT, exist_ok=True)
    total = 0
    for nome, qs in p.items():
        assert len(qs) >= 15 or nome == "torre_muito_longe", nome
        total += len(conferir(nome, qs))
        w, h = len(qs[0][0]), len(qs[0])
        esc = 12 if w <= 16 and h <= 16 else (8 if h <= 48 else 5)
        save_gif(os.path.join(OUT, "torre_rei_%s.gif" % nome), [canvas(q) for q in qs],
                 delay_cs=8 if nome != "porta_trono_grande" else 10, scale=esc,
                 bg=FUNDO_PREVIA.get(nome, PAREDE))
        print("%-18s %2d quadros %dx%d" % (nome, len(qs), w, h))
    folha(p, OUT)
    if "--salvar" in sys.argv:
        salva(p)
    print("ok" if total == 0 else "%d avisos" % total)


def salva(p):
    salvos = []
    for nome, qs in p.items():
        if nome in OBSOLETOS:
            print("PULEI %s (agora e do %s)" % (nome, OBSOLETOS[nome]))
            continue
        os.makedirs(DESTINO[nome], exist_ok=True)
        tira_img(qs).save(os.path.join(DESTINO[nome], nome + ".png"))
        salvos.append(nome)
    print("salvo:", ", ".join(sorted(salvos)))


if __name__ == "__main__":
    main()
