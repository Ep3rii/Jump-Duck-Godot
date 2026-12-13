"""As tiras dos chefes (todas as linhas de dano ja montadas) que o chefes.py e o previa16.py
usam."""
from chefes_partes.gaviao_cores import G_NIVEIS
from chefes_partes.gaviao_estados import gaviao
from chefes_partes.jacare_cores import JG_ESTAGIOS
from chefes_partes.jacare_gigante import jacare_gigante
from inimigos_partes.desenho_16 import tira
from pixelkit.canvas import Canvas


def _empilha(linhas):
    cv = Canvas(linhas[0].w, linhas[0].h * len(linhas))
    for j, ln in enumerate(linhas):
        cv.blit(ln, 0, j * ln.h)
    return cv


def tira_jacare():
    """Tira do jacare gigante: 64 quadros lado a lado (16 por estado) em JG_ESTAGIOS linhas, uma
    por golpe levado (linha 0 = inteiro). O jogo escolhe a linha por max_hp - hp."""
    return _empilha([tira([jacare_gigante(i, dano) for i in range(64)]) for dano in range(JG_ESTAGIOS)])


def tira_gaviao():
    """Tira do gaviao chefe: 80 quadros de 48x48 lado a lado em G_NIVEIS linhas, uma por estagio
    de dano (linha 0 = inteiro). O jogo desce uma linha a cada 2 golpes levados."""
    return _empilha([tira([gaviao(i, nivel) for i in range(80)]) for nivel in range(G_NIVEIS)])


def pecas():
    return {
        "chefe_jacare": [tira_jacare()],  # 1 Canvas ja montado: 64 quadros x 5 linhas de dano
        "chefe_gaviao": [tira_gaviao()],  # 1 Canvas ja montado: 80 quadros 48x48 x 5 linhas de dano
    }
