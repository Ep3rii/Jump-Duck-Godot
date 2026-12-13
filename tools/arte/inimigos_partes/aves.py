"""Gaviaozinho e aguia: ave() desenha na grade de 32, em16() reduz aqui mesmo e retoque_ave()
redesenha a mao, no tamanho do jogo, bico, patas, olho, luz de cima e juntas internas."""
from inimigos_partes.aguia_poses import aguia_presa
from inimigos_partes.ave import ASA_POSES, ASA_POSES_GAV, ave
from inimigos_partes.cores import (A_ASA, A_ASA_LONGE, A_BRANCO, A_CORPO, G_ASA, G_ASA_LONGE,
                                   G_CORPO, G_PEITO)
from inimigos_partes.desenho_16 import amplia2
from inimigos_partes.retoque_ave import cauda16, em16, retoque_ave

POSE_PRESA_INICIO = 7  # poses 7..22 = os 16 quadros de bico preso


def gaviaozinho(pose, grito=False):
    velha = ASA_POSES.copy()  # poses proprias do gaviaozinho (o chefe e a aguia usam ASA_POSES)
    ASA_POSES.update(ASA_POSES_GAV)
    try:
        a = ave(pose, 1.0, G_CORPO, G_ASA, G_ASA_LONGE, G_CORPO, G_ASA, peito=G_PEITO)
    finally:
        ASA_POSES.clear()
        ASA_POSES.update(velha)
    return amplia2(retoque_ave(em16(a), 1.0, pose, True, cauda=cauda16(a), grito=grito))


def aguia(pose, grito=False):
    if pose >= POSE_PRESA_INICIO:
        return aguia_presa(pose - POSE_PRESA_INICIO)
    return amplia2(retoque_ave(em16(ave(pose, 1.4, A_CORPO, A_ASA, A_ASA_LONGE, A_BRANCO, A_BRANCO,
                                        env=1.15)), 1.4, pose, False, grito=grito))
