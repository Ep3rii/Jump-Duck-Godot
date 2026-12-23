"""Corvo da torre mais claro: o de revisao_40 usava os mesmos tons da parede e do ceu das fases 7 a 10 e
quase sumia. O boneco, o tamanho e o pivo sao os mesmos; so mudam as cores do dorso, das asas e da cauda."""
from pixelkit.paleta import hexc
from revisao_40_ideias_partes import corvo

ARDOSIA, ACO, PRATA, CLARO = hexc("3a4466"), hexc("5a6988"), hexc("8b9bb4"), hexc("c0cbdc")
MALVA = hexc("b55088")

# a pelicula escura das fases tira mais de um tom: as asas precisam do cinza-aco para aparecer; o reflexo
# roxo do corvo antigo fica na luz delas
ESP_CLARO = dict(corvo.ESP_CORVO, corpo=PRATA, cabeca=PRATA, rosto=PRATA, asa=ACO, cauda=ACO, asa_longe=ARDOSIA,
                 sobrancelha=ARDOSIA, luz={PRATA: CLARO, ACO: MALVA})


def corvo_claro_tira():
    """(48 quadros, (largura, altura), pivo), como corvo.corvo_tira."""
    return corvo.corvo_tira(ESP_CLARO)
