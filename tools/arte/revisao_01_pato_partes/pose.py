"""Pose do pato (dicionario de parametros) e ciclos de pernas.

Perna = (quadril x, pe x, pe y, dedos); dedos sao deslocamentos a partir do pe."""
EM_PE_T = (5, 5, 14, ((1, 0),))
EM_PE_F = (8, 8, 14, ((1, 0),))
FR = ((1, 0),)          # dedo para a frente
TR = ((-1, 0),)         # dedo para tras (pe erguido atras)
BX = ((0, 1),)          # dedo para baixo (pe solto no ar)
BXF = ((1, 1),)

# ciclo de corrida de UMA perna (dx do pe em relacao ao quadril, linha do pe, dedo); 16 fases
CORRIDA = [(2, 14, FR), (1, 14, FR), (0, 14, FR), (-1, 14, FR), (-2, 14, FR), (-3, 14, TR),
           (-3, 13, TR), (-2, 13, TR), (-1, 13, TR), (0, 13, FR), (1, 13, FR), (2, 13, FR),
           (3, 13, FR), (3, 13, BXF), (3, 14, FR), (2, 14, FR)]

# andar calmo de UMA perna (dx do pe em relacao ao quadril, linha do pe, dedo): passada curta
# (o pe anda so de -1 a +1), 8 quadros apoiado e 8 erguido 1 px; a outra perna defasada 8
ANDAR = [(1, 14, FR), (1, 14, FR), (0, 14, FR), (0, 14, FR), (0, 14, FR), (-1, 14, FR),
         (-1, 14, FR), (-1, 14, TR), (-1, 13, TR), (-1, 13, TR), (0, 13, TR), (0, 13, FR),
         (1, 13, FR), (1, 13, FR), (1, 14, FR), (1, 14, FR)]


def pernas_ciclo(ciclo, i, desc=8, ht=5, hf=8):
    a = ciclo[i % 16]
    b = ciclo[(i + desc) % 16]
    return (ht, ht + a[0], a[1], a[2]), (hf, hf + b[0], b[1], b[2])


def P(**kw):
    return kw


def base(**kw):
    p = dict(pt=EM_PE_T, pf=EM_PE_F, asa="f0", cauda="n")
    p.update(kw)
    return p
