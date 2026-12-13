"""Pecas da fazenda desenhadas direto em pixels do jogo (1 px do arquivo = 1 px do jogo), so com
cores da Endesga 32 e contorno escuro de 1 px; luz vindo de cima/esquerda.
Cada peca e montada por CAMADAS (mapa de caracteres -> cores de preenchimento). O contorno de
cada camada sai sozinho em volta da silhueta (4-vizinhanca, como as pontas da cerca), entao uma
camada da frente sempre fica separada da de tras. O balanco do vento empurra 1 px as linhas de
cima de cada camada (cada uma com a sua fase, fora de fase com as vizinhas).
  plantacao_milho    16 quadros 32x32: 3 pes de milho com espigas balancando (cenario)
  plantacao_repolho  16 quadros 32x16: fileira de repolhos na terra arada (cenario)
  plantacao_cenoura  16 quadros 32x16: fileira de cenouras (rama verde e ombro laranja) (cenario)
  espantalho         16 quadros 24x32: espantalho com palha das mangas balancando (cenario)
  cerca_portao       16 quadros 16x48: portao de cerca que afunda no chao; 0 = fechado, 15 = aberto
  cerca_portao_alta  16 quadros 16x96: porteira alta (6 blocos) que afunda; 0 = fechada, 15 = aberta
  flor_unica         16 quadros 16x16: uma flor no cabo (o pato segura no final)
  buque_pequeno      16 quadros 16x16: 3 flores embrulhadas
  buque_grande       16 quadros 16x16: 7 flores com folhas, embrulho e laco
Origem das plantacoes e do espantalho: centro de baixo (a ultima linha encosta na grama).
Uso: python tools/arte/fazenda.py [--salvar]
  previa: tools/arte/saida/fazenda.png (folha ampliada) e tools/arte/saida/fazenda_<nome>.gif
  tiras 1:1: tools/arte/saida/fazenda/<nome>.png
  --salvar: grava as tiras em assets/sprites/arte/ (cenario/ para as plantacoes e o espantalho)
As pecas ficam em tools/arte/fazenda_partes/ (uma por responsabilidade); aqui so a entrada."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from fazenda_partes.catalogo import pecas  # noqa: E402
from fazenda_partes.imagens import canvas, conferir, tira_img  # noqa: E402
from fazenda_partes.previa import detalhe, folha  # noqa: E402
from pixelkit.gif import save_gif  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
CENARIO = os.path.join(ARTE, "cenario")
OUT = os.path.join(HERE, "saida")
OUT_TIRAS = os.path.join(OUT, "fazenda")

DESTINO = {  # onde o --salvar grava cada peca
    "plantacao_milho": CENARIO, "plantacao_repolho": CENARIO, "plantacao_cenoura": CENARIO,
    "espantalho": CENARIO, "cerca_portao": ARTE, "cerca_portao_alta": ARTE,
    "flor_unica": ARTE, "buque_pequeno": ARTE, "buque_grande": ARTE,
}

# Pecas que hoje sao gravadas por um revisao_*.py: o --salvar daqui pula essas (senao regravaria a
# versao velha por cima da nova). As funcoes das partes continuam valendo (revisao_04/08 importam).
OBSOLETOS = {"plantacao_milho": "revisao_04", "plantacao_repolho": "revisao_04",
             "plantacao_cenoura": "revisao_04", "espantalho": "revisao_04",
             "buque_pequeno": "revisao_08", "flor_unica": "revisao_08"}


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


def main():
    p = pecas()
    os.makedirs(OUT_TIRAS, exist_ok=True)
    total = 0
    for nome, qs in p.items():
        assert len(qs) >= 15, nome
        total += len(conferir(nome, qs))
        tira_img(qs).save(os.path.join(OUT_TIRAS, nome + ".png"))
        esc = 12 if len(qs[0][0]) <= 16 and len(qs[0]) <= 16 else 8
        save_gif(os.path.join(OUT, "fazenda_%s.gif" % nome), [canvas(q) for q in qs],
                 delay_cs=8, scale=esc, bg=(118, 194, 246))
        print("%-18s %2d quadros %dx%d" % (nome, len(qs), len(qs[0][0]), len(qs[0])))
    folha(p, OUT)
    detalhe(p, OUT)
    if "--salvar" in sys.argv:
        salva(p)
    print("ok" if total == 0 else "%d avisos" % total)


if __name__ == "__main__":
    main()
