"""Poses do boneco de ave que o gaviaozinho e o corvo dividem (voo, rasante, grito, derrota)."""
import math

from revisao_02_inimigos_partes.ave import ESP_GAV, ave
from revisao_02_inimigos_partes.grade import dissolve


def angulos_do_voo(i, n=16):
    """Angulos da batida de asa: descida rapida (asa esticada, 7 quadros), subida lenta (mao
    dobrada, 9 quadros). Devolve (a1, a2, env, dy)."""
    f = i / float(n)
    if f < 0.4375:
        t = f / 0.4375
        e = 0.5 - 0.5 * math.cos(math.pi * t)
        return (72 - 128 * e, -6 - 10 * math.sin(math.pi * t), 1.0 + 0.06 * math.sin(math.pi * t),
                -1.0 * math.sin(math.pi * t))
    t = (f - 0.4375) / 0.5625
    e = 0.5 - 0.5 * math.cos(math.pi * t)
    return -56 + 128 * e, -58 + 40 * e, 0.84 + 0.12 * e, 0.9 * math.sin(math.pi * t)


def gav_voo(i, esp=ESP_GAV):
    a1, a2, env, dy = angulos_do_voo(i)
    cauda = 0.15 * math.sin(2 * math.pi * (i - 3) / 16.0)
    return ave(esp, a1=a1, a2=a2, env=env, dy=round(dy), cauda_abre=cauda,
               far_a1=a1 - 8 * math.sin(2 * math.pi * i / 16.0))


def gav_rasante(i, esp=ESP_GAV):
    """Arco do rasante (i/15 = fase t do arco): desce de bico para baixo com as asas fechadas,
    abre as garras e freia no ponto mais baixo, sobe batendo as asas de volta."""
    t = i / 15.0
    giro = 34 * math.cos(math.pi * t) if t < 0.5 else 22 * math.cos(math.pi * t)  # + = bico para baixo
    perto = math.exp(-((t - 0.5) / 0.17) ** 2)           # 1 no ponto mais baixo
    if t < 0.5:
        a1 = 14 + 50 * perto + 4 * math.sin(i * 2.1)
        a2 = -14 - 6 * perto
        env = 0.78 + 0.2 * perto
    else:
        s = (t - 0.5) / 0.5
        a1 = 64 - 90 * math.sin(math.pi * s * 1.5) * (1 - 0.3 * perto)
        a2 = -12 - 30 * max(0.0, math.sin(math.pi * s * 1.5 + 1.0))
        env = 0.98 - 0.08 * s
    return ave(esp, a1=a1, a2=a2, env=env, giro=giro, pernas=perto, garra=int(round(2 * perto)),
               cauda_abre=0.35 * perto, cabeca_dy=0.6 * perto, far_a1=a1 - 6)


def gav_grito(i, esp=ESP_GAV, abre_max=2):
    """Aviso: para no ar, ergue as asas aos poucos batendo curto, arrepia a crista e abre e
    fecha o bico gritando (16 quadros, laco)."""
    f = i / 16.0
    sobe = 0.5 - 0.5 * math.cos(2 * math.pi * f)          # asas sobem e voltam no laco
    a1 = 38 + 28 * sobe + 8 * math.sin(4 * math.pi * f + 0.6)
    a2 = -26 - 14 * sobe + 7 * math.cos(4 * math.pi * f)
    bico = (0, 1, 2, 2, 1, 2, 2, 1, 0, 0, 1, 2, 2, 2, 1, 0)[i]
    bico = min(bico, abre_max)
    crista = (0, 0, 1, 1, 2, 2, 2, 2, 2, 2, 1, 1, 1, 0, 0, 0)[i]
    dy = round(-0.8 * math.sin(4 * math.pi * f))
    return ave(esp, a1=a1, a2=a2, env=0.92 + 0.08 * sobe, dy=dy, bico=bico, crista=crista,
               cauda_abre=0.25 * sobe, cabeca_dy=-0.4 * sobe, far_a1=a1 + 4)


def _penas(i, n, seed, alcance):
    out = []
    if i < 2:
        return out
    for j in range(n):
        ang = seed * 1.7 + j * 2.4
        r = (i - 1) * alcance / 14.0 * (0.6 + 0.4 * ((j * 37 + seed) % 5) / 4.0)
        out.append((math.cos(ang) * r, math.sin(ang) * r * 0.7 - (i - 1) * 0.25 + 2))
    return out


def ave_derrota(i, esp):
    """Rodopio: o boneco gira (cada quadro um angulo), asas moles, olhos em X, penas soltando;
    os ultimos quadros somem em quadriculado (o jogo faz a queda)."""
    giro = -(i * 34 + 4 * i * i / 15.0)
    a1 = 30 + 40 * math.sin(i * 1.3)
    a2 = -40 + 25 * math.cos(i * 0.9)
    cv = ave(esp, a1=a1, a2=a2, env=0.72, giro=giro, olho="x", bico=1, pernas=0.6, garra=1, cauda_len=7.6,
             penas_soltas=_penas(i, 4, 3, 9 * esp["k"]))
    if i >= 12:
        cv = dissolve(cv, (i - 11) / 5.0, i)
    return cv
