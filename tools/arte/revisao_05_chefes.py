"""Revisao de arte, lote 5: chefes (jacare gigante e gaviao chefe) e portoes das arenas.

Tudo desenhado direto em pixels do jogo (1 px do arquivo = 1 px do jogo), so com cores da
Endesga 32, alfa 0 ou 255. Reaproveita o corpo e as marcas de dano de tools/arte/chefes.py (que
nao e editado) e acrescenta os estados que faltavam, cada animacao com 16 desenhos diferentes:

chefe_jacare.png  -- quadros de 72x32, 96 por linha, 5 linhas (uma por golpe levado, JG_ESTAGIOS)
   0..15 nado      uma onda corre do pescoco ate a ponta da cauda: corcova + vale no dorso,
                   cristas subindo e descendo cada uma na sua fase, cauda em arco de ate 4 px
                   (a ponta faz uma elipse), patas remando em fase oposta (abrem empurrando,
                   fecham voltando), cabeca respirando 1 px; pisca 1x. Diferenca minima entre
                   quadros do bloco >= 85 px
  16..31 salto     uma pose por fase do arco: 16 = saindo da agua (focinho para cima) ... 31 =
                   caindo de volta (focinho para baixo); o jogo escolhe pela velocidade vertical
  32..47 mordida   abertura gradual em 16 passos (a maxila sobe 1 px a cada 2 quadros e, nos
                   impares, a ponta da mandibula cai 1 px)
  48..63 dor       dor de dente (bochecha inchada, curativo e estrelas), igual ao chefes.py
  64..79 pisao     tocado 1 vez ao levar o pisao: cabeca achatada, olhos em X, tontura, bolhas
                   e volta ao normal piscando
  80..95 derrota   achata, vira de barriga para cima (16 passos) e fica boiando com as patas
                   tremendo e bolhas saindo
chefe_gaviao.png  -- quadros de 48x48, 192 por linha, 5 linhas de dano (G_NIVEIS)
   0..15 voo           batida assimetrica (desce rapido com a asa aberta, sobe com ela dobrada)
  16..31 grito         asas no alto vibrando, bico aberto, corpo tremendo
  32..47 mergulho      32..39 entrada (a asa fecha e o corpo inclina; tocada 1 vez),
                       40..47 laco (asa colada tremendo, linhas de vento passando)
  48..63 investida     (chefes.py)
  64..79 atordoado     (chefes.py)
  80..95 raspar garras pairando baixo, batida curta com 16 angulos de asa, corpo subindo 1 px;
                       cada garra estica, risca para tras, recolhe e volta (a de tras meio ciclo
                       atrasada, em laranja mais fundo); faisca e risco de poeira so na que raspa
  96..111 furia        penas erissadas, asas no alto e a paleta be4a2f/e43b44/a22633 pulsando
 112..127 fuga c/ chave voo subindo com a chave dourada pendurada nas garras, rindo
 128..143 fala         pairando devagar, o bico mexendo como quem fala
 144..159 derrota      rodopio com olhos em X e penas soltando
 160..175 grito clarao  o grito com a paleta trocada por ffffff/fee761 (pisca do aviso)
 176..191 voo furia     o voo com a paleta vermelha (pulsos da etapa 2)
  Contorno externo 3e2731 (o mesmo das aves menores); 181425 so no miolo (pupila, sobrancelha).
  EXCECAO CONSCIENTE: o jacare gigante fica com contorno 193c3e (JV_ESC), igual ao jacare comum
  (jacare.png, lote 2), e nao 3e2731 como os outros chefes. Se um dia mudar, mudar os dois
  jacares juntos, nunca so o chefe.
portao_fazenda.png / portao_torre.png -- 16 quadros de 16x48, 0 = aberto ... 15 = fechado. As
  alturas sao as de objetos.py (PORTAO_ALTURAS); os quadros cheios do fim (10, 12, 14, 15) agora
  sao desenhos diferentes (juncos balancando / brilho descendo pelas barras e faiscas no chao).
  Contorno: barranco 3e2731 com a grama em 193c3e; grade de ferro em 181425.

Uso: python tools/arte/revisao_05_chefes.py [--salvar]
  previa: tools/arte/saida/revisao_05.png (+ revisao_05_*.gif); --salvar grava os PNG 1:1."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from PIL import Image  # noqa: E402
from pixelkit.canvas import Canvas  # noqa: E402
from pixelkit.contorno import contorna, CONTORNO, CONTORNO_FOLHA, CONTORNO_PEDRA  # noqa: E402
from pixelkit.gif import save_gif  # noqa: E402
from pixelkit.paleta import hexc, ENDESGA32  # noqa: E402
from estilo import Desenho  # noqa: E402
import chefes as ch  # noqa: E402
import inimigos as ini  # noqa: E402
from objetos_partes import cores as ob_cores  # noqa: E402
from objetos_partes import portoes as ob_portoes  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)

C_BICHO = hexc(CONTORNO)
C_FOLHA = hexc(CONTORNO_FOLHA)
C_PEDRA = hexc(CONTORNO_PEDRA)
BRANCO, AMARELO, OURO, LARANJA = hexc("ffffff"), hexc("fee761"), hexc("feae34"), hexc("f77622")
CIANO, AZUL_ESC = hexc("2ce8f5"), hexc("124e89")
POEIRA, POEIRA_L = hexc("8b9bb4"), hexc("c0cbdc")
VERM, VERM_L, VERM_S = hexc("e43b44"), hexc("f6757a"), hexc("a22633")

V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def _vazio(cv, x, y):
    return not cv.inside(x, y) or cv.px[y][x] is None


def _desloca(cv, dx, dy):
    out = Canvas(cv.w, cv.h)
    for y in range(cv.h):
        for x in range(cv.w):
            c = cv.px[y][x]
            if c is not None and cv.inside(x + dx, y + dy):
                out.px[y + dy][x + dx] = c
                out.part[y + dy][x + dx] = cv.part[y][x]
    return out


def _troca(cv, mapa):
    """Troca de paleta (um passo so: cada cor original -> a nova)."""
    out = Canvas(cv.w, cv.h)
    for y in range(cv.h):
        for x in range(cv.w):
            c = cv.px[y][x]
            out.px[y][x] = mapa.get(c, c) if c is not None else None
            out.part[y][x] = cv.part[y][x]
    return out


def _bolha(cv, x, y, grande=False):
    """Bolhinha de ar (miolo ciano e brilho branco, contorno 124e89) so em casas vazias."""
    if grande:
        pts = {(x, y): BRANCO, (x + 1, y): CIANO, (x, y + 1): CIANO, (x + 1, y + 1): CIANO}
    else:
        pts = {(x, y): BRANCO}
    if all(cv.inside(px, py) for px, py in pts):
        ch._remendo(cv, pts, AZUL_ESC, por_cima=False)


# =====================================================================================
# jacare gigante (72x32)
# =====================================================================================
JW, JH, JB = ch.JG_W, ch.JG_H, ch.JG_BARRIGA
JV, JV_L, JV_ESC = ch.VERDE, ch.VERDE_L, ch.VERDE_ESC


def _boca_aberta(cv, H, Bh, k, j, dentes_cima, dentes_baixo):
    """ch._boca_aberta com a mandibula podendo cair j px na ponta (vao ate Bh - 7 + j)."""
    x0 = H + 4
    for x in range(x0, JW):
        vao = [y for y in range(Bh - 8 - k, Bh - 7 + j) if cv.px[y][x] is None]
        if not vao or x == JW - 1:
            continue
        n = len(vao)
        o = min(n, 1 + (x - x0))
        cunha = n - o
        if cunha:
            acima = vao[0] - 1
            if cv.px[acima][x] == JV_ESC:
                cv.px[acima][x] = JV
            for y in vao[:cunha - 1]:
                cv.px[y][x] = JV
            cv.px[vao[cunha - 1]][x] = JV_ESC
        for y in vao[cunha:]:
            cv.px[y][x] = ch.BOCA_ESC if x == x0 else ch.BOCA
        if o < 2:
            continue
        comp = 2 if o >= 5 else 1
        if x in dentes_cima:
            for t in range(comp):
                cv.px[vao[cunha + t]][x] = ch.DENTE
        if x in dentes_baixo:
            for t in range(comp):
                cv.px[vao[n - 1 - t]][x] = ch.DENTE


def _olho_jac(cv, ox, ey, tipo, giro=0):
    """Olho do jacare na posicao (ox, ey) = canto de cima do olho 2x2."""
    if tipo == "normal":
        for y in (ey, ey + 1):
            cv.set(ox, y, ch.OLHO)
            cv.set(ox + 1, y, ch.PUPILA)
        cv.set(ox, ey - 1, JV_ESC)
        cv.set(ox + 1, ey - 1, JV_ESC)
    elif tipo == "fechado":  # palpebra: linha escura no meio do olho
        for x in (ox, ox + 1):
            cv.set(x, ey, JV)
            cv.set(x, ey + 1, JV_ESC)
        cv.set(ox - 1, ey + 1, JV_ESC)
    elif tipo == "x":  # X de 3x3 (nocaute), inteiro dentro do cranio
        c = ey + 2
        for x, y in ((ox - 1, c - 1), (ox, c - 1), (ox + 1, c - 1), (ox - 1, c), (ox, c),
                     (ox + 1, c), (ox - 1, c + 1), (ox, c + 1), (ox + 1, c + 1)):
            cv.set(x, y, JV)
        for x, y in ((ox - 1, c - 1), (ox + 1, c - 1), (ox, c), (ox - 1, c + 1), (ox + 1, c + 1)):
            cv.set(x, y, ch.PUPILA)
    elif tipo == "tonto":  # iris inteira e a pupila de 1 px dando a volta
        for y in (ey, ey + 1):
            cv.set(ox, y, ch.OLHO)
            cv.set(ox + 1, y, ch.OLHO)
        dx, dy = ((0, 0), (1, 0), (1, 1), (0, 1))[giro % 4]
        cv.set(ox + dx, ey + dy, ch.PUPILA)
        cv.set(ox, ey - 1, JV_ESC)
        cv.set(ox + 1, ey - 1, JV_ESC)


def jac_pose(dano, cauda=(0, 0, 0, 0), pt=(0, 0), pf=(0, 0), patas_salto=False, k=0, j=0,
             mordida=False, achata=0, dor=False, fase=0.0, olho="normal", giro_olho=0,
             lingua=0, sem_dentes=False, dy_cab=0, cristas_up=None, lombo=None,
             cauda_dx=(0, 0)):
    """O corpo do jacare gigante de chefes.jacare_gigante, com tudo parametrizado.
    cauda = deslocamento vertical dos 4 segmentos da cauda (ponta .. base); pt/pf = (dx, dy) das
    patas de tras e da frente; k = maxila aberta; j = queda da ponta da mandibula; achata = px
    que o cranio perde (pisao); dy_cab = px que a cabeca sobe (respiracao no nado, o queixo fica
    no lugar); cristas_up = {x da crista: px a mais de altura} (onda passando pelo dorso)."""
    cristas_up = cristas_up or {}
    B = JB
    H = JW - 19
    d = Desenho(JW, JH)
    o0, o1, o2, o3 = cauda
    ac = 1 if achata >= 2 else 0
    d.rect(cauda_dx[0], B - 6 + o0, 7, 3, JV, "corpo")
    d.rect(5 + cauda_dx[1], B - 8 + o1, 8 - cauda_dx[1], 6, JV, "corpo")
    d.rect(11, B - 10 + o2, 8, 9, JV, "corpo")
    d.rect(17, B - 12 + o3, 8, 11, JV, "corpo")
    d.rect(22, B - 13 + ac, H + 3 - 22, 13 - ac, JV, "corpo")
    d.apaga([(22, B - 13 + ac), (22, B - 1)])
    if lombo is not None:  # corcova de 1 px da onda correndo pelo dorso
        x0 = max(23, lombo)
        x1 = min(H, lombo + 9)
        if x1 > x0:
            d.rect(x0, B - 14, x1 - x0, 1, JV, "corpo")
        # e o vale logo atras dela (lado da cabeca): o dorso baixa 1 px
        vale = [(x, B - 13) for x in range(max(23, lombo + 11), min(H - 1, lombo + 17))]
        d.apaga(vale)
        vale_x = {x for x, _ in vale}
    else:
        vale_x = set()
    cristas = (6, 12, 18, 24, 30, 36, 42, 48)
    quebradas = (24, 36) if dano >= 4 else ()
    for cx in cristas:
        y0 = {6: B - 10 + o1, 12: B - 12 + o2, 18: B - 14 + o3}.get(cx, B - 15 + ac)
        if cx == 12 and dano >= 2:
            d.rect(cx, y0 + 1, 2, 1, JV, "corpo")
            continue
        up = cristas_up.get(cx, 0)
        baixo = 1 if cx + 1 in vale_x else 0  # crista no vale desce junto (sem buraco)
        d.rect(cx, y0 - up + baixo + (1 if achata >= 2 else 0), 3,
               2 + up - (1 if achata >= 2 else 0), JV, "corpo")
        if baixo:
            for x in range(cx, cx + 3):
                if x not in vale_x:
                    d.rect(x, B - 13, 1, 1, JV, "corpo")

        if cx not in quebradas and achata < 2:
            d.rect(cx + 1, y0 - 1 - up + baixo, 1, 1, JV, "corpo")
    if patas_salto:
        d.rect(16 + pt[0], B - 3 + pt[1], 7, 3, JV, "pata")
        d.rect(H - 1 + pf[0], B - 2 + pf[1], 7, 3, JV, "pata")
    else:
        # 3o valor opcional: largura da pata (6 aberta empurrando a agua, 4 recolhida voltando)
        wt = pt[2] if len(pt) > 2 else 6
        wf = pf[2] if len(pf) > 2 else 6
        d.rect(24 + pt[0] + (6 - wt) // 2, B - 2 + pt[1], wt, 4 - max(0, (6 - wt) // 2), JV, "pata")
        d.rect(H - 7 + pf[0] + (6 - wf) // 2, B - 2 + pf[1], wf, 4 - max(0, (6 - wf) // 2), JV, "pata")
    Bh = B - (min(3, k) if mordida else 0) - dy_cab
    a = achata
    d.rect(H, Bh - 15 - k + a, 10, 8 - a, JV, "cabeca")
    hb = max(1, 3 - a)  # a bossa do olho tambem amassa
    d.rect(H + 2 - (1 if a >= 2 else 0), Bh - 15 - k + a - hb, 6 + (2 if a >= 2 else 0), hb, JV, "cabeca")
    d.rect(H + 9, Bh - 12 - k, JW - H - 9, 4, JV, "cabeca")
    d.rect(JW - 5, Bh - 13 - k, 3, 1, JV, "cabeca")
    d.rect(H, Bh - 8 - k, 4, k + 2, JV, "cabeca")
    if j:
        d.rect(H, Bh - 7, 11, 6 + B - Bh, JV, "cabeca")
        d.rect(H + 11, Bh - 7 + j, JW - H - 11, 6 + B - Bh, JV, "cabeca")
    else:
        d.rect(H, Bh - 7, JW - H, 6 + B - Bh, JV, "cabeca")
    d.rect(23, B - 4, H + 1 - 23, 3, ch.BARRIGA, None, so=["corpo"])
    d.rect(H + 1, B - 4, 10, 2, ch.BARRIGA, None, so=["cabeca"])
    d.rect(H + 11, B - 4 + j, JW - H - 12, 2, ch.BARRIGA, None, so=["cabeca"])
    d.luz("corpo", JV_L, dx=0, dy=2)
    d.luz("cabeca", JV_L, dx=0, dy=2)
    i8 = 0
    if dor:
        i8 = int(round(fase / (2 * math.pi) * 16)) % 16
        grande = i8 % 8 < 4
        bx0, by0, bl = (H, B - 10, 7) if grande else (H + 1, B - 9, 6)
        d.rect(bx0, by0, bl, bl, ch.BOCHECHA, "bochecha")
        for cx, cy in ((bx0, by0), (bx0 + bl - 1, by0), (bx0, by0 + bl - 1), (bx0 + bl - 1, by0 + bl - 1)):
            d.rect(cx, cy, 1, 1, JV, "cabeca")
    d.contorno({"corpo": JV_ESC, "cabeca": JV_ESC, "pata": JV_ESC, "boca": ch.BOCA_ESC,
                "bochecha": ch.BOCHECHA_ESC},
               juntas=[("cabeca", "boca"), ("bochecha", "cabeca"), ("bochecha", "corpo")])
    cv = d.cv
    if k and not mordida:
        for x in range(H + 4, JW):
            for y in (Bh - 6, Bh - 5):
                if cv.px[y][x] == JV_L:
                    cv.px[y][x] = JV
    for x in range(24, H + 1, 3):
        for y in (B - 11, B - 12):
            if cv.px[y][x] == JV_L:
                cv.px[y][x] = ch.ESCAMA
    if dano >= 3:
        for y in range(JH):
            for x in range(JW if dano >= 4 else H):
                if cv.px[y][x] == JV_L:
                    cv.px[y][x] = JV
    ox, ey = H + 3, Bh - 15 - k + a
    _olho_jac(cv, ox, ey, olho, giro_olho)
    if dano >= 3 and olho in ("normal", "tonto", "fechado"):
        for x, y, c in ((ox - 1, ey, ch.OLHO_ROXO), (ox - 1, ey + 1, ch.OLHO_ROXO),
                        (ox + 2, ey, ch.OLHO_ROXO), (ox + 2, ey + 1, ch.OLHO_ROXO),
                        (ox - 1, ey + 2, ch.OLHO_ROXO), (ox + 2, ey + 2, ch.OLHO_ROXO),
                        (ox, ey + 2, ch.OLHO_ROXO_L), (ox + 1, ey + 2, ch.OLHO_ROXO_L)):
            if cv.px[y][x] is not None:
                cv.set(x, y, c)
    sem_dente = (H + 11,) if dano >= 2 else ()
    if dano >= 4:
        sem_dente += (H + 5, H + 17, H + 12)
    dentes_cima = tuple(x for x in (H + 5, H + 8, H + 11, H + 14, H + 17) if x not in sem_dente)
    dentes_baixo = tuple(x for x in (H + 6, H + 9, H + 12, H + 15) if x not in sem_dente)
    if k == 0 and j == 0:
        for x in range(H + 7 if dor else H + 4, JW - 1):
            cv.px[Bh - 8][x] = JV_ESC
        if not dor and not sem_dentes:
            for x in dentes_cima:
                cv.set(x, Bh - 7, ch.DENTE)
                cv.set(x, Bh - 6, ch.DENTE)
        if lingua:  # lingua para fora (nocaute), pendurada da linha da boca
            for t in range(lingua):
                cv.set(JW - 6, B - 7 + t, ch.BOCA)
                cv.set(JW - 5, B - 7 + t, ch.BOCA_ESC if t == lingua - 1 else ch.BOCA)
    else:
        _boca_aberta(cv, H, Bh, k, j, dentes_cima, dentes_baixo)
    if dor:
        bx0, by0 = (H, B - 10) if i8 % 8 < 4 else (H + 1, B - 9)
        cv.set(bx0 + 2, by0 + 2, ch.DENTE)
        for y in range(B - 15, B - 2):
            cv.set(H + 8, y, ch.CURATIVO)
            cv.set(H + 9, y, ch.CURATIVO_ESC)
        ch._laco(cv, H + 6, B - 18, ["cc..cc", "ccxxcc", "..cx.."],
                 {"c": ch.CURATIVO, "x": ch.CURATIVO_ESC}, ch.CURATIVO_CONT)
        for e in range(3):
            an = fase + e * 2.094
            ch._estrela(cv, H + 8 + int(round(9 * math.cos(an))), 4 + int(round(2 * math.sin(an))),
                        contorno=ch.CONT_ESTRELA)
    ch._marcas_dano(cv, dano, H, Bh, k - a, i8)
    return cv


def _estrelas_jac(cv, cx, cy, raio, angs, ry=None):
    ry = raio * 0.6 if ry is None else ry
    for an in angs:
        x = cx + int(round(raio * math.cos(an)))
        y = cy + int(round(ry * math.sin(an)))
        if 1 <= x < JW - 1 and 1 <= y < JH - 1:
            ch._estrela(cv, x, y, contorno=ch.CONT_ESTRELA)


def _barriga_rola(cv, frac):
    """Pinta de barriga (com as placas da barriga em e4a672) a fracao 'frac' de baixo do miolo
    verde de cada coluna: o jacare rolando mostra a barriga."""
    if frac <= 0:
        return
    verdes = (JV, JV_L, ch.ESCAMA)
    for x in range(cv.w):
        ys = [y for y in range(cv.h) if cv.px[y][x] in verdes + (ch.BARRIGA,)]
        if not ys:
            continue
        y0, y1 = min(ys), max(ys)
        lim = y1 - int(round((y1 - y0 + 1) * frac)) + 1
        for y in range(max(lim, y0), y1 + 1):
            if cv.px[y][x] in verdes or cv.px[y][x] == ch.BARRIGA:
                cv.px[y][x] = ch.CURATIVO if x % 4 == 0 else ch.BARRIGA


def _escala_v(cv, ym, sy):
    """Escala vertical (vizinho mais proximo) em volta da linha ym; sy < 0 vira de ponta-cabeca."""
    out = Canvas(cv.w, cv.h)
    if abs(sy) < 0.12:
        sy = 0.12 if sy >= 0 else -0.12
    for y in range(cv.h):
        src = ym + (y + 0.5 - ym) / sy
        sy_i = int(math.floor(src))
        if 0 <= sy_i < cv.h:
            for x in range(cv.w):
                out.px[y][x] = cv.px[sy_i][x]
    return out


NADO_FASE_CAB = 5.89   # fase da respiracao (cabeca 1 px acima) dentro do ciclo
NADO_PASSO_CRISTA = 1.5  # atraso da onda entre uma crista e a seguinte


def jac_quadro(q, dano):
    bloco, i = divmod(q, 16)
    f = 2 * math.pi * i / 16.0
    H = JW - 19
    if bloco == 0:  # nado: uma onda percorre o corpo do quadril ate a ponta da cauda
        # fase atrasada a cada segmento (quadril -> ponta) e amplitude crescendo para a ponta
        # (onda triangular arredondada: a ponta anda ~1 px por quadro, sem parar nos extremos)
        def onda(amp, atraso):
            g = f - atraso
            tri = (2.0 / math.pi) * math.asin(math.sin(g))
            return int(round(amp * (0.65 * tri + 0.35 * math.sin(g))))
        cauda = (onda(3.8, 3.0), onda(2.8, 2.2), onda(1.8, 1.4), onda(1.0, 0.7))
        # cristas do dorso: a mesma onda subindo pelo tronco (2 px, cada crista na sua fase)
        cristas_up = {}
        for n, cx in enumerate((6, 12, 18, 24, 30, 36, 42, 48)):
            v = math.sin(f + NADO_PASSO_CRISTA * (n - 3))
            cristas_up[cx] = 2 if v > 0.55 else (1 if v > -0.2 else 0)
        # patas remando em fase oposta: 4 posicoes (frente-baixo, tras-baixo, tras-alto,
        # frente-alto); a perna recolhida (voltando) sobe 1 px
        # (dente de serra suave: a pata anda 1 px por quadro, de +4 a -4 empurrando a agua e
        # de -4 a +4 voltando recolhida)
        def remada(n):
            n %= 16
            dx = 4 - n if n <= 8 else n - 12
            dy = (0, 0, 1, 1, 1, 1, 0, 0, 0, -1, -1, -1, -1, -1, -1, 0)[n]
            w = (6, 6, 6, 7, 7, 6, 6, 6, 5, 4, 4, 4, 4, 4, 5, 6)[n]
            return (dx, dy, w)
        pt = remada(i)
        pf = remada(i + 8)
        dy_cab = 1 if math.sin(f + NADO_FASE_CAB) > 0.0 else 0  # respiracao: cabeca sobe 1 px
        cv = jac_pose(dano, cauda=cauda, pt=pt, pf=pf, olho="fechado" if i == 10 else "normal",
                      dy_cab=dy_cab, cristas_up=cristas_up,
                      lombo=int(round(H - 4 - (H - 14) * i / 16.0)),
                      # a ponta da cauda faz uma elipse: quando para de subir, recolhe na horizontal
                      cauda_dx=(int(round(1.0 + 1.0 * math.cos(f - 3.0))),
                                int(round(0.5 + 0.6 * math.cos(f - 2.2)))))
        # marola na ponta da cauda: dois pingos que acompanham a batida
        tx = 1 + (i % 4) + int(round(1.0 + 1.0 * math.cos(f - 3.0)))
        ty = JB - 7 + cauda[0] - (1 if i % 2 else 2)
        for x, y, c in ((tx, ty, ch.PINGO_LUZ), (tx + 1, ty - 1 - (i % 3 == 0), ch.PINGO)):
            if 0 <= y < JH and _vazio(cv, x, y) and _vazio(cv, x, y + 1):
                cv.set(x, y, c)
        if dano >= 4:
            ch._suor(cv, H, i)
        return cv
    if bloco == 1:  # salto: uma pose por fase do arco (0 = saindo da agua, 15 = caindo)
        t = i / 15.0
        K = (5, 5, 4, 4, 4, 3, 3, 3, 3, 4, 4, 5, 5, 6, 6, 6)
        cauda = (int(round(1.5 * math.sin(f * 1.5))), int(round(math.sin(f * 1.5 - 1.0))), 0, 0)
        pt = (-1 if t < 0.4 else (0 if t < 0.7 else 1), 0 if t < 0.5 else -1)
        pf = (1 if t > 0.6 else (0 if t > 0.3 else -1), -1 if t < 0.3 else 0)
        cv = jac_pose(dano, cauda=cauda, pt=pt, pf=pf, patas_salto=True, k=K[i])
        B = JB
        for n, (px0, py0) in enumerate(((3, B - 2), (14, B), (28, B + 1), (40, B + 1), (50, B))):
            if 5 <= i <= 10 and n % 2:  # perto do apice pinga menos
                continue
            y = py0 + (i + n * 3) % 6 - (2 if i > 10 else 0)
            if 0 <= y < JH - 1 and cv.px[y][px0] is None and cv.px[y + 1][px0] is None:
                cv.set(px0, y, ch.PINGO_LUZ)
                cv.set(px0, y + 1, ch.PINGO)
        cv = ch._inclina(cv, -0.125 + 0.22 * t, JW // 2)
        if dano >= 4:
            ch._suor(cv, H, i)
        return cv
    if bloco == 2:  # mordida em 16 passos
        cv = jac_pose(dano, k=i // 2, j=i % 2, mordida=True)
        if dano >= 4:
            ch._suor(cv, H, i)
        return cv
    if bloco == 3:  # dor de dente
        cv = jac_pose(dano, dor=True, fase=f)
        if dano >= 4:
            ch._suor(cv, H, i)
        return cv
    if bloco == 4:  # pisao (tocado 1 vez)
        A = (3, 3, 3, 2, 2, 2, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0)
        if i < 5:
            olho, g = "x", 0
        elif i < 11:
            olho, g = "tonto", i
        else:
            olho, g = ("fechado" if i in (11, 13) else "normal"), 0
        pt = ((-2, 0) if i < 4 else (-1, 0) if i < 8 else (0, 0))
        pf = ((2, 0) if i < 4 else (1, 0) if i < 8 else (0, 0))
        cauda = ((0, 1, 1, 0, -1, -1, 0, 1, 1, 0, 0, -1, -1, 0, 0, 0)[i], 0, 0, 0)
        cv = jac_pose(dano, cauda=cauda, pt=pt, pf=pf, achata=A[i], olho=olho, giro_olho=g)
        top = JB - 17 + A[i]
        if i < 6:  # estrelas estourando em volta da cabeca
            _estrelas_jac(cv, H + 5, top - 2, 6 + i * 1.5,
                          [math.radians(a + i * 9) for a in (195, 245, 295, 345)], ry=1.2 + i * 0.7)
        elif i < 11:  # duas estrelinhas girando, cada vez mais fechadas
            an = f * 1.5
            _estrelas_jac(cv, H + 5, top - 3, 10 - (i - 6), [an, an + math.pi], ry=1.5)
        if i >= 7:  # bolhas subindo da boca (afundando)
            s = i - 7
            _bolha(cv, JW - 4, JB - 10 - s * 2, grande=True)
            if s >= 2:
                _bolha(cv, JW - 8 + (s % 2), JB - 9 - (s - 2) * 2)
        dy = (1, 2, 2, 2, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0)[i]
        cv = _desloca(cv, 0, dy) if dy else cv
        if dano >= 4 and i >= 9:
            ch._suor(cv, H, i)
        return cv
    # derrota: achata, vira de barriga e boia com as patas tremendo
    if i <= 2:
        cv = jac_pose(dano, achata=(3, 3, 2)[i], olho="x", pt=(-2, 0), pf=(2, 0),
                      cauda=(1 - i, 0, 0, 0))
        _estrelas_jac(cv, H + 5, JB - 15, 4 + i * 2, [math.radians(a) for a in (200, 270, 340)],
                      ry=1.5 + i)
        return cv
    if i <= 9:
        # rolando em volta do comprimento: a barriga clara vai tomando o corpo de baixo para
        # cima (3..5), vira (6..8) e recua ate so a faixa de barriga em cima (9)
        sy = (1.0, 0.9, 0.8, -0.8, -0.9, -1.0, -1.0)[i - 3]
        frac = (0.35, 0.65, 1.0, 1.0, 0.65, 0.35, 0.0)[i - 3]
        cv = jac_pose(dano, achata=2, olho="x", pt=((i % 3) - 1, 0), pf=(1 - (i % 3), 0),
                      cauda=((-1, 0, 1)[i % 3], 0, 0, 0), lingua=1 if i >= 6 else 0, sem_dentes=True)
        _barriga_rola(cv, frac)
        cv = _escala_v(cv, 19.5, sy)
        contorna(cv, JV_ESC, modo="dentro")
        if i >= 7:
            _bolha(cv, 60 + (i % 2), 9 - (i - 7) * 2, grande=(i % 2 == 0))
        return cv
    s = i - 10
    tre = ((0, -1), (-1, 0), (1, -1), (0, 0), (-1, -1), (1, 0))[s]
    cv = jac_pose(dano, achata=1, olho="x", pt=(tre[0], tre[1]), pf=(-tre[0], -1 - tre[1]),
                  cauda=((0, 1, 0, -1, 0, 1)[s], 0, 0, 0), lingua=2 + (s % 2), sem_dentes=True)
    cv = _escala_v(cv, 19.5, -1.0)
    contorna(cv, JV_ESC, modo="dentro")
    for n in range(3):  # bolhas saindo do corpo, cada uma numa altura
        y = 12 - ((s * 2 + n * 4) % 12)
        x = (20, 38, 58)[n] + ((s + n) % 2)
        if y >= 1:
            _bolha(cv, x, y, grande=(n == 1))
    if s % 2:
        cv = _desloca(cv, 0, 1)
    return cv


JAC_QUADROS = 96


def tira_jacare():
    linhas = []
    for dano in range(ch.JG_ESTAGIOS):
        linhas.append([jac_quadro(q, dano) for q in range(JAC_QUADROS)])
    return linhas


# =====================================================================================
# gaviao chefe (48x48)
# =====================================================================================
GL = ch.G_LADO
G_CONT_VELHO = ch.G_CONT        # 181425: contorno antigo (vira miolo escuro)
G_PATA_CONT = ch.G_PATA_CONT


def _contorno_ave(cv):
    """Borda de fora do desenho (vizinho vazio em cruz) em 3e2731: o 181425 antigo do contorno e
    o be4a2f da borda das patas viram o contorno das aves menores; 181425 fica so no miolo."""
    mud = []
    for y in range(cv.h):
        for x in range(cv.w):
            c = cv.px[y][x]
            if c is None:
                continue
            if c == G_CONT_VELHO or (c == G_PATA_CONT and cv.part[y][x] == "pata"):
                if any(_vazio(cv, x + dx, y + dy) for dx, dy in V4):
                    mud.append((x, y))
    for x, y in mud:
        cv.px[y][x] = C_BICHO
    return cv


def _patas_post(cv, pernas, garras_cor=None):
    """Desenha pernas depois da pose (pontos {(x, y): cor}) com contorno 3e2731 so no vazio."""
    ch._remendo(cv, pernas, C_BICHO, por_cima=False)


def _perna(pts, x_quadril, y_quadril, x_pe, y_pe, dedos_frente=2):
    """Canela de 2 px do quadril ate o tornozelo e garra: dedos para a frente e 1 para tras."""
    n = max(1, y_pe - y_quadril)
    for s in range(n + 1):
        x = int(round(x_quadril + (x_pe - x_quadril) * s / n))
        y = y_quadril + s
        pts[(x, y)] = ch.G_PATA
        pts[(x + 1, y)] = ch.G_PATA
    for t in range(dedos_frente):
        pts[(x_pe + 2 + t, y_pe)] = ch.G_PATA
    pts[(x_pe - 1, y_pe)] = ch.G_PATA


def _na_borda(cv):
    return any(cv.px[y][x] is not None for y in range(cv.h) for x in (0, cv.w - 1)) or         any(cv.px[y][x] is not None for x in range(cv.w) for y in (0, cv.h - 1))


def _fundo_corpo(cv, x):
    ys = [y for y in range(cv.h) if cv.px[y][x] is not None]
    return max(ys) if ys else None


# --- poses
ANG_VOO = (72, 64, 50, 32, 12, -8, -24, -32, -28, -16, -2, 14, 30, 46, 58, 68)
K_VOO = (1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 0.96, 0.9, 0.86, 0.86, 0.88, 0.9, 0.93, 0.96, 0.98)
DY_VOO = (0, 0, -1, -1, -1, -1, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0)


def g_voo(i, nivel):
    return ch._gaviao_pose(nivel, ANG_VOO[i], dy=DY_VOO[i], k_asa=K_VOO[i],
                           ang_longe=ANG_VOO[(i - 1) % 16] + 8)


ANG_GRITO = (74, 62, 70, 57, 67, 54, 64, 51, 61, 55, 68, 59, 72, 63, 76, 66)


def g_grito(i, nivel):
    return ch._gaviao_pose(nivel, ANG_GRITO[i], dy=(0, 0, -1, -1)[(i // 4) % 4],
                           dx=(0, 1, 0, -1)[(i // 2) % 4], grito=True, cabeca=(35, 18 - (i % 2)))


MERG_ASA = (64, 52, 40, 29, 20, 13, 8, 5, 3, 5, 7, 9, 8, 6, 4, 2)
MERG_ROT = (18, 22, 26, 30, 34, 38, 41, 43, 44, 45, 46, 46, 45, 44, 44, 45)


def g_mergulho(i, nivel):
    t = min(i, 7) / 7.0
    treme = (0, 1, 1, 0, 0, 1, 1, 0)[i - 8] if i >= 8 else 0
    cv = ch._gaviao_pose(nivel, MERG_ASA[i], k_asa=1.0 - 0.2 * t, k_longe=0.85 - 0.13 * t,
                         patas="nenhuma", rot=MERG_ROT[i], giro=(-2, -2 + treme))
    if i >= 8:  # linhas de vento passando para tras (para cima e para a esquerda)
        s = i - 8
        for n, (x0, y0) in enumerate(((10, 6), (4, 14), (16, 2))):
            off = (s * 2 + n * 5) % 10
            for t2 in range(4 - (n % 2)):
                x, y = x0 - off + t2, y0 - off + t2
                if cv.inside(x, y) and all(_vazio(cv, x + dx, y + dy) for dx, dy in V4 + ((0, 0),)):
                    cv.px[y][x] = POEIRA_L if t2 else POEIRA
    return cv


# batida curta de pairar: 16 angulos diferentes (desce rapido 0..6, sobe devagar 7..15)
RASP_ANG = (60, 51, 41, 31, 22, 15, 10, 8, 12, 18, 25, 32, 39, 46, 52, 57)
RASP_K = (1.0, 1.0, 1.0, 0.98, 0.96, 0.94, 0.92, 0.9, 0.88, 0.88, 0.9, 0.92, 0.94, 0.96, 0.98, 1.0)
RASP_DY = (0, 0, -1, -1, -1, -1, -1, -1, 0, 0, 0, 0, 0, 0, 0, 0)  # o corpo sobe 1 px na descida da asa
# passada de uma garra em 16 passos (dx da garra em relacao ao quadril, quanto ela sobe do chao):
# 0..8 encostada riscando para tras (estica -> raspa), 9..15 recolhe no ar e volta para a frente
RASP_PASSO = ((4, 0), (3, 0), (2, 0), (1, 0), (0, 0), (-1, 0), (-2, 0), (-3, 0), (-4, 0),
              (-4, -1), (-3, -2), (-1, -3), (1, -3), (2, -2), (3, -1), (4, -1))


def g_raspar(i, nivel):
    """Pairando baixo, batida curta de asa, as duas garras riscando o chao em passadas
    alternadas (a de tras meio ciclo atrasada): estica, raspa para tras, recolhe e troca. Faisca
    e poeira so atras da garra que esta raspando; a cabeca acompanha olhando para as garras."""
    olha = 4 <= i <= 9
    cv = ch._gaviao_pose(nivel, RASP_ANG[i], dy=-5 + RASP_DY[i], k_asa=RASP_K[i], patas="nenhuma",
                         rot=-5, k_longe=0.8, ang_longe=RASP_ANG[(i - 2) % 16] + 6,
                         cabeca=(35 + (1 if olha else 0), 18 + (1 if olha else 0) - (1 if i in (13, 14) else 0)))
    y_pe = ch.G_PIVO[1] + 8  # 37: a mesma linha das garras da investida (centro em chao - 9)
    pts = {}
    pernas = ((25, i % 16), (30, (i + 8) % 16))
    # a perna de longe (quadril 25) vem primeiro e num laranja mais fundo: quando as duas se
    # cruzam, a de perto passa por cima e as duas continuam se lendo separadas
    for hx, n in pernas:
        dxp, up = RASP_PASSO[n]
        top = _fundo_corpo(cv, hx) or 32
        perna = {}
        _perna(perna, hx, top - 1, hx + dxp, y_pe + up, dedos_frente=2 if up == 0 else 1)
        if hx == 25:
            perna = {k: LARANJA for k in perna}
        if up == 0 and n <= 3:  # garra cravando: o dedo de tras afunda (ponta mais escura)
            perna[(hx + dxp - 1, y_pe)] = ch.G_PATA_CONT
        pts.update(perna)
    _patas_post(cv, pts)
    # faisca e poeira atras da garra que esta riscando para tras (a forma muda a cada passo)
    for hx, n in pernas:
        dxp, up = RASP_PASSO[n]
        if up != 0 or n == 0:
            continue
        fx = hx + dxp - 2
        s = n % 4
        faisca = (((fx - 1, y_pe - 2, AMARELO), (fx - 2, y_pe - 3, BRANCO)),
                  ((fx - 2, y_pe - 2, AMARELO), (fx - 3, y_pe - 4, BRANCO), (fx - 1, y_pe - 3, AMARELO)),
                  ((fx - 3, y_pe - 2, AMARELO), (fx - 4, y_pe - 3, AMARELO), (fx - 2, y_pe - 4, BRANCO)),
                  ((fx - 2, y_pe - 3, OURO), (fx - 4, y_pe - 2, AMARELO)))[s]
        rastro = min(n, 5)  # o risco de poeira cresce enquanto a garra raspa
        poeira = [(fx - t, y_pe, POEIRA if t % 2 else POEIRA_L) for t in range(1, rastro + 1)]
        if n >= 4:
            poeira.append((fx - rastro, y_pe - 1, POEIRA_L))
        for x, y, c in list(faisca) + poeira:
            if cv.inside(x, y) and _vazio(cv, x, y):
                cv.px[y][x] = c
    return cv


FURIA_ANG = (84, 91, 79, 88, 76, 93, 81, 86, 74, 90, 83, 78, 89, 80, 94, 85)
FURIA_NIVEL = (0, 1, 2, 3, 3, 2, 1, 2, 3, 3, 3, 2, 1, 0, 1, 2)
_F1 = {hexc("ead4aa"): VERM_L, hexc("e8b796"): VERM_L, hexc("e4a672"): VERM_L}
_F2 = {**_F1, hexc("b86f50"): hexc("be4a2f"), hexc("c28569"): hexc("be4a2f")}
_F3 = {**_F2, hexc("e4a672"): VERM, hexc("733e39"): VERM_S, hexc("be4a2f"): VERM}
FURIA_MAPAS = ({}, _F1, _F2, _F3)
CLARAO = {hexc("b86f50"): AMARELO, hexc("c28569"): AMARELO, hexc("e4a672"): BRANCO,
          hexc("e8b796"): BRANCO, hexc("ead4aa"): BRANCO, hexc("733e39"): OURO,
          hexc("be4a2f"): OURO, hexc("fee761"): BRANCO, hexc("feae34"): BRANCO}


def g_furia(i, nivel):
    """Asas no alto tremendo, bico aberto, penas erissadas na nuca e nas costas (a fileira de
    espinhos alterna) e a paleta pulsando para o vermelho (desenhada, nao tingida)."""
    cv = ch._gaviao_pose(nivel, FURIA_ANG[i], dy=(0, -1, 0, 1)[i % 4], dx=(0, 1, -1, 1, 0, -1, 1, -1)[i % 8],
                         grito=True, cabeca=(35, 18 - (i % 2)))
    # espinhos de pena de 1x2 / 1x3 saindo do topo da silhueta (cabeca e costas)
    alterna = i % 2
    for n, x in enumerate(range(14 + alterna, 36, 3)):
        top = next((y for y in range(cv.h) if cv.px[y][x] is not None), None)
        if top is None or top < 4:
            continue
        h = 2 + ((n + i) % 2)
        for t in range(1, h + 1):
            if _vazio(cv, x, top - t):
                cv.px[top - t][x] = ch.G_CORPO if t < h else C_BICHO
                cv.part[top - t][x] = "corpo"
    cv = _troca(cv, FURIA_MAPAS[FURIA_NIVEL[i]])
    return cv


# chave dourada pendurada (mapa de cor; contorno 3e2731 posto em volta)
CHAVE = [".YY.",
         "YRrY",
         "YrrY",
         ".YY.",
         "..Y.",
         "..Y.",
         ".YY.",
         "..Y.",
         ".YY."]
CHAVE_COR = {"Y": OURO, "R": VERM_L, "r": VERM}
FUGA_BICO = (0, 0, 1, 1, 0, 1, 1, 0, 0, 0, 1, 0, 1, 1, 0, 0)


def g_fuga(i, nivel):
    """Voo subindo (bico para cima) com a chave dourada nas garras, balancando; ri de bico aberto."""
    a = ANG_VOO[(i + 2) % 16] + 4
    cv = ch._gaviao_pose(nivel, a, dy=-5 + DY_VOO[i], k_asa=K_VOO[(i + 2) % 16], patas="nenhuma",
                         rot=-10, bico_aberto=bool(FUGA_BICO[i]), ang_longe=ANG_VOO[(i + 1) % 16] + 12)
    bal = int(round(1.4 * math.sin(2 * math.pi * i / 16.0)))
    pts = {}
    hx = 25
    top = _fundo_corpo(cv, hx) or 33
    kx = hx + bal  # coluna da argola
    _perna(pts, hx, top - 1, kx, top + 2, dedos_frente=1)
    yk = top + 3
    for r, linha in enumerate(CHAVE):
        for c, chv in enumerate(linha):
            if chv in CHAVE_COR:
                pts[(kx - 1 + c, yk + r)] = CHAVE_COR[chv]
    pts[(kx - 1, yk)] = AMARELO  # brilho no alto da argola
    if i % 8 in (2, 3):  # rubi cintilando
        pts[(kx + 1, yk + 1)] = BRANCO
    _patas_post(cv, pts)
    return cv


FALA_ANG = (50, 46, 40, 33, 26, 20, 16, 14, 17, 22, 29, 36, 42, 47, 51, 53)
FALA_BICO = (0, 1, 1, 0, 1, 0, 0, 1, 1, 1, 0, 1, 0, 1, 1, 0)


def g_fala(i, nivel):
    return ch._gaviao_pose(nivel, FALA_ANG[i], dy=(0, 0, 1, 1, 1, 0, 0, -1)[i % 8], k_asa=0.92,
                           ang_longe=FALA_ANG[(i - 2) % 16] + 6, bico_aberto=bool(FALA_BICO[i]),
                           cabeca=(35 + (1 if FALA_BICO[i] else 0), 18 - (i // 4) % 2))


def g_derrota(i, nivel):
    """Rodopio: o corpo gira uma volta inteira em 16 quadros, asas moles, olhos em X, bico aberto
    e penas soltas se afastando."""
    # desenhado num quadro maior (64x64, sem cortar nada no giro) e recortado em 48x48 com o
    # desenho centrado: o rodopio nunca perde a cauda nem a cabeca na borda
    lado0 = ch.G_LADO
    ch.G_LADO = 64
    try:
        big = ch._gaviao_pose(nivel, 8 + 6 * math.sin(2 * math.pi * i / 16.0), k_asa=0.8,
                              k_longe=0.7, patas="recolhidas", rot=i * 22.5, giro=(8, 6),
                              tonto=True, bico_aberto=True)
    finally:
        ch.G_LADO = lado0
    xs = [x for y in range(big.h) for x in range(big.w) if big.px[y][x] is not None]
    ys = [y for y in range(big.h) for x in range(big.w) if big.px[y][x] is not None]
    assert max(xs) - min(xs) < GL and max(ys) - min(ys) < GL, "rodopio maior que o quadro"
    ox = max(0, min(big.w - GL, (min(xs) + max(xs) + 1) // 2 - GL // 2))
    oy = max(0, min(big.h - GL, (min(ys) + max(ys) + 1) // 2 - GL // 2))
    cv = Canvas(GL, GL)
    for y in range(GL):
        for x in range(GL):
            cv.px[y][x] = big.px[y + oy][x + ox]
            cv.part[y][x] = big.part[y + oy][x + ox]
    for n in range(4):  # penas: 3 px marrons com a ponta clara, se afastando do centro
        an = n * math.pi / 2 + i * 0.25
        r = 12 + (i * 1.2 + n * 3) % 10
        x = int(round(24 + r * math.cos(an)))
        y = int(round(24 + r * math.sin(an)))
        pts = {(x, y): ch.G_CORPO, (x + 1, y): ch.G_CORPO, (x + 2, y): ch.G_LUZ} if n % 2 == 0 else \
            {(x, y): ch.G_CORPO, (x, y + 1): ch.G_CORPO, (x, y + 2): ch.G_LUZ}
        if all(cv.inside(px, py) and cv.inside(px + 1, py + 1) and cv.inside(px - 1, py - 1)
               for px, py in pts) and all(_vazio(cv, px, py) for px, py in pts):
            ch._remendo(cv, pts, C_BICHO, por_cima=False)
    return cv


G_BLOCOS = ("voo", "grito", "mergulho", "investida", "atordoado", "raspar", "furia", "fuga",
            "fala", "derrota", "grito_clarao", "voo_furia")
G_QUADROS = 16 * len(G_BLOCOS)


def tira_gaviao():
    linhas = []
    for nivel in range(ch.G_NIVEIS):
        base = {}
        for i in range(16):
            base[("voo", i)] = g_voo(i, nivel)
            base[("grito", i)] = g_grito(i, nivel)
            base[("mergulho", i)] = g_mergulho(i, nivel)
            base[("investida", i)] = ch._gaviao_investida(i, nivel)
            base[("atordoado", i)] = ch._gaviao_atordoado(i * 2 * math.pi / 16.0, nivel, i)
            base[("raspar", i)] = g_raspar(i, nivel)
            base[("furia", i)] = g_furia(i, nivel)
            base[("fuga", i)] = g_fuga(i, nivel)
            base[("fala", i)] = g_fala(i, nivel)
            base[("derrota", i)] = g_derrota(i, nivel)
        quadros = []
        for b in G_BLOCOS:
            for i in range(16):
                if b == "grito_clarao":
                    cv = _troca(base[("grito", i)], CLARAO)
                elif b == "voo_furia":
                    cv = _troca(base[("voo", i)], _F2)
                else:
                    cv = base[(b, i)]
                quadros.append(_contorno_ave(cv))
        linhas.append(quadros)
    return linhas


# =====================================================================================
# portoes das arenas (16x48)
# =====================================================================================
PW, PH = ob_portoes.PORTAO_W, ob_portoes.PORTAO_H
ALTURAS = ob_portoes.PORTAO_ALTURAS


def _corta(cheio, h, de_baixo):
    cv = Canvas(PW, PH)
    for y in range(PH):
        sy = y - (PH - h) if de_baixo else y + (PH - h)
        if 0 <= sy < PH:
            for x in range(PW):
                cv.px[y][x] = cheio.px[sy][x]
    return cv


def _borda_troca(cv, de, para):
    mud = [(x, y) for y in range(cv.h) for x in range(cv.w)
           if cv.px[y][x] == de and any(_vazio(cv, x + dx, y + dy) for dx, dy in V4)]
    for x, y in mud:
        cv.px[y][x] = para


def _fazenda_cheio(inclina=(0, 0)):
    """Barranco de objetos.py com os dois juncos inclinados (deslocamento da ponta)."""
    cv = ob_portoes.portao_fazenda_cheio()
    # tira os juncos originais (linhas 0..3 nas colunas 6 e 11) e redesenha inclinados
    for x in (6, 11):
        for y in range(0, 4):
            if cv.px[y][x] in (ob_cores.E_VERDE_L, ob_cores.E_GRAMA_ESC):
                cv.px[y][x] = None
    for (x, h), lean in zip(((6, 4), (11, 3)), inclina):
        for t in range(h + 1):  # t = 0 base (linha 3) .. h ponta
            y = 3 - t
            dx = int(round(lean * t / h)) if h else 0
            cv.px[y][x + dx] = ob_cores.E_GRAMA_ESC if t == h else ob_cores.E_VERDE_L
    return cv


def portao_fazenda(q):
    # quadros cheios do fim: os juncos balancam depois do baque e assentam no 15
    inclina = {9: (1, 0), 10: (-1, -1), 11: (-1, 0), 12: (1, 1), 13: (1, 0), 14: (-1, 0), 15: (0, 0)}
    cheio = _fazenda_cheio(inclina.get(q, (0, 0)))
    cv = _corta(cheio, ALTURAS[q], True)
    if q in (10, 12):  # torrao de terra soltando pela lateral
        y = 14 if q == 10 else 24
        for x in (0, 15):
            if cv.px[y][x] is None:
                cv.px[y][x] = ob_cores.E_TERRA_S if x == 0 else ob_cores.E_CONT
    _borda_troca(cv, ob_cores.E_GRAMA_ESC, C_FOLHA)
    # laterais da tampa de grama (abaixo das 2 linhas de cima) no contorno da terra: o barranco
    # le como um bloco so de terra com a grama por cima
    for y in range(2, PH):
        for x in (1, 14):
            if cv.px[y][x] == C_FOLHA and cv.px[y - 2][x] is not None:
                cv.px[y][x] = ob_cores.E_CONT
    return cv


def portao_torre(q):
    cheio = ob_portoes.portao_torre_cheio()
    cv = _corta(cheio, ALTURAS[q], False)
    _borda_troca(cv, ob_cores.E_FERRO_ESC, C_PEDRA)
    # brilho descendo pelas barras depois do baque e faiscas no chao (linha vazia de baixo)
    brilho = {10: 3, 11: 10, 12: 17, 13: 24, 14: 31}
    if q in brilho:
        for x0 in (1, 6, 11):
            y = brilho[q] + (x0 // 5)
            if cv.px[y][x0 + 1] == ob_cores.E_PEDRA_L:
                cv.px[y][x0 + 1] = BRANCO
                if cv.px[y + 1][x0 + 1] == ob_cores.E_PEDRA_L:
                    cv.px[y + 1][x0 + 1] = BRANCO
    faiscas = {10: ((0, 47, AMARELO), (5, 47, BRANCO), (10, 47, AMARELO), (15, 47, BRANCO)),
               12: ((0, 46, AMARELO), (15, 46, AMARELO)),
               14: ((5, 47, POEIRA), (10, 47, POEIRA))}
    for x, y, c in faiscas.get(q, ()):
        if cv.px[y][x] is None:
            cv.px[y][x] = c
    return cv


# =====================================================================================
# conferencia e saida
# =====================================================================================
PAL = {tuple(c) for c in ENDESGA32}


def _assinatura(cv):
    return tuple(tuple(c for c in row) for row in cv.px)


def _forma_sem_desloc(cv):
    pts = [(x, y, cv.px[y][x]) for y in range(cv.h) for x in range(cv.w) if cv.px[y][x] is not None]
    if not pts:
        return ()
    x0 = min(p[0] for p in pts)
    y0 = min(p[1] for p in pts)
    return tuple(sorted((x - x0, y - y0, c) for x, y, c in pts))


def confere(nome, linhas, blocos=None):
    """Imprime, por bloco de 16 e por linha, quantos desenhos distintos ha (e sem deslocamento)
    e confere paleta/alfa. Devolve a lista de problemas."""
    probs = []
    for li, quadros in enumerate(linhas):
        for cv in quadros:
            for row in cv.px:
                for c in row:
                    if c is not None and (c[3] != 255 or tuple(c[:3]) not in PAL):
                        probs.append("%s linha %d: cor fora da paleta %s" % (nome, li, (c,)))
                        break
        for b in range(0, len(quadros), 16):
            bl = quadros[b:b + 16]
            d1 = len({_assinatura(c) for c in bl})
            d2 = len({_forma_sem_desloc(c) for c in bl})
            rot = blocos[b // 16] if blocos else str(b)
            if li in (0, len(linhas) - 1):
                print("  %-15s linha %d bloco %3d-%3d %-14s %2d distintos, %2d sem deslocamento"
                      % (nome, li, b, b + 15, rot, d1, d2))
            if d1 < 16 or d2 < 15:
                probs.append("%s linha %d bloco %d (%s): %d distintos / %d sem deslocamento"
                             % (nome, li, b, rot, d1, d2))
    return probs[:40]


def _png(linhas, path):
    fw, fh = linhas[0][0].w, linhas[0][0].h
    im = Image.new("RGBA", (fw * len(linhas[0]), fh * len(linhas)), (0, 0, 0, 0))
    pix = im.load()
    for li, quadros in enumerate(linhas):
        for qi, cv in enumerate(quadros):
            for y in range(fh):
                for x in range(fw):
                    c = cv.px[y][x]
                    if c is not None:
                        pix[qi * fw + x, li * fh + y] = (c[0], c[1], c[2], 255)
    im.save(path)
    return im


def _previa(blocos, path, escala=3):
    """blocos = [(rotulo, [Canvas...])]: uma fileira por bloco sobre fundo azul do ceu."""
    pad = 2
    W = max(len(qs) * (qs[0].w + pad) for _, qs in blocos) + pad
    H = sum(qs[0].h + pad for _, qs in blocos) + pad
    im = Image.new("RGBA", (W, H), (90, 110, 140, 255))
    y = pad
    for _, qs in blocos:
        x = pad
        for cv in qs:
            t = Image.new("RGBA", (cv.w, cv.h), (0, 0, 0, 0))
            p = t.load()
            for yy in range(cv.h):
                for xx in range(cv.w):
                    c = cv.px[yy][xx]
                    if c is not None:
                        p[xx, yy] = (c[0], c[1], c[2], 255)
            im.alpha_composite(t, (x, y))
            x += cv.w + pad
        y += qs[0].h + pad
    im = im.resize((W * escala, H * escala), Image.NEAREST)
    im.save(path)


def main():
    salvar = "--salvar" in sys.argv
    print("jacare gigante...")
    jac = tira_jacare()
    print("gaviao chefe...")
    gav = tira_gaviao()
    print("portoes...")
    pf = [[portao_fazenda(q) for q in range(16)]]
    pt = [[portao_torre(q) for q in range(16)]]
    probs = []
    probs += confere("chefe_jacare", jac, ("nado", "salto", "mordida", "dor", "pisao", "derrota"))
    probs += confere("chefe_gaviao", gav, G_BLOCOS)
    probs += confere("portao_fazenda", pf)
    probs += confere("portao_torre", pt)
    # previas
    jb = ("nado", "salto", "mordida", "dor", "pisao", "derrota")
    blocos = []
    for li in (0, 4):
        for b, nome in enumerate(jb):
            blocos.append(("jac %s %d" % (nome, li), jac[li][b * 16:(b + 1) * 16]))
    _previa(blocos, os.path.join(OUT, "revisao_05_jacare.png"), 2)
    blocos = []
    for li in (0, 4):
        for b, nome in enumerate(G_BLOCOS):
            blocos.append(("gav %s %d" % (nome, li), gav[li][b * 16:(b + 1) * 16]))
    _previa(blocos, os.path.join(OUT, "revisao_05_gaviao.png"), 2)
    _previa([("pf", pf[0]), ("pt", pt[0])], os.path.join(OUT, "revisao_05_portoes.png"), 4)
    # folha unica de resumo (linha 0 de tudo)
    resumo = [("j", jac[0][b * 16:(b + 1) * 16]) for b in range(6)]
    resumo += [("g", gav[0][b * 16:(b + 1) * 16]) for b in range(len(G_BLOCOS))]
    _previa(resumo, os.path.join(OUT, "revisao_05.png"), 2)
    # GIFs (fundo azul-acinzentado, 3x)
    bg = (90, 110, 140)
    for b, nome in enumerate(jb):
        save_gif(os.path.join(OUT, "revisao_05_jacare_%s.gif" % nome), jac[0][b * 16:(b + 1) * 16],
                 delay_cs=8, scale=3, bg=bg)
    save_gif(os.path.join(OUT, "revisao_05_jacare_derrota_final.gif"), jac[4][80:96], delay_cs=10,
             scale=3, bg=bg)
    for b, nome in enumerate(G_BLOCOS):
        save_gif(os.path.join(OUT, "revisao_05_gaviao_%s.gif" % nome), gav[0][b * 16:(b + 1) * 16],
                 delay_cs=6, scale=3, bg=bg)
    save_gif(os.path.join(OUT, "revisao_05_portoes.gif"),
             [_lado(a, b) for a, b in zip(pf[0], pt[0])], delay_cs=8, scale=4, bg=bg)
    if probs:
        print("PROBLEMAS:")
        for p in probs:
            print("  -", p)
    else:
        print("conferencia: tudo com 16 desenhos distintos por bloco e na paleta")
    if salvar:
        _png(jac, os.path.join(ARTE, "chefe_jacare.png"))
        _png(gav, os.path.join(ARTE, "chefe_gaviao.png"))
        _png(pf, os.path.join(ARTE, "portao_fazenda.png"))
        _png(pt, os.path.join(ARTE, "portao_torre.png"))
        print("salvo: chefe_jacare, chefe_gaviao, portao_fazenda, portao_torre")
    print("ok")


def _lado(a, b):
    cv = Canvas(a.w + b.w + 4, max(a.h, b.h))
    cv.blit(a, 0, 0)
    cv.blit(b, a.w + 4, 0)
    return cv


if __name__ == "__main__":
    main()
