"""Corrida e pulo em 16: as poses aprovadas da grade de 32 (pato_partes) interpoladas e
reduzidas, com o acabamento em 16."""
from pato16_partes.acabamento import branco16
from pato16_partes.cores import N
from pato16_partes.interpolacao import interpola
from pato_partes.asa import air_variant
from pato_partes.corrida import RUN_CYCLE, idle_body, look_forward, run_frame
from pato_partes.limpeza import clean_feet_outline

# queda em laco: duas batidas iguais de 8 quadros (cada chave dura exatamente 2 quadros)
FALL16 = [((2, 0, -2, 0), 0, "alta"),
          ((2, 0, -1, 1), 0, "meia"),
          ((1, 1, -2, 0), 0, "dobrada"),
          ((2, 0, -2, 0), 0, "meia"),
          ((3, 1, -2, 0), 0, "alta"),
          ((2, 0, -3, 1), 0, "meia"),
          ((1, 1, -2, 0), 0, "dobrada"),
          ((2, 0, -2, 0), 0, "meia")]


def correndo():
    body = look_forward(idle_body())
    # balanco sem subir acima da pose de contato (a cabeca ja encosta no topo do quadro): na
    # passagem o corpo fica onde esta e no contato desce 1 px em 16 (2 na grade de 32)
    chaves = [(a, b, c, d, bal * 2 + 2) for a, b, c, d, bal in RUN_CYCLE]
    return [branco16(clean_feet_outline(run_frame(body, c))) for c in interpola(chaves, N, True)]


def no_ar(chaves, laco, em_pose=False):
    body = look_forward(idle_body())
    return [branco16(air_variant(body, pernas, bal, asa, "AC"))
            for pernas, bal, asa in interpola(chaves, N, laco, em_pose)]
