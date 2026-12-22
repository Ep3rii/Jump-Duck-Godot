"""As pecas (nome do arquivo -> quadros) que o inimigos.py e o previa16.py usam."""
from inimigos_partes.animacoes import ataque16, grito16, voo16
from inimigos_partes.aves import gaviaozinho
from inimigos_partes.jacare import jacare
from inimigos_partes.raposa import raposa

# Os quadros de grito so entram nas folhas com COM_GRITO = True. ATENCAO: ligar muda o numero
# de quadros das folhas, entao tem de ser gravado JUNTO com os scripts: scripts/inimigos/gaviaozinho.gd
# QUADROS := 48 (grito 32..47), usando
# esses quadros no estado "aviso". Com os scripts antigos a folha maior sai espremida no jogo.
COM_GRITO = False


def pecas():
    gav = voo16(gaviaozinho) + ataque16(gaviaozinho)                 # voo 0..15, rasante 16..31
    if COM_GRITO:
        gav += grito16(gaviaozinho)                                  # grito 32..47
    return {
        "raposa": [raposa(i) for i in range(16)],
        "jacare": [jacare(i) for i in range(32)],                       # nado 0..15, mordida 16..31
        "gaviaozinho": gav,
    }
