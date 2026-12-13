"""Poses proprias da aguia: mergulho e bico preso (no chao e na parede)."""
import math

from revisao_02_inimigos_partes.ave import ESP_AGU, ave
from revisao_02_inimigos_partes.cores import ESC
from revisao_02_inimigos_partes.gaviaozinho import angulos_do_voo, gav_voo
from revisao_02_inimigos_partes.grade import pixels

AJUSTES_DA_ORIGEM = 5


def agu_voo(i, esp=ESP_AGU):
    return gav_voo(i, esp)


def agu_mergulho(i, esp=ESP_AGU):
    """Mergulho em diagonal (laco de 16), com desenho novo em cada quadro: as asas recolhem e
    abrem um pouco num ciclo (2-3 px na ponta), as penas da ponta vibram em 4 estados, a cauda
    abre e fecha, as garras se ajeitam (recolhidas -> abertas -> fechando) e a cabeca estica."""
    f = 2 * math.pi * i / 16.0
    vib = (0, 1, -1, 1)[i % 4]                          # penas da ponta vibrando ao vento
    a1 = 12 + 14 * math.sin(f) + 3 * vib
    a2 = -14 + 12 * math.cos(f) - 5 * vib
    env = 0.80 + 0.13 * math.sin(f + 0.8)               # asa recolhe e abre
    pernas = 0.55 + 0.45 * math.cos(f)
    garra = (2, 2, 2, 1, 1, 0, 0, 0, 0, 0, 1, 1, 2, 2, 2, 2)[i]
    return ave(esp, a1=a1, a2=a2, env=env, giro=38 + 4 * math.sin(f + 2.0),
               pernas=pernas, garra=garra, cauda_abre=0.45 * math.sin(f + 1.2) + 0.1,
               pescoco=0.7 * math.sin(f - 1.0), cabeca_dy=0.5 * math.cos(f),
               far_a1=a1 - 10 + 8 * math.cos(2 * f), far_a2=a2 + 6 * vib)


def _ponta_bico(esp, giro, origem, pescoco=0.0, cabeca_dy=0.0, lado=False):
    """Onde cai a ponta do bico para um giro e origem dados: o pixel de bico mais baixo (chao)
    ou o mais a direita (lado = parede). Conta o anel de contorno em volta do bico."""
    cv = ave(esp, giro=giro, origem=origem, pescoco=pescoco, cabeca_dy=cabeca_dy)
    alvo = None
    bico = [(x, y) for y, x in pixels(cv) if cv.part[y][x] == "bico" and cv.px[y][x] not in (ESC, None)]
    for x, y in bico:
        chave = (x, y) if lado else (y, x)
        if alvo is None or chave > alvo[0]:
            alvo = (chave, (x, y))
    return alvo[1]


def _origem_que_crava(esp, giro, alvo, org, pescoco, lado=False):
    """Acha a origem que poe a ponta do bico exatamente em 'alvo' (5 ajustes)."""
    for _ in range(AJUSTES_DA_ORIGEM):
        p = _ponta_bico(esp, giro, org, pescoco=pescoco, lado=lado)
        org = (org[0] + alvo[0] - p[0], org[1] + alvo[1] - p[1])
    assert _ponta_bico(esp, giro, org, pescoco=pescoco, lado=lado) == tuple(alvo)
    return org


def agu_presa(i, esp=ESP_AGU, alvo=(20, 23)):
    """Bico preso no chao: corpo de bico para baixo, ponta do bico FIXA em 'alvo' (o PIVO_PRESA
    do jogo sai da montagem); puxa para tras, bate as asas desesperada e a cauda abana."""
    f = 2 * math.pi * i / 16.0
    giro = 50 + 6 * math.sin(f)
    a1 = 60 + 34 * math.sin(2 * f + 0.4) + 10 * math.sin(f)
    a2 = -20 - 25 * max(0.0, math.cos(2 * f))
    pesc = -0.6 * (0.5 - 0.5 * math.cos(f))
    org = _origem_que_crava(esp, giro, alvo, (alvo[0] - 12.0, alvo[1] - 17.0), pesc)
    return ave(esp, a1=a1, a2=a2, env=0.95, giro=giro, origem=org, pescoco=pesc, cauda_len=8.0,
               olho="fechado" if i in (5, 6) else "bravo", cauda_abre=0.3 * math.sin(f * 2 + 1),
               pernas=0.5 + 0.4 * math.sin(f), garra=1 + (i % 2), far_a1=a1 - 12 * math.cos(f))


def agu_parede(i, esp=ESP_AGU, alvo=(29, 12)):
    """Bico preso na parede: corpo deitado, bico enfiado de lado (ponta FIXA em 'alvo', o
    PIVO_PAREDE do jogo), asas batendo e o corpo puxando para tras."""
    f = 2 * math.pi * i / 16.0
    a1, a2, env, _ = angulos_do_voo((i * 2) % 16)
    a1 += 6 * math.sin(f)
    puxa = 0.5 - 0.5 * math.cos(f)
    giro = -6 * math.sin(f + 0.5)
    org = _origem_que_crava(esp, giro, alvo, (alvo[0] - 15.0, alvo[1]), 0.6 * puxa, lado=True)
    return ave(esp, a1=a1, a2=a2, env=env, giro=giro, origem=org, pescoco=0.6 * puxa,
               pernas=0.4 + 0.5 * puxa, garra=2 if puxa > 0.5 else 1, cauda_abre=0.3 * puxa,
               olho="fechado" if i in (9, 10) else "bravo", far_a1=a1 + 10 * math.cos(f))
