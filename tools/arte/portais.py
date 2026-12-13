"""Portais de fim de fase: no lugar da bandeira, cada fase termina numa arte do PROXIMO cenario.
O pato caminha sozinho ate o meio do portal e some ali (a abertura escura no centro, de uns
20 px de largura x 28 de altura a partir do chao).
Desenhado direto em pixels do jogo (1 px do arquivo = 1 px do jogo), so com as 32 cores da
Endesga 32, contorno escuro de 1 px em volta de cada camada e luz vindo de cima/esquerda.
Cada peca e montada por CAMADAS (mascara de pixels -> material). Material com rampa
(claro, medio, escuro) ganha a luz sozinho: borda de cima e da esquerda clara, de baixo e da
direita escura (vizinhos da mesma parte). Depois vem o detalhe pintado por cima (tijolos,
tabuas, folhas) e o que anima.
Todos: 16 quadros de 64x64 (tira 1024x64), origem no centro de baixo (a ultima linha encosta
no chao), laco suave.
  portal_caminho    fim da fazenda: arco de madeira rustico sobre a estradinha, placa de seta
  portal_lago       fim do caminho: entrada do pier entre juncos, agua brilhando, vitorias-regias
  portal_pantano    fim do lago: arvores mortas em arco, musgo pendurado, vaga-lumes
  portal_torre      fim do pantano: base da torre do Rei Gaviao, portao aberto e estandartes
  portal_trono      fim do corredor do rei: porta dupla real entreaberta, tochas
  portal_escadaria  fim da sala do trono: arco de pedra com escada em caracol, tocha
  portal_vento      fim da escadaria: sacada em arco aberta para o ceu, cortinas ao vento
  portal_poco       fim do vento forte: arco escuro para o poco alto, cipos, poeira na luz
  portal_topo       fim do poco: escada final para o arco de luz dourada (raios pulsando)
Uso: python tools/arte/portais.py [--salvar]
  previa: tools/arte/saida/portais.png (folha ampliada) e tools/arte/saida/portais_<nome>.gif
  tiras 1:1: tools/arte/saida/portais/<nome>.png
  --salvar: grava as tiras 1:1 em assets/sprites/arte/cenario/<nome>.png (PIL direto)
As pecas ficam em tools/arte/portais_partes/ (uma por responsabilidade); aqui so a entrada."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.gif import save_gif  # noqa: E402
from portais_partes.catalogo import pecas  # noqa: E402
from portais_partes.imagens import canvas, conferir, tira_img  # noqa: E402
from portais_partes.medidas import H, W  # noqa: E402
from portais_partes.previa import CEU_PREVIA, PAREDE_PREVIA, PORTAIS_DE_FORA, folha  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
CENARIO = os.path.join(ROOT, "assets", "sprites", "arte", "cenario")
OUT = os.path.join(HERE, "saida")
OUT_TIRAS = os.path.join(OUT, "portais")

# Pecas que hoje sao gravadas por um revisao_*.py: o --salvar daqui pula essas (senao regravaria a
# versao velha por cima da nova). As funcoes das partes continuam valendo (o revisao_04 importa).
OBSOLETOS = {"portal_escadaria": "revisao_04", "portal_topo": "revisao_04"}


def main():
    p = pecas()
    os.makedirs(OUT_TIRAS, exist_ok=True)
    total = 0
    for k, (nome, qs) in enumerate(p.items()):
        assert len(qs) >= 15, nome
        total += len(conferir(nome, qs))
        tira_img(qs).save(os.path.join(OUT_TIRAS, nome + ".png"))
        bg = CEU_PREVIA if k < PORTAIS_DE_FORA else PAREDE_PREVIA
        save_gif(os.path.join(OUT, "portais_%s.gif" % nome), [canvas(q) for q in qs],
                 delay_cs=8, scale=6, bg=bg)
        print("%-18s %2d quadros %dx%d (tira %dx%d)" % (nome, len(qs), W, H, W * len(qs), H))
    folha(p, OUT)
    if "--salvar" in sys.argv:
        salva(p)
    print("ok" if total == 0 else "%d avisos" % total)


def salva(p):
    os.makedirs(CENARIO, exist_ok=True)
    salvos = []
    for nome, qs in p.items():
        if nome in OBSOLETOS:
            print("PULEI %s (agora e do %s)" % (nome, OBSOLETOS[nome]))
            continue
        tira_img(qs).save(os.path.join(CENARIO, nome + ".png"))
        salvos.append(nome)
    print("salvo em assets/sprites/arte/cenario/:", ", ".join(sorted(salvos)))


if __name__ == "__main__":
    main()
