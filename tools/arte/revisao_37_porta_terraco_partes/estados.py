"""A porta fechada em cada quadro de 0 a 8 (scripts/objetos/portao_topo/folhas_portao_topo.gd):
0-3 esperando a chave (faixa de luz descendo pelas frestas e brilho girando no aro da
fechadura), 4 a chave de prata na fechadura, 5 a chave gira (estalo), 6 o ferrolho corre 7 px,
7 o ferrolho some na parede e a luz das frestas acende inteira, 8 fechada e destrancada."""
from revisao_30_portao_partes.cores import BRANCO, ESC, P_BRILHO, P_LUZ, P_SOMBRA, PEDRA
from revisao_30_portao_partes.folhas import FERRO_Y, ferrolho
from revisao_30_portao_partes.medidas import VAO_X1
from revisao_37_porta_terraco_partes.ferragens import ARO, ferragens
from revisao_37_porta_terraco_partes.tabuas import acende_frestas, tabuas, tinge_halo

RECUO_TODO = 26                    # ferrolho inteiro dentro da parede esquerda


def porta(brilho=None, recuo=None):
    """A porta fechada: tabuas, ferragens, luz nas frestas (brilho: ver tabuas._luz) e o
    ferrolho recuado 'recuo' px (None = sem ferrolho)."""
    px = tabuas()
    acende_frestas(px, brilho)
    ferragens(px)                              # o ferro tampa a luz por onde passa
    if recuo is not None:
        ferrolho(px, recuo)
    tinge_halo(px)
    return px


def _esperando(f):
    px = porta(brilho=f, recuo=0)
    n = len(ARO)
    for k in (0, n // 2):
        px[ARO[(f * 4 + k) % n]] = BRANCO     # o brilho gira no aro de latao
    return px


def _chave_em_pe():
    px = porta(recuo=0)
    for q in ((23, 36), (24, 36), (22, 37), (25, 37), (22, 38), (25, 38), (23, 39), (24, 39)):
        px[q] = P_BRILHO                       # argola da chave de prata (em pe)
    px[(23, 37)], px[(24, 37)] = P_LUZ, ESC
    px[(23, 38)], px[(24, 38)] = ESC, P_LUZ
    px[(23, 40)], px[(24, 40)] = PEDRA, P_SOMBRA
    return px


def _chave_girada():
    px = porta(recuo=0)
    for q in ((22, 37), (23, 37), (24, 37), (25, 37), (21, 38), (26, 38), (22, 39),
              (23, 39), (24, 39), (25, 39)):
        px[q] = P_BRILHO                       # a chave girada (deitada)
    px[(23, 38)], px[(24, 38)] = ESC, ESC
    for q in ((20, 34), (27, 34), (18, 42), (29, 42)):
        px[q] = BRANCO                         # estalo
    return px


def _ferrolho_correndo():
    px = porta(recuo=7)
    for q in ((22, 38), (23, 38), (24, 38), (25, 38), (23, 37), (24, 39)):
        px[q] = P_BRILHO
    px[(23, 37)] = BRANCO
    for q in ((VAO_X1 - 7, FERRO_Y - 2), (VAO_X1 - 9, FERRO_Y + 5)):
        px[q] = BRANCO                         # faisca da barra correndo
    return px


def _destrancada():
    px = porta(brilho="tudo", recuo=RECUO_TODO)
    for q in ((23, 36), (23, 38), (22, 37), (24, 37), (23, 37)):
        px[q] = BRANCO                         # a chave vira brilho
    return px


def porta_no_quadro(f):
    """A porta fechada no quadro f (0..8); do 9 em diante a porta destrancada que vai girar."""
    if f <= 3:
        return _esperando(f)
    estados = {4: _chave_em_pe, 5: _chave_girada, 6: _ferrolho_correndo, 7: _destrancada}
    if f in estados:
        return estados[f]()
    return porta()
