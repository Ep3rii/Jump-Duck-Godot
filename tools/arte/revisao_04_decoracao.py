"""Revisao da arte, lote 4: decoracao de fase (1 px do arquivo = 1 px do jogo, so Endesga 32,
alfa 0/255, contorno de 1 px na cor da familia, luz de cima/esquerda).
Script NOVO: importa os desenhos e utilidades de fazenda.py, cenario.py, torre_rei.py e
portais.py, mas nao edita nenhum deles. Cada animacao tem 16 desenhos realmente diferentes
(vento em onda que sobe pela planta, com um segundo harmonico para o quadro q nunca repetir o
quadro 8-q) e laco suave (o quadro 15 emenda no 0).
  cenario/plantacao_milho    16 x 32x32  3 pes de milho; o vento sobe pelo talo (contorno 193c3e)
  cenario/plantacao_repolho  16 x 32x16  3 repolhos: folhas de fora abrindo, topo balancando
  cenario/plantacao_cenoura  16 x 32x16  4 ramas em leque balancando fora de fase
  cenario/espantalho         16 x 24x32  mastro fixo; mangas, palha das maos, aba e copa do
                                         chapeu e barra da camisa ao vento (3e2731)
  cenario/arvore_copa        16 x 80x112 copa em ondas de 1 px (macas acompanham), 3 tons:
                                         63c74d luz, 3e8948 meio, 265c42 sombra; contorno 193c3e
  cenario/arbusto            16 x 48x28  arbusto balancando com a base presa (193c3e)
  cenario/moinho_corpo        1 x 80x120 contorno externo 3e2731 (corpo) e moldura da janela
  cenario/moinho_pas         16 x 96x96  as mesmas pas; so a beirada externa vira 3e2731
  cenario/celeiro             1 x 152x108 contorno externo 3e2731 (como o celeiro_fundo)
  cenario/trono              16 x 48x48  o brilho corre pelo ouro nos 16 quadros (antes parava
                                         nos quadros 12-15) e as joias pulsam sem repetir
  cenario/portal_escadaria   16 x 64x64  chama da tocha sem repetir e uma fagulha subindo;
                                         laje da soleira com contorno 181425
  cenario/portal_topo        16 x 64x64  raios e brilhinhos num ciclo de 16 (antes 8);
                                         laje da soleira com contorno 181425
Uso: python tools/arte/revisao_04_decoracao.py [--salvar]
  previa: tools/arte/saida/revisao_04.png (folha ampliada) e tools/arte/saida/revisao_04_<nome>.gif
  --salvar: grava as tiras 1:1 (PIL direto) em assets/sprites/arte/cenario/
As pecas ficam em tools/arte/revisao_04_decoracao_partes/ (uma por responsabilidade); aqui so a
entrada."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
_ARGV = sys.argv[:]
sys.argv = sys.argv[:1]          # os scripts antigos leem sys.argv ao importar (--salvar etc.)
from pixelkit.gif import save_gif  # noqa: E402
from revisao_04_decoracao_partes.catalogo import pecas  # noqa: E402
from revisao_04_decoracao_partes.grade import distintos  # noqa: E402
from revisao_04_decoracao_partes.imagens import canvas, conferir, tira_img  # noqa: E402
from revisao_04_decoracao_partes.previa import FUNDO_PREVIA, folha  # noqa: E402
sys.argv = _ARGV

ROOT = os.path.dirname(os.path.dirname(HERE))
CENARIO = os.path.join(ROOT, "assets", "sprites", "arte", "cenario")
OUT = os.path.join(HERE, "saida")


def main():
    os.makedirs(OUT, exist_ok=True)
    p = pecas()
    erros = 0
    for nome, qs in p.items():
        erros += conferir(nome, qs)
        d = distintos(qs)
        print("%-18s %2d quadros %3dx%-3d  %2d desenhos distintos" % (
            nome, len(qs), len(qs[0][0]), len(qs[0]), d))
        if len(qs) > 1:
            assert len(qs) == 16
            esc = 6 if len(qs[0][0]) <= 32 else (3 if len(qs[0][0]) <= 64 else 2)
            save_gif(os.path.join(OUT, "revisao_04_%s.gif" % nome), [canvas(q) for q in qs],
                     delay_cs=10, scale=esc, bg=FUNDO_PREVIA[:3])
    folha(p, OUT)
    if "--salvar" in sys.argv:
        os.makedirs(CENARIO, exist_ok=True)
        for nome, qs in p.items():
            tira_img(qs).save(os.path.join(CENARIO, nome + ".png"))
        print("salvo em assets/sprites/arte/cenario/:", ", ".join(sorted(p)))
    print("ok" if erros == 0 else "%d avisos" % erros)


if __name__ == "__main__":
    main()
