"""Gaviaozinho: ave() desenha na grade de 32, em16() reduz aqui mesmo e retoque_ave()
redesenha a mao, no tamanho do jogo, bico, patas, olho, luz de cima e juntas internas."""
from inimigos_partes.ave import ASA_POSES, ASA_POSES_GAV, ave
from inimigos_partes.cores import G_ASA, G_ASA_LONGE, G_CORPO, G_PEITO
from inimigos_partes.desenho_16 import amplia2
from inimigos_partes.retoque_ave import cauda16, em16, retoque_ave


def gaviaozinho(pose, grito=False):
    velha = ASA_POSES.copy()  # poses proprias do gaviaozinho (o chefe usa ASA_POSES)
    ASA_POSES.update(ASA_POSES_GAV)
    try:
        a = ave(pose, 1.0, G_CORPO, G_ASA, G_ASA_LONGE, G_CORPO, G_ASA, peito=G_PEITO)
    finally:
        ASA_POSES.clear()
        ASA_POSES.update(velha)
    return amplia2(retoque_ave(em16(a), pose, cauda16(a), grito=grito))
