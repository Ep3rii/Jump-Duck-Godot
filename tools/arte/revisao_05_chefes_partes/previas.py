"""As previas e GIFs do lote 5 (linhas 0 e 4 de cada bloco, portoes lado a lado)."""
import os

from pixelkit.gif import save_gif
from revisao_05_chefes_partes.gaviao_tira import G_BLOCOS
from revisao_05_chefes_partes.imagens import lado_a_lado, previa
from revisao_05_chefes_partes.jacare_tira import JAC_BLOCOS

FUNDO_GIF = (90, 110, 140)


def _blocos(rotulo, linhas, nomes):
    return [("%s %s %d" % (rotulo, nome, li), linhas[li][b * 16:(b + 1) * 16])
            for li in (0, 4) for b, nome in enumerate(nomes)]


def folhas(jac, gav, pf, pt, out):
    previa(_blocos("jac", jac, JAC_BLOCOS), os.path.join(out, "revisao_05_jacare.png"), 2)
    previa(_blocos("gav", gav, G_BLOCOS), os.path.join(out, "revisao_05_gaviao.png"), 2)
    previa([("pf", pf[0]), ("pt", pt[0])], os.path.join(out, "revisao_05_portoes.png"), 4)
    # folha unica de resumo (linha 0 de tudo)
    resumo = [("j", jac[0][b * 16:(b + 1) * 16]) for b in range(6)]
    resumo += [("g", gav[0][b * 16:(b + 1) * 16]) for b in range(len(G_BLOCOS))]
    previa(resumo, os.path.join(out, "revisao_05.png"), 2)


def gifs(jac, gav, pf, pt, out):
    """GIFs (fundo azul-acinzentado, 3x)."""
    for b, nome in enumerate(JAC_BLOCOS):
        save_gif(os.path.join(out, "revisao_05_jacare_%s.gif" % nome), jac[0][b * 16:(b + 1) * 16],
                 delay_cs=8, scale=3, bg=FUNDO_GIF)
    save_gif(os.path.join(out, "revisao_05_jacare_derrota_final.gif"), jac[4][80:96], delay_cs=10,
             scale=3, bg=FUNDO_GIF)
    for b, nome in enumerate(G_BLOCOS):
        save_gif(os.path.join(out, "revisao_05_gaviao_%s.gif" % nome), gav[0][b * 16:(b + 1) * 16],
                 delay_cs=6, scale=3, bg=FUNDO_GIF)
    save_gif(os.path.join(out, "revisao_05_portoes.gif"),
             [lado_a_lado(a, b) for a, b in zip(pf[0], pt[0])], delay_cs=8, scale=4, bg=FUNDO_GIF)
