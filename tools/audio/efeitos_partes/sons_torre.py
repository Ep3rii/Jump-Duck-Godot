"""Sons da torre: a badalada do campanario (fase 7) e, na adega da Sala do Trono (fase 6), o aviso antes de cada barril rolar
(dois toques de madeira e o ronco grave comecando, para dar tempo de ouvir e se preparar, decisao
do dono) e o barril se despedacando numa parede."""
from efeitos_partes.camadas import Camada as C


def _toque_de_madeira(f0, atraso):
    return [C("triangulo", f0, f0 * 0.8, 0.07, 1.0, queda=0.03, atraso=atraso),
            C("ruido", 1800, 900, 0.04, 0.5, queda=0.02, atraso=atraso)]


TORRE = {
    "sino": (0.42, [C("seno", 196, 194, 1.6, 1.0, queda=0.7), C("seno", 392, 390, 1.3, 0.6, queda=0.5),
                    C("seno", 523, 520, 1.0, 0.45, queda=0.35), C("triangulo", 98, 97, 1.6, 0.6, queda=0.7),
                    C("ruido", 2500, 900, 0.05, 0.5, queda=0.02)]),
    "barril_aviso": (0.36, _toque_de_madeira(330, 0.0) + _toque_de_madeira(300, 0.16)
                     + [C("ruido", 260, 140, 0.55, 0.8, tremor=(18.0, 0.7), ataque=0.2, atraso=0.3),
                        C("seno", 70, 58, 0.55, 0.7, tremor=(18.0, 0.5), ataque=0.2, atraso=0.3)]),
    "barril_quebra": (0.40, [C("ruido", 3500, 700, 0.09, 1.0, queda=0.04),
                             C("ruido", 1500, 300, 0.25, 0.8, atraso=0.05, queda=0.12)]
                      + _toque_de_madeira(240, 0.02) + _toque_de_madeira(180, 0.09)),
}
