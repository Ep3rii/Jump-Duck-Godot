"""Revisao de arte, lote 33: investida do gaviaozinho e riscos de vento finos.

Pecas (gravadas com --salvar em assets/sprites/arte/, 1 px do arquivo = 1 px do jogo):
  gaviaozinho_ataque.png  1296x29  quadro 27x29 (a MESMA janela e o MESMO PIVO (13,14) de
                                   gaviaozinho.png, de revisao_02_inimigos.py)
                                   preparo 0-15, investida 16-31, recuperacao 32-47
      preparo:     recua no ar, ergue as asas bem alto, arrepia a crista e abre o bico; nos
                   ultimos quadros da o bote para a frente fechando as asas (a investida sai
                   logo depois, sem pausa).
      investida:   voo reto e rapido: corpo inclinado de bico para a frente, asas varridas para
                   tras quase fechadas (tremendo), garras abertas para a frente.
      recuperacao: freia empinando, abre as asas para a frente, leque da cauda aberto, recolhe
                   as garras e volta a bater as asas ate a pose do voo (quadro 0 de
                   gaviaozinho.png).
  vento_fino.png          256x32   quadro 16x16, 2 linhas de 16 (linha 0 horizontal apontando
                                   para a direita, linha 1 vertical para cima)
      risco de vento de 1 px: nasce na cauda, corre, faz uma curvinha de 1 px na ponta no meio
      da vida e se desfaz em tracinhos. Cores claras da paleta (sem contorno: efeito); o jogo
      desenha em quadriculado (PixelFx.material_dither) para ficar transparente.

Estilo: o boneco de ave de revisao_02_inimigos.py (poligonos, juntas em meio-tom, contorno
3e2731 so na silhueta); cada quadro tem os angulos proprios (16 desenhos distintos por bloco).

Uso: python tools/arte/revisao_33_gaviaozinho.py [--salvar]
     previa em tools/arte/saida/revisao_33.png e GIFs revisao_33_*.gif"""
import itertools
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.canvas import Canvas  # noqa: E402
from pixelkit.gif import save_gif  # noqa: E402
from pixelkit.paleta import hexc  # noqa: E402
from revisao_02_inimigos_partes.ave import ESP_GAV, ave  # noqa: E402
from revisao_02_inimigos_partes.conferencia import confere  # noqa: E402
from revisao_02_inimigos_partes.gaviaozinho import gav_voo  # noqa: E402
from revisao_02_inimigos_partes.grade import salva_png  # noqa: E402
from revisao_02_inimigos_partes.montagem import esp_grande  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)

ESP = esp_grande(ESP_GAV)
# janela do gaviaozinho.png (revisao_02): 27x29 com o meio do corpo em (13, 14)
JANELA = (27, 29)
PIVO = (13, 14)
MARGEM = 1


def _ease(t):
    return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, t)))


# ------------------------------------------------------------------ poses
def preparo(i):
    """0-9: recua e ergue as asas (crista e bico abrindo); 10-15: bote para a frente."""
    if i < 10:
        t = _ease(i / 9.0)
        a1 = 44 + 46 * t + 3 * math.sin(i * 1.7)
        a2 = -14 - 30 * t
        env = 1.0 - 0.04 * t
        giro = -16 * t
        dx = -2.0 * t
        crista = (0, 0, 1, 1, 1, 2, 2, 2, 2, 2)[i]
        bico = (0, 0, 0, 1, 1, 2, 2, 2, 1, 1)[i]
        pernas = 0.0
        cauda = 0.45 * t
    else:
        t = _ease((i - 10) / 5.0)
        a1 = 90 - 78 * t
        a2 = -44 + 26 * t
        env = 0.96 - 0.16 * t
        giro = -16 + 28 * t
        dx = -2.0 + 2.0 * t
        crista = 2 if i < 13 else 1
        bico = 1 if i < 12 else 0
        pernas = 0.5 * t
        cauda = 0.45 - 0.35 * t
    return ave(ESP, a1=a1, a2=a2, env=env, giro=giro, dx=round(dx), bico=bico, crista=crista,
                   pernas=pernas, garra=1 if pernas > 0.3 else 0, cauda_abre=cauda,
                   cabeca_dy=0.5 * (-1 if i < 10 else 1), far_a1=a1 + 5)


def investida(i):
    """Dash reto: asas para tras tremendo, garras para a frente, pescoco esticado."""
    f = i / 16.0
    a1 = 8 + 9 * math.sin(2 * math.pi * f * 2 + 0.4) + 0.6 * i
    a2 = -18 - 6 * math.cos(2 * math.pi * f * 2)
    env = 0.78 + 0.05 * math.sin(2 * math.pi * f + 1.0)
    giro = 12 + 3 * math.sin(2 * math.pi * f) - 0.25 * i
    pernas = 0.6 + 0.4 * math.sin(math.pi * min(1.0, (i + 1) / 10.0))
    garra = 2 if 3 <= i <= 12 else 1
    pescoco = 0.3 + 0.5 * math.sin(math.pi * i / 15.0)
    dy = round(0.8 * math.sin(2 * math.pi * f * 2))
    return ave(ESP, a1=a1, a2=a2, env=env, giro=giro, dx=-1, dy=dy, pernas=pernas, garra=garra,
                   pescoco=pescoco, cauda_abre=-0.15, cauda_len=9.8, far_a1=a1 - 4)


def recuperacao(i):
    """0-6: freia empinando com as asas abertas para a frente; 7-15: bate de volta ao voo."""
    if i < 7:
        t = _ease(i / 6.0)
        a1 = 12 + 92 * t
        a2 = -18 - 22 * t
        env = 0.8 + 0.2 * t
        giro = 10 - 30 * t
        pernas = 1.0 - 0.3 * t
        garra = 2 if i < 3 else 1
        cauda = 0.2 + 0.5 * t
        dx = round(-0.4 - 1.0 * t)
    else:
        t = (i - 7) / 8.0
        # uma batida forte para baixo e a subida devagar ate a pose 0 do voo (a1 72, a2 -6)
        if t < 0.45:
            e = _ease(t / 0.45)
            a1 = 104 - 140 * e
            a2 = -40 + 10 * e
        else:
            e = _ease((t - 0.45) / 0.55)
            a1 = -36 + 104 * e
            a2 = -30 + 22 * e
        env = 1.0 - 0.1 * math.sin(math.pi * t)
        giro = -20 + 20 * _ease(t)
        pernas = max(0.0, 0.7 - 0.9 * t)
        garra = 0
        cauda = 0.7 - 0.6 * t
        dx = round(-1.0 + 1.0 * t)
    return ave(ESP, a1=a1, a2=a2, env=env, giro=giro, dx=dx, pernas=pernas, garra=garra,
                   cauda_abre=cauda, crista=1 if i < 4 else 0, far_a1=a1 + 3)


def recorta(q):
    """Recorta o quadro grande na janela do gaviaozinho.png (pivo no mesmo ponto)."""
    W, H = JANELA
    ax, ay = ESP["piv"][0] - PIVO[0], ESP["piv"][1] - PIVO[1]
    cv = Canvas(W, H)
    fora = 0
    for y, x in itertools.product(range(q.h), range(q.w)):
        if q.px[y][x] is None:
            continue
        nx, ny = x - ax, y - ay
        if MARGEM <= nx < W - MARGEM and MARGEM <= ny < H - MARGEM:
            cv.px[ny][nx] = q.px[y][x]
        else:
            fora += 1
    return cv, fora


def ataque_tira():
    grandes = ([preparo(i) for i in range(16)] + [investida(i) for i in range(16)]
               + [recuperacao(i) for i in range(16)])
    out, ruins = [], []
    for i, q in enumerate(grandes):
        cv, fora = recorta(q)
        if fora:
            ruins.append((i, fora))
        out.append(cv)
    return out, ruins


# ------------------------------------------------------------------ vento fino
V_CAB, V_MEIO, V_CAUDA = hexc("ffffff"), hexc("c0cbdc"), hexc("8b9bb4")


def risco_h(i):
    """Risco horizontal de 1 px num quadro 16x16 (linha do meio y = 7), indo para a direita."""
    cv = Canvas(16, 16)
    f = i / 15.0
    cab = 4 + int(round(9 * f))                            # a ponta anda dentro do quadro
    comp = (1, 2, 4, 6, 8, 9, 10, 10, 11, 11, 10, 9, 8, 6, 5, 3)[i]  # cresce e some
    y = 7
    for k in range(comp):
        x = cab - k
        if x < 0:
            break
        frac = k / max(1.0, comp - 1.0)
        # cauda em tracinhos (some de tras para a frente na segunda metade da vida)
        if frac > 0.55 and (k + i) % 2 == 1:
            continue
        if f > 0.7 and frac > 1.6 - f:
            continue
        cor = V_CAB if k == 0 else (V_MEIO if frac < 0.6 else V_CAUDA)
        cv.px[y][x] = cor
    if i == 15:  # ultimo sopro: so tres pontinhos espalhados
        cv = Canvas(16, 16)
        for x in (cab, cab - 2, cab - 5):
            cv.px[y][x] = V_MEIO if x != cab else V_CAB
    # curvinha na ponta no meio da vida (sobe 1 px e volta)
    if 4 <= i <= 10:
        sobe = 1 if i < 8 else 2
        cx = min(15, cab + 1)
        cv.px[y - sobe][cx] = V_CAB
        if i in (6, 7, 8):
            cv.px[y - 1][cx] = V_MEIO
    # fiapo paralelo curto embaixo, defasado (so em parte da vida)
    if 2 <= i <= 12:
        L = 1 + (i % 4)
        x0 = cab - 3 - (i % 3)
        for xk in [x0 - k for k in range(L) if 0 <= x0 - k < 16]:
            cv.px[y + 2][xk] = V_CAUDA
    return cv


def risco_v(i):
    """O mesmo risco subindo (girado: a ponta para cima)."""
    h = risco_h(i)
    cv = Canvas(16, 16)
    for y, x in itertools.product(range(16), range(16)):
        c = h.px[y][x]
        if c is not None:
            # (x, y) -> coluna 15-y, linha 15-x: a direita vira o alto
            cv.px[15 - x][15 - y] = c
    return cv


# ------------------------------------------------------------------ saida
BLOCOS = [(0, "preparo"), (16, "investida"), (32, "recuperacao")]


def tira(quadros, linhas=1):
    w, h = quadros[0].w, quadros[0].h
    por = len(quadros) // linhas
    cv = Canvas(w * por, h * linhas)
    for i, q in enumerate(quadros):
        cv.blit(q, (i % por) * w, (i // por) * h)
    return cv


def previa(ataque, voo0, vento):
    S, M = 4, 3
    linhas = [ataque[0:16], ataque[16:32], ataque[32:48], vento[0:16], vento[16:32]]
    W = max(sum(q.w + M for q in ln) for ln in linhas) + M + voo0.w + M
    H = sum(ln[0].h + M for ln in linhas) + M
    cv = Canvas(W, H)
    for y in range(H):
        for x in range(W):
            cv.px[y][x] = hexc("262b44") if (y // 4) % 2 else hexc("3a4466")
    y = M
    for n, ln in enumerate(linhas):
        x = M
        if n == 2:  # a recuperacao termina na pose do voo: o quadro 0 do voo ao lado
            pass
        for q in ln:
            cv.blit(q, x, y)
            x += q.w + M
        if n == 2:
            cv.blit(voo0, x + M, y)
        y += ln[0].h + M
    big = Canvas(W * S, H * S)
    big.blit(cv, 0, 0, S)
    salva_png(big, os.path.join(OUT, "revisao_33.png"))
    bg = (38, 43, 68)
    for ini, rot in BLOCOS:
        save_gif(os.path.join(OUT, "revisao_33_%s.gif" % rot), ataque[ini:ini + 16], delay_cs=4, scale=6, bg=bg)
    save_gif(os.path.join(OUT, "revisao_33_ataque.gif"), ataque, delay_cs=4, scale=6, bg=bg)
    save_gif(os.path.join(OUT, "revisao_33_vento.gif"), vento[:16], delay_cs=5, scale=8, bg=bg)


def main():
    ataque, ruins = ataque_tira()
    vento = [risco_h(i) for i in range(16)] + [risco_v(i) for i in range(16)]
    ok = confere("ataque", ataque, BLOCOS)
    ok &= confere("vento_fino", vento, [(0, "horizontal"), (16, "vertical")])
    if ruins:
        print("  ataque: desenho fora da janela 27x29 nos quadros %s <<<" % ruins)
        ok = False
    else:
        print("  ataque: tudo dentro da janela 27x29 com 1 px de margem (pivo (13,14))")
    voo0, _ = recorta(gav_voo(0, ESP))
    previa(ataque, voo0, vento)
    if "--salvar" in sys.argv and ok:
        salva_png(tira(ataque), os.path.join(ARTE, "gaviaozinho_ataque.png"))
        salva_png(tira(vento, 2), os.path.join(ARTE, "vento_fino.png"))
        print("salvo em assets/sprites/arte/: gaviaozinho_ataque.png, vento_fino.png")
    print("ok" if ok else "ATENCAO: bloco com quadro repetido ou desenho cortado")
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
