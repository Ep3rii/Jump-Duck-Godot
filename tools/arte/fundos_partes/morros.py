"""As duas camadas de colinas. Separacao por valor (regra da distancia):
  colinas_longe: verde medio #3e8948 chapado, sem contorno, matas #265c42/#193c3e (mais claro);
  colinas_perto: corpo #265c42 com crista #3e8948 e CONTORNO #193c3e de 1 px na silhueta toda,
  copas #265c42 com luz #3e8948 no alto/esquerda e contorno #193c3e proprio (assim as copas que
  sobem acima da crista se destacam do #3e8948 da camada de tras)."""
from fundos_partes.colinas import colinas, perfil
from fundos_partes.cores import E
from fundos_partes.grade import G


def colinas_longe():
    """Morro distante: verde medio #3e8948 chapado e sem contorno (um degrau abaixo da grama
    jogavel #63c74d, que nao aparece no fundo), matas mais escuras e casinhas. Fica mais claro
    que o morro de perto (o ar clareia o que esta longe)."""
    alt = perfil(56, [(17, 1, 0.5), (9, 3, 2.0), (4, 5, 4.1)])
    verde = E["3e8948"]

    def extras(cv, topo):
        # x=140 (era 125): com a camera em 0 (comeco das fases) a casinha caia atras do canto
        # da placa de dica em x=120 e lia como parte dela; em 140 fica no vao entre as dicas
        casinha(cv, topo, 140)
        casinha(cv, topo, 371)
    return colinas(90, alt, verde, verde, 0,
                   [(20, 3), (85, 5), (165, 2), (235, 4), (320, 6), (400, 2), (465, 3)], 4,
                   E["265c42"], E["193c3e"], extras=extras)


def casinha(cv, topo, x):
    """Casinha bem ao longe (pixels do jogo): parede clara 6x4 com o lado direito na sombra,
    telhado vermelho 8x2 e porta escura de 1x2, com o pe reto no ponto mais baixo do morro."""
    base = max(topo[(x + i) % G] for i in range(6)) + 2
    y0 = base - 4
    for xx in range(x, x + 6):
        for yy in range(y0, base):
            cv.px[yy][xx % G] = E["e8b796"] if xx < x + 4 else E["c28569"]
    for yy in range(y0 - 2, y0):
        for xx in range(x - 1, x + 7):
            cv.px[yy][xx % G] = E["a22633"]
    for yy in range(base - 2, base):
        cv.px[yy][(x + 2) % G] = E["3e2731"]


def colinas_perto():
    """Morro de perto: corpo verde-escuro #265c42, crista #3e8948 e contorno #193c3e (a grama
    jogavel #63c74d fica sempre mais clara e mais viva).
    Sem plantacoes: em amarelo pareciam feno jogavel, e em trigo/madeira pareciam caixa ou cerca
    (revisao das capturas 16x16). O morro fica so verde, com as moitas.
    Sem faixa escura na base: a ultima linha e o corpo #265c42, e o parallax.gd preenche abaixo
    da tira com ela. Assim os vaos entre os blocos de chao mostram o morro continuando, sem o
    degrau reto para um bloco #193c3e (revisao das capturas 15 e 16)."""
    alt = perfil(37, [(14, 2, 1.0), (6, 5, 0.3), (2, 9, 2.2)])
    return colinas(75, alt, E["265c42"], E["3e8948"], 2,
                   [(10, 2), (105, 4), (210, 3), (260, 2), (350, 5), (450, 3)], 6,
                   E["265c42"], E["193c3e"], mata_luz=E["3e8948"], contorno=E["193c3e"])
