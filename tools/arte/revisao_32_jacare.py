"""Revisao de arte, lote 32: jacare gigante redesenhado (boca longa, mordida presa no tronco).

Regrava assets/sprites/arte/chefe_jacare.png INTEIRO (nao copia nada dos lotes 5 e 14, que
ficam so como historico: NAO rode revisao_05_chefes.py / revisao_14_jacare.py com --salvar
depois deste, eles gravariam a tira antiga por cima).

Quadro de 88x36 (era 72x32): focinho comprido de jacare de verdade (cranio de 12 px + focinho de
16 px, afinando ate a ponta, com a narina em calombo e o 4o dente de baixo aparecendo por fora
da boca fechada) e 4 linhas livres em cima e embaixo para nada sair do quadro (salto inclinado,
estrelas, cauda batendo). Barriga na linha 30 (PIVO = (44, 30) em scripts/chefes/jacare_chefe.gd) em
TODOS os quadros do corpo parado: nado, mordida, preso e desmaiado nao sobem nem descem o corpo.
O desenho vai da coluna 2 a 85 (2 px de folga dos lados para o recuo do dano).

112 quadros por linha, 16 por estado (QUADROS em scripts/chefes/jacare_chefe.gd):
    0..15 nado      uma onda corre pela cauda (amplitude crescendo ate a ponta), cristas
                    subindo e descendo cada uma na sua fase, patas remando em fase oposta,
                    cabeca respirando 1 px, pisca 1 vez; marola na ponta da cauda
   16..31 salto     uma pose por fase do arco: 16 = saindo da agua (focinho para cima) .. 31 =
                    caindo (focinho para baixo); boca aberta, patas esticadas, pingos caindo
   32..47 mordida   o aviso do bote: a boca abre em 16 passos (32 = fechada, tambem usado no
                    estalo da mordida que acerta o pato; 47 = escancarada, igual ao preso)
   48..63 preso     a boca CRAVADA no tronco: maxila paralela por cima da madeira e mandibula
                    por baixo, o miolo da boca VAZIO da coluna VAO_PRESO em diante (o tronco de
                    verdade aparece ali, entre os dentes) e os dentes de cima descendo 2 px por
                    cima da madeira; a cabeca fica parada (presa) e o resto se debate: cauda
                    chicoteando, patas chutando, corpo puxando para tras ate 2 px, olhos
                    rodando / apertados, gotas de esforco e 3 estrelinhas de atordoado em volta
                    da cabeca (a que passa atras da cabeca some)
   64..79 dano      o pisao (tocado 1 vez no estado ferido): impacto com o POW, corpo amassado,
                    olhos apertados em ">", boca escancarada gritando com os dentes a mostra,
                    cabeca jogada para cima, recuo de 2 px, lagrimas espirrando, sacode a
                    cabeca com os olhos rodando e volta piscando, bravo
   80..95 desmaio   tocado 1 vez na derrota: leva o golpe (olhos em X), cambaleia, a cabeca
                    tomba, as cristas do dorso deitam, a lingua cai para fora e as estrelas se
                    juntam em cima da cabeca, terminando na pose do desmaiado
  96..111 desmaiado laco: boiando de brucos, olhos em X, lingua balancando, 3 estrelas em
                    orbita, bolhinha saindo da narina e a ponta da cauda boiando. O dorso das
                    colunas 28..59 fica PLANO na linha 18 (12 px acima da barriga) e parado nos
                    16 quadros: e a plataforma do desmaiado (PLAT_MEIA 16 / PLAT_TOPO 12).

5 linhas (marcas dos golpes levados, sem barra de vida e sem curativo): 0 inteiro; 1 galo rosa
na nuca; 2 + crista lascada, rachadura na cauda e um dente a menos; 3 + olho roxo; 4 + o verde
apagado (sem o tom de luz), mais cristas quebradas e gota de suor.

1 px do arquivo = 1 px do jogo, so cores da Endesga 32, alfa 0 ou 255. Contorno do corpo em
193c3e (CONTORNO_FOLHA), a mesma EXCECAO CONSCIENTE dos lotes 5 e 14 (o jacare comum usa o mesmo
verde-escuro); boca a22633, estrelas 181425, gotas 124e89.

Uso: python tools/arte/revisao_32_jacare.py [--salvar]
  previa: tools/arte/saida/revisao_32_jacare.png (linhas 0 e 4, 3x), revisao_32_preso_tronco.png
  (o preso montado sobre o tronco boiando e a agua, como no jogo) e GIFs revisao_32_*.gif;
  --salvar grava assets/sprites/arte/chefe_jacare.png (9856x180)."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from PIL import Image  # noqa: E402
from pixelkit import Canvas, hexc, save_gif, ENDESGA32, CONTORNO_FOLHA  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
PNG = os.path.join(ARTE, "chefe_jacare.png")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)

# ----------------------------------------------------------------------------- medidas
W, H = 88, 36          # quadro (QUADRO_W / LINHA_H em scripts/chefes/jacare_chefe.gd)
B = 30                 # linha da barriga (PIVO.y); o contorno de baixo do corpo fica em B - 1
PX = W // 2            # pivo em x (centro do quadro)
HX = 60                # dobradica da boca (atras do olho)
PONTA = 85             # coluna da ponta do focinho
VAO_PRESO = 71         # do preso: daqui ate a ponta o miolo da boca e vazio (o tronco aparece)
LIFT_PRESO = 8         # quanto a maxila sobe no preso (o tronco tem 9 linhas de madeira)
ESTAGIOS = 5
BLOCOS = ("nado", "salto", "mordida", "preso", "dano", "desmaio", "desmaiado")
QUADROS = 16 * len(BLOCOS)  # 112
PLAT_X0, PLAT_X1 = PX - 16, PX + 15   # dorso plano do desmaiado (colunas 28..59, inclusive)
PLAT_Y = B - 12

# ----------------------------------------------------------------------------- cores
JV, JV_L, JV_S, JV_ESC = hexc("3e8948"), hexc("63c74d"), hexc("265c42"), hexc(CONTORNO_FOLHA)
BARRIGA, PLACA = hexc("ead4aa"), hexc("e4a672")
DENTE, BOCA, BOCA_ESC = hexc("ffffff"), hexc("e43b44"), hexc("a22633")
OLHO, PUPILA = hexc("fee761"), hexc("181425")
ROSA, ROSA_ESC = hexc("f6757a"), hexc("a22633")
ROXO, ROXO_L = hexc("68386c"), hexc("b55088")
AMARELO, OURO, BRANCO = hexc("fee761"), hexc("feae34"), hexc("ffffff")
CIANO, AZUL, AZUL_ESC = hexc("2ce8f5"), hexc("0099db"), hexc("124e89")
PRETO = hexc("181425")
VERDES = (JV, JV_L, JV_S)

PARTES_VERDES = ("corpo", "cabeca", "pata")


# ----------------------------------------------------------------------------- perfis
def perfil_corpo(x):
    """(topo, base) da coluna x da cauda/corpo no desenho parado (None fora do corpo)."""
    if x < 3:
        return None
    if x <= 29:
        t = (x - 3) / 26.0
        return (B - 4 - int(round(7 * t ** 0.9)), B - 2 + (1 if t > 0.55 else 0))
    if x <= 31:
        return (B - 12, B - 1)
    if x <= 55:
        return (B - 13, B - 1)
    if x <= 59:
        return (B - 12, B - 1)
    return None


def topo_cabeca(x):
    """Topo da cabeca (cranio, bossa do olho, focinho) na coluna x, boca fechada."""
    if x in (56, 57):
        return B - 12
    if x in (58, 59):
        return B - 14
    if x == 60 or x == 66:
        return B - 16
    if 61 <= x <= 65:
        return B - 17
    if 67 <= x <= 69:
        return B - 14
    if 70 <= x <= 84:
        t = B - 13 + (x - 70) * 2 // 14
        return t - 1 if 81 <= x <= 83 else t  # calombo da narina
    if x == PONTA:
        return B - 10
    return None


def base_mandibula(x):
    if x <= 72:
        return B - 1
    if x <= 79:
        return B - 2
    if x <= 84:
        return B - 3
    return B - 4


class Pose:
    """Parametros de uma pose (tudo em px inteiros, salvo as inclinacoes)."""

    def __init__(self, **kw):
        self.dano = 0
        self.cauda = None          # funcao x -> deslocamento vertical (cauda, x < 30)
        self.cristas = None        # funcao n -> altura extra da crista n (0..)
        self.cristas_deitadas = False
        self.pt = (0, 0, 6)        # pata de tras (dx, dy, largura)
        self.pf = (0, 0, 6)        # pata da frente
        self.lift = 0              # maxila inteira sobe (px)
        self.ka = 0.0              # e ainda inclina para cima (px por coluna depois da dobradica)
        self.low = 0               # mandibula desce (px)
        self.kb = 0.0
        self.cab_dy = 0            # cabeca inteira (maxila + mandibula) desce/sobe
        self.corpo_dx = 0          # corpo e cauda puxando para tras (cabeca parada)
        self.corpo_dy = 0          # dorso sobe (-) / desce (+) 1 px (respira, se debate)
        self.achata = 0            # o topo do corpo e da cabeca desce (amassado)
        self.olho = "normal"
        self.giro = 0
        self.lingua = 0            # px de lingua pendurada (boca fechada)
        self.lingua_dx = 0
        self.vao_desde = None      # boca vazia desta coluna em diante (preso)
        self.inclina = 0.0         # salto: coluna x sobe round(inclina * (x - PX))
        self.dx = 0                # recuo do desenho inteiro
        self.dorso_plano = False   # desmaiado: dorso das colunas da plataforma em PLAT_Y
        self.dentes_cerrados = False
        self.__dict__.update(kw)

    # deslocamentos por coluna --------------------------------------------------------
    def sobe(self, x):
        """Quanto a maxila da coluna x sobe (rampa no cranio, inclinacao depois da dobradica)."""
        if x < 56:
            return 0
        if x < HX:
            return int(round(self.lift * (x - 55) / (HX - 55)))
        return self.lift + int(round((x - HX) * self.ka))

    def desce(self, x):
        if x < HX:
            return 0
        return self.low + int(round((x - HX) * self.kb))

    def sh(self, x):
        return -int(round(self.inclina * (x - PX)))


# ----------------------------------------------------------------------------- desenho
def _set(cv, x, y, c, parte=None):
    if 0 <= x < W and 0 <= y < H:
        cv.px[y][x] = c
        cv.part[y][x] = parte


def _coluna(cv, x, y0, y1, parte, cor=JV):
    for y in range(y0, y1 + 1):
        _set(cv, x, y, cor, parte)


def corpo_base(p):
    """Desenha as partes (corpo, pata, cabeca, boca) sem contorno nem detalhe."""
    cv = Canvas(W, H)
    cauda = p.cauda or (lambda x: 0)
    # corpo e cauda (puxados para tras com corpo_dx)
    tops = {}
    for x in range(2, 60):
        pr = perfil_corpo(x)
        if pr is None:
            continue
        t, b = pr
        dy = cauda(x) if x <= 29 else 0
        t += dy
        b += dy
        if x >= 30:
            t += p.corpo_dy + p.achata
        if p.dorso_plano and PLAT_X0 <= x <= PLAT_X1:
            t = PLAT_Y
        xx = x - p.corpo_dx
        _coluna(cv, xx, t, b, "corpo")
        # faixa clara da barriga (3 linhas no corpo, 1 na cauda), antes das patas
        n = 3 if x >= 30 else (1 if x >= 14 else 0)
        for y in range(b - n, b):
            _set(cv, xx, y, PLACA if x % 3 == 0 and n > 1 else BARRIGA, "corpo")
        tops[xx] = t
    for xx in range(56 - p.corpo_dx, 56):  # pescoco esticado ao puxar
        t = B - 12 + p.achata + (0 if not p.dorso_plano else 0)
        _coluna(cv, xx, t, B - 1, "corpo")
        tops[xx] = t
    # cristas: na cauda espinhos de 1 px a cada 3 colunas; no dorso calombos de 2 px a cada 4
    quebradas = set()
    if p.dano >= 2:
        quebradas |= {40}
    if p.dano >= 4:
        quebradas |= {32, 48, 14}
    n = 0
    for x in list(range(5, 29, 3)) + list(range(33, 56, 4)):
        xx = x - p.corpo_dx
        if xx not in tops:
            continue
        alt = 1 + (p.cristas(n) if p.cristas else 0)
        n += 1
        if x > 29 and (p.cristas_deitadas or (p.dorso_plano and PLAT_X0 <= x <= PLAT_X1 + 1)):
            continue
        if x in quebradas:
            alt = 0
        larg = 1 if x <= 29 else 2
        if x > 29 and p.dano >= 2 and x in (36,):
            larg = 1  # crista lascada
        for k in range(larg):
            for a in range(alt):
                _set(cv, xx + k, tops[xx] - 1 - a, JV, "corpo")
    # patas
    for (x0, (dx, dy, w)) in ((31, p.pt), (50, p.pf)):
        xx = x0 + dx - p.corpo_dx + (6 - w) // 2
        for x in range(xx, xx + w):
            _coluna(cv, x, B - 3 + dy, B + 1 + dy, "pata")
    # cabeca
    for x in range(56, PONTA + 1):
        tc = topo_cabeca(x) + p.cab_dy + p.achata - p.sobe(x)
        if x < HX:
            _coluna(cv, x, tc, base_mandibula(x) + p.cab_dy, "cabeca")
            continue
        fim_maxila = B - 7 + p.cab_dy - p.sobe(x)
        if x == PONTA:
            tc = min(tc, fim_maxila - 2)
        _coluna(cv, x, tc, fim_maxila, "cabeca")
        ini_mand = B - 6 + p.cab_dy + p.desce(x)
        fim_mand = base_mandibula(x) + p.cab_dy + p.desce(x)
        _coluna(cv, x, ini_mand, fim_mand, "cabeca")
        if x < 80:
            for y in (fim_mand - 2, fim_mand - 1):
                if y > ini_mand:
                    _set(cv, x, y, PLACA if x % 4 == 0 else BARRIGA, "cabeca")
        if ini_mand - fim_maxila > 1 and (p.vao_desde is None or x < p.vao_desde) and x < PONTA:
            _coluna(cv, x, fim_maxila + 1, ini_mand - 1, "boca",
                    BOCA_ESC if x <= HX + 1 else BOCA)
    return cv


def _luz(cv):
    """Tom de luz nas 2 linhas de cima de cada coluna verde (luz de cima)."""
    for x in range(W):
        vistos = 0
        for y in range(H):
            if cv.part[y][x] in ("corpo", "cabeca"):
                if vistos in (1, 2) and cv.px[y][x] == JV:
                    cv.px[y][x] = JV_L
                vistos += 1
            elif cv.px[y][x] is not None:
                vistos = 0 if cv.part[y][x] == "boca" else vistos


def _contorno(cv):
    def cheio(x, y):
        return 0 <= x < W and 0 <= y < H and cv.px[y][x] is not None
    borda = []
    for y in range(H):
        for x in range(W):
            if cv.px[y][x] is None:
                continue
            p = cv.part[y][x]
            if not all(cheio(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                borda.append((x, y))
                continue
            viz = [cv.part[y + dy][x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            if p in PARTES_VERDES and "boca" in viz:
                borda.append((x, y))  # labio
            elif p == "pata" and "corpo" in viz[2:3] + viz[0:2]:
                borda.append((x, y))  # pata separada do corpo
    for x, y in borda:
        cv.px[y][x] = BOCA_ESC if cv.part[y][x] == "boca" else JV_ESC


def _inclina(cv, p):
    if not p.inclina:
        return cv
    out = Canvas(W, H)
    for x in range(W):
        d = p.sh(x)
        for y in range(H):
            if cv.px[y][x] is not None and 0 <= y + d < H:
                out.px[y + d][x] = cv.px[y][x]
                out.part[y + d][x] = cv.part[y][x]
    return out


def _desloca(cv, dx, dy=0):
    if not dx and not dy:
        return cv
    out = Canvas(W, H)
    for y in range(H):
        for x in range(W):
            if cv.px[y][x] is not None and 0 <= x + dx < W and 0 <= y + dy < H:
                out.px[y + dy][x + dx] = cv.px[y][x]
                out.part[y + dy][x + dx] = cv.part[y][x]
    return out


def _topo(cv, x, partes=("corpo", "cabeca")):
    for y in range(H):
        if cv.part[y][x] in partes:
            return y
    return H


# ----------------------------------------------------------------------------- detalhes
def _pinta(cv, x, y, c):
    if 0 <= x < W and 0 <= y < H and cv.px[y][x] is not None:
        cv.px[y][x] = c


def _escamas(cv, p):
    """Fileiras de escamas escuras no dorso e no flanco (de 3 em 3 colunas, alternadas)."""
    for x in range(32 - p.corpo_dx, 56 - p.corpo_dx):
        t = _topo(cv, x, ("corpo",))
        if t >= H:
            continue
        xr = x + p.corpo_dx
        for dy, fase in ((3, 0), (4, 1), (7, 2)):
            if (xr + fase) % 3 == 0:
                _pinta_se(cv, x, t + dy, JV_S, (JV, JV_L))
    for x in range(8 - p.corpo_dx, 30 - p.corpo_dx):
        t = _topo(cv, x, ("corpo",))
        if t < H and (x + p.corpo_dx) % 3 == 1:
            _pinta_se(cv, x, t + 2, JV_S, (JV, JV_L))


def _pinta_se(cv, x, y, c, so):
    if 0 <= x < W and 0 <= y < H and cv.px[y][x] in so:
        cv.px[y][x] = c


def _olho(cv, p):
    """Olho na bossa (colunas 61..63), medido pelo topo desenhado da coluna 62."""
    ey = _topo(cv, 62, ("cabeca",)) + 1  # 1a linha dentro do contorno
    x0 = 61
    tipo = p.olho
    if tipo == "normal" or tipo == "bravo":
        for y in (ey, ey + 1):
            _pinta(cv, x0, y, OLHO)
            _pinta(cv, x0 + 1, y, PUPILA)
            _pinta(cv, x0 + 2, y, OLHO)
        if tipo == "bravo":  # sobrancelha descendo para o focinho
            _pinta(cv, x0, ey, JV_ESC)
            _pinta(cv, x0 + 1, ey, JV_ESC)
    elif tipo == "fechado":
        for x in range(x0, x0 + 3):
            _pinta(cv, x, ey + 1, JV_ESC)
    elif tipo == "apertado":  # ">" bem fechado (dor), com ruga em cima e embaixo
        for x, y in ((x0, ey + 1), (x0 + 1, ey + 2), (x0 + 2, ey + 2), (x0, ey + 3),
                     (x0 - 1, ey + 1), (x0 - 1, ey + 3)):
            _pinta(cv, x, y, PUPILA)
        _pinta(cv, x0 + 2, ey + 1, JV_S)
        _pinta(cv, x0 + 2, ey + 3, JV_S)
    elif tipo == "x":
        for x, y in ((x0, ey + 1), (x0 + 2, ey + 1), (x0 + 1, ey + 2), (x0, ey + 3), (x0 + 2, ey + 3)):
            _pinta(cv, x, y, PUPILA)
    elif tipo == "tonto":  # olho todo amarelo e a pupila dando a volta
        for y in (ey, ey + 1):
            for x in range(x0, x0 + 3):
                _pinta(cv, x, y, OLHO)
        dx, dy = ((0, 0), (1, 0), (2, 0), (2, 1), (1, 1), (0, 1))[p.giro % 6]
        _pinta(cv, x0 + dx, ey + dy, PUPILA)
    if p.dano >= 3 and tipo != "x":  # olho roxo
        for x, y in ((x0 - 1, ey), (x0 - 1, ey + 1), (x0, ey + 2), (x0 + 1, ey + 2),
                     (x0 + 2, ey + 2), (x0 + 3, ey + 1)):
            if cv.px[y][x] in VERDES:
                cv.px[y][x] = ROXO if y < ey + 2 else ROXO_L
    return ey


def _boca_fechada(cv, p):
    """Labio (linha escura) e dentes de fora com a boca fechada."""
    sem = {74} if p.dano >= 2 else set()
    for x in range(HX - 1, PONTA):
        y = B - 7 + p.cab_dy - p.sobe(x) + p.sh(x)
        if x <= HX:
            y -= 1  # canto da boca sobe (sorriso de jacare)
        _pinta(cv, x, y, JV_ESC)
    dentes = (64, 67, 70, 77, 80, 83) if not p.dentes_cerrados else (64, 66, 68, 70, 76, 78, 80, 82)
    for x in dentes:
        if x in sem:
            continue
        y = B - 6 + p.cab_dy + p.sh(x)
        _pinta(cv, x, y, DENTE)
    # 4o dente de baixo, por fora da maxila (o jeito do jacare)
    x = 74
    if x not in sem:
        y = B - 7 + p.cab_dy + p.sh(x)
        _pinta(cv, x, y, DENTE)
        _pinta(cv, x, y - 1, DENTE)


def _boca_aberta_dentes(cv, p):
    sem = {74, 75} if p.dano >= 2 else set()
    for x in range(HX + 3, PONTA):
        y0 = B - 7 + p.cab_dy - p.sobe(x) + p.sh(x)   # ultima linha da maxila
        y1 = B - 6 + p.cab_dy + p.desce(x) + p.sh(x)  # primeira da mandibula
        vao = y1 - y0 - 1
        if vao < 2:
            continue
        comp = 2 if vao >= 6 else 1
        if x % 3 == 2 and x not in sem:  # de cima
            for k in range(comp):
                y = y0 + 1 + k
                if cv.px[y][x] is None or cv.part[y][x] == "boca":
                    cv.px[y][x] = DENTE
        if x % 3 == 0 and x not in sem and (p.vao_desde is None or x < p.vao_desde):
            for k in range(comp):
                y = y1 - 1 - k
                if cv.part[y][x] == "boca":
                    cv.px[y][x] = DENTE


def _narina(cv, p):
    x = 82
    t = _topo(cv, x, ("cabeca",))
    _pinta(cv, x, t + 1, JV_S)


def _lingua(cv, p):
    if p.lingua <= 0:
        return
    x = 78 + p.lingua_dx
    y0 = B - 6 + p.cab_dy + p.sh(x)
    pts = []
    for k in range(p.lingua):
        pts.append((x, y0 + k))
        pts.append((x + 1, y0 + k))
    pts.append((x + (1 if p.lingua_dx >= 0 else 0), y0 + p.lingua))
    for (xx, yy) in pts:
        if 0 <= yy < H:
            cv.px[yy][xx] = BOCA
    for (xx, yy) in pts:
        for ex, ey in ((1, 0), (-1, 0), (0, 1)):
            nx, ny = xx + ex, yy + ey
            if (nx, ny) not in pts and 0 <= nx < W and 0 <= ny < H and cv.px[ny][nx] is None:
                cv.px[ny][nx] = BOCA_ESC


def _marcas(cv, p, ey):
    if p.dano >= 1:  # galo rosa na nuca, atras da bossa do olho
        x = 58
        t = _topo(cv, x, ("cabeca",))
        pts = {(57, t - 1): ROSA, (58, t - 1): BRANCO, (57, t - 2): ROSA, (58, t - 2): ROSA}
        _remendo(cv, pts, ROSA_ESC)
    if p.dano >= 2:  # rachadura na cauda
        for x, dy in ((18, 1), (19, 2), (19, 3), (20, 4)):
            t = _topo(cv, x - p.corpo_dx, ("corpo",))
            _pinta_se(cv, x - p.corpo_dx, t + dy, JV_ESC, VERDES)
    if p.dano >= 4:
        for y in range(H):
            for x in range(W):
                if cv.px[y][x] == JV_L:
                    cv.px[y][x] = JV


def _remendo(cv, pts, contorno, so_vazio_contorno=False):
    for (x, y), c in pts.items():
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + ex, y + ey
            if (nx, ny) in pts or not (0 <= nx < W and 0 <= ny < H):
                continue
            if so_vazio_contorno and cv.px[ny][nx] is not None:
                continue
            if cv.px[ny][nx] is None or cv.px[ny][nx] in VERDES + (JV_ESC,):
                cv.px[ny][nx] = contorno
    for (x, y), c in pts.items():
        if 0 <= x < W and 0 <= y < H:
            cv.px[y][x] = c


# ----------------------------------------------------------------------------- efeitos
def _dentro(x, y):
    """Efeitos ficam a 1 px da borda do quadro (nada encosta na borda: nada sai cortado)."""
    return 1 <= x < W - 1 and 1 <= y < H - 1


def _livre(cv, pts):
    return all(_dentro(x, y) and cv.px[y][x] is None for x, y in pts)


def estrela(cv, cx, cy):
    """Estrela de tontura em "+" com contorno 181425; so se couber inteira no vazio."""
    miolo = [(cx, cy), (cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)]
    anel = set()
    for x, y in miolo:
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + ex, y + ey) not in miolo:
                anel.add((x + ex, y + ey))
    if not _livre(cv, miolo) or not all(_dentro(x, y) for x, y in anel):
        return False
    for x, y in anel:
        if cv.px[y][x] is None:
            cv.px[y][x] = PRETO
    for x, y in miolo:
        cv.px[y][x] = AMARELO
    cv.px[cy][cx] = BRANCO
    return True


def orbita(cv, cx, cy, rx, ry, angs):
    for an in angs:
        estrela(cv, cx + int(round(rx * math.cos(an))), cy + int(round(ry * math.sin(an))))


def pingo(cv, x, y):
    """Respingo de 1x2 sem contorno (branco em cima, ciano embaixo), so no vazio."""
    if _livre(cv, [(x, y), (x, y + 1)]):
        cv.px[y][x] = BRANCO
        cv.px[y + 1][x] = CIANO
        return True
    return False


def gota(cv, x, y):
    """Lagrima / gota de suor de 2x2 com contorno 124e89 (so no vazio)."""
    pts = [(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)]
    anel = {(a + ex, b + ey) for a, b in pts for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1))} - set(pts)
    if not _livre(cv, pts) or not all(_dentro(a, b) for a, b in anel):
        return False
    for a, b in anel:
        if cv.px[b][a] is None:
            cv.px[b][a] = AZUL_ESC
    cv.px[y][x] = BRANCO
    cv.px[y][x + 1] = CIANO
    cv.px[y + 1][x] = CIANO
    cv.px[y + 1][x + 1] = AZUL
    return True


def pow_(cv, cx, cy, r):
    """Estrela do impacto (POW): miolo branco, pontas amarelas/ouro, contorno 181425."""
    pts = {(cx, cy): BRANCO}
    for dx, dy in ((0, -1), (1, 0), (-1, 0), (0, 1)):
        for t in range(1, r + 1):
            pts[(cx + dx * t, cy + dy * t)] = BRANCO if t == 1 and r > 2 else (AMARELO if t < r else OURO)
    for dx, dy in ((1, -1), (-1, -1), (1, 1), (-1, 1)):
        for t in range(1, r - 1):
            pts[(cx + dx * t, cy + dy * t)] = AMARELO
    pts = {k: v for k, v in pts.items() if 2 <= k[0] < W - 2 and 2 <= k[1] < H - 2}
    for (x, y) in list(pts):
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + ex, y + ey)
            if n not in pts and 0 <= n[0] < W and 0 <= n[1] < H and cv.px[n[1]][n[0]] is None:
                cv.px[n[1]][n[0]] = PRETO
    for (x, y), c in pts.items():
        cv.px[y][x] = c


def bolha(cv, x, y):
    """Bolhinha de 3x3 (anel branco/ciano com contorno 124e89) no vazio."""
    anel = [(x + 1, y), (x, y + 1), (x + 2, y + 1), (x + 1, y + 2)]
    fora = [(x + 1, y - 1), (x, y), (x + 2, y), (x - 1, y + 1), (x + 3, y + 1), (x, y + 2),
            (x + 2, y + 2), (x + 1, y + 3)]
    if not _livre(cv, anel + [(x + 1, y + 1)] + fora):
        return False
    for a, b in fora:
        cv.px[b][a] = AZUL_ESC
    for a, b in anel:
        cv.px[b][a] = BRANCO
    cv.px[y + 1][x + 1] = CIANO
    return True


# ----------------------------------------------------------------------------- montagem
def monta(p):
    cv = corpo_base(p)
    _luz(cv)
    cv = _inclina(cv, p)
    _contorno(cv)
    _escamas(cv, p)
    aberta = any(p.sobe(x) + p.desce(x) > 0 for x in range(HX + 3, PONTA))
    if aberta:
        _boca_aberta_dentes(cv, p)
    else:
        _boca_fechada(cv, p)
    _narina(cv, p)
    ey = _olho(cv, p)
    _lingua(cv, p)
    _marcas(cv, p, ey)
    return _desloca(cv, p.dx)


def suor(cv, i):
    """Gota de suor (dano 4) pulando na nuca."""
    t = _topo(cv, 55)
    for dy in (6 + (i // 4) % 2, 5, 4, 3):
        if gota(cv, 53, t - dy):
            return


def onda(f, x, amp, k=0.32):
    """Deslocamento da cauda: onda correndo do quadril (x = 29) para a ponta (x = 2)."""
    if x > 29:
        return 0
    a = amp * ((29 - x) / 27.0) ** 1.3
    return int(round(a * math.sin(f - k * (29 - x))))


def nado(i, dano):
    f = 2 * math.pi * i / 16.0

    def remada(n):
        n %= 16
        dx = 3 - n if n <= 6 else (n - 11 if n <= 14 else -3 + (n - 14))
        dx = max(-3, min(3, dx))
        dy = (0, 0, 1, 1, 1, 1, 0, 0, 0, -1, -1, -1, -1, -1, -1, 0)[n]
        w = (6, 6, 7, 7, 6, 6, 6, 5, 4, 4, 4, 4, 4, 5, 5, 6)[n]
        return (dx, dy, w)
    p = Pose(dano=dano, cauda=lambda x: onda(f, x, 3.4),
             cristas=lambda n: 1 if math.sin(f + 0.9 * n) > 0.45 else 0,
             pt=remada(i), pf=remada(i + 8),
             cab_dy=-1 if math.sin(f + 5.9) > 0.0 else 0,
             olho="fechado" if i == 10 else "normal")
    cv = monta(p)
    # marola na ponta da cauda
    ty = _topo(cv, 3) - 2 - (i % 2)
    pingo(cv, 1 + (i % 3), ty)
    if i % 4 < 2:
        pingo(cv, 4 + (i % 2), ty - 2)
    if dano >= 4:
        suor(cv, i)
    return cv


SALTO_KA = (0.36, 0.34, 0.32, 0.3, 0.28, 0.26, 0.24, 0.22, 0.22, 0.24, 0.26, 0.28, 0.3, 0.32, 0.34, 0.36)


def salto(i, dano):
    t = i / 15.0
    f = 2 * math.pi * i / 16.0
    inc = 0.12 - 0.2 * t
    # a cauda faz banana contra a inclinacao (nao desce para fora do quadro) e balanca 1 px

    def cauda(x):
        if x > 29:
            return 0
        u = ((29 - x) / 26.0) ** 1.4
        return int(round(-inc * 40 * u + 1.2 * u * math.sin(1.5 * f)))
    p = Pose(dano=dano, cauda=cauda,
             pt=(-2 + (i % 2), -1, 6), pf=(2 - (i % 2), -1 if t < 0.5 else 0, 6),
             lift=2, ka=SALTO_KA[i], low=1, kb=0.12,
             inclina=inc, olho="bravo")
    cv = monta(p)
    for n, x in enumerate((6, 16, 30, 42, 54)):
        if 5 <= i <= 10 and n % 2:
            continue
        b = max([y for y in range(H) if cv.px[y][x] is not None] or [B])
        pingo(cv, x + (i % 2), min(H - 4, b + 1 + (i + n * 2) % 3))
    if dano >= 4:
        suor(cv, i)
    return cv


def mordida(i, dano):
    """Aviso do bote: a boca abre em 16 passos (0 = fechada .. 15 = como no preso)."""
    lift = (i * LIFT_PRESO) // 15
    p = Pose(dano=dano, lift=lift, ka=0.012 * i if i < 15 else 0.0, low=(i + 2) // 7,
             kb=0.01 * i if i < 15 else 0.0, olho="bravo" if i else "normal",
             cristas=lambda n: 1 if (n + i) % 5 == 0 else 0,
             pt=(0, 0, 6), pf=(1 if i % 2 else 0, 0, 6))
    cv = monta(p)
    if dano >= 4:
        suor(cv, i)
    return cv


def preso(i, dano):
    f = 2 * math.pi * i / 16.0
    puxa = (0, 1, 2, 2, 1, 0, 1, 2, 2, 1, 0, 1, 2, 1, 0, 1)[i]
    chute = ((-3, 0, 6), (-2, 1, 6), (0, 1, 5), (2, 0, 4), (3, -1, 6), (1, -1, 6), (-1, 0, 5),
             (-3, 1, 4))
    olho = "apertado" if i % 4 == 3 else "tonto"
    p = Pose(dano=dano, cauda=lambda x: onda(f * 2, x, 5.5, 0.22),
             cristas=lambda n: 1 if math.sin(f * 2 + n) > 0 else 0,
             pt=chute[i % 8], pf=chute[(i + 4) % 8], lift=LIFT_PRESO, low=1,
             corpo_dx=puxa, corpo_dy=(0, -1, 0, 1)[i % 4] if i % 2 else 0,
             vao_desde=VAO_PRESO, olho=olho, giro=i)
    cv = monta(p)
    # estrelinhas de atordoado em volta da cabeca (a de tras some atras dela)
    an = f
    orbita(cv, 62, 4, 10, 1.6, [an, an + 2.094, an + 4.189])
    # gotas de esforco saindo da nuca e respingos da cauda e das patas
    gota(cv, 50 - (i % 4), _topo(cv, 52) - 3 - (i % 3)) if i % 3 == 0 else None
    pingo(cv, 1 + (i % 3), _topo(cv, 3) - 2 - (i % 4))
    pingo(cv, 6 + (i % 5), _topo(cv, 8) - 3 - (i % 2))
    if i % 2:
        pingo(cv, 28 + (i % 6), B + 3)
    if dano >= 4:
        suor(cv, i)
    return cv


def dano_q(i, dano):
    f = 2 * math.pi * i / 16.0
    if i <= 2:  # impacto: amassado, olhos apertados, dentes cerrados, POW
        p = Pose(dano=dano, achata=(2, 3, 1)[i], olho="apertado", dentes_cerrados=True,
                 cauda=lambda x: (0, -1, -2)[i] if x < 12 else 0, pt=(-1, 0, 7), pf=(1, 0, 7),
                 lift=(0, 0, 2)[i], ka=(0, 0, 0.08)[i])
        cv = monta(p)
        pow_(cv, 47 + i, _topo(cv, 47) - 4 - i, 3 + i)
        return cv
    if i <= 8:  # grito: cabeca para cima, boca escancarada, recuo, lagrimas
        k = i - 3
        p = Pose(dano=dano, lift=(4, 6, 7, 7, 6, 6)[k], ka=(0.18, 0.24, 0.28, 0.3, 0.27, 0.25)[k],
                 low=1, kb=(0.1, 0.14, 0.16, 0.16, 0.14, 0.12)[k], olho="apertado",
                 dx=-(1, 2, 2, 2, 1, 1)[k], cauda=lambda x: onda(f, x, 3.0),
                 pt=((-2, -1, 6), (0, 0, 5), (2, -1, 6), (-1, 0, 7), (1, -1, 6), (0, 0, 6))[k],
                 pf=((2, -1, 6), (0, 0, 7), (-2, -1, 6), (1, 0, 5), (-1, -1, 6), (0, 0, 6))[k])
        cv = monta(p)
        ey = _topo(cv, 62 + p.dx, ("cabeca",))
        # lagrimas espirrando para tras e para cima
        for n in range(2):
            d = k * 2 + n * 4
            gota(cv, 57 + p.dx - d, ey - 1 + (d * d) // 12 - n)
        return cv
    if i <= 12:  # sacode a cabeca, olhos rodando
        k = i - 9
        p = Pose(dano=dano, lift=(3, 2, 2, 1)[k], ka=(0.1, 0.08, 0.04, 0.0)[k], low=(1, 0, 1, 0)[k],
                 cab_dy=(-1, 1, -1, 1)[k], olho="tonto", giro=i, dx=-1 if k < 2 else 0,
                 cauda=lambda x: onda(f, x, 2.0), pt=(k - 1, 0, 6), pf=(1 - k, 0, 6))
        cv = monta(p)
        ey = _topo(cv, 62 + p.dx, ("cabeca",))
        orbita(cv, 62, max(3, ey - 4), 6, 1.2, [f * 2, f * 2 + math.pi])
        if k < 2:
            gota(cv, 52 - k * 3, ey - 2 + k)
        return cv
    k = i - 13  # volta piscando, bravo
    p = Pose(dano=dano, olho=("normal", "fechado", "bravo")[k], cauda=lambda x: onda(f, x, 1.5),
             cab_dy=(0, -1, 0)[k], pt=(0, k % 2, 6), pf=(0, 0, 6 - (k % 2)),
             cristas=lambda n: 1 if (n + k) % 3 == 0 else 0)
    cv = monta(p)
    if dano >= 4:
        suor(cv, i)
    return cv


def desmaio(i, dano):
    f = 2 * math.pi * i / 16.0
    if i == 0:
        p = Pose(dano=dano, achata=2, olho="x", lift=2, ka=0.06, pt=(-2, 0, 6), pf=(2, 0, 6))
        cv = monta(p)
        pow_(cv, 52, _topo(cv, 52) - 5, 4)
        return cv
    if i <= 4:  # cambaleia
        k = i - 1
        p = Pose(dano=dano, olho="x", inclina=(0.03, -0.03, 0.02, -0.02)[k],
                 cab_dy=(0, 1, 0, 1)[k], lift=(1, 1, 0, 0)[k], lingua=(0, 0, 1, 1)[k] if k >= 2 else 0,
                 cauda=lambda x: onda(f, x, 2.0), pt=((-1, 0, 6), (1, 0, 6), (-1, 1, 5), (1, 1, 5))[k],
                 pf=((1, 0, 6), (-1, 0, 6), (1, 1, 5), (-1, 1, 5))[k])
        cv = monta(p)
        orbita(cv, 62, 6, 9 - k, 2.0, [f * 2 + a for a in (0, 2.094, 4.189)])
        return cv
    if i <= 9:  # cabeca tomba, cristas deitam, lingua cai
        k = i - 5
        p = Pose(dano=dano, olho="x", cab_dy=(1, 2, 2, 2, 2)[k], lingua=(1, 2, 2, 3, 3)[k],
                 lingua_dx=(0, 0, 1, 0, 1)[k], cristas_deitadas=k >= 2,
                 corpo_dy=(0, 0, 1, 1, 1)[k], cauda=lambda x: onda(f, x, 1.5 - 0.2 * k),
                 pt=(0, (0, 1, 1, 0, 1)[k], 6), pf=(0, (1, 0, 1, 1, 0)[k], 6))
        cv = monta(p)
        orbita(cv, 62, 6, 8 - k // 2, 1.8, [f * 3 + a for a in (0, 2.094, 4.189)])
        if k in (1, 2):
            pingo(cv, 86, B - 8 + k)
            pingo(cv, 84 - k, B - 10 + k)
        return cv
    k = i - 10  # assenta na pose do desmaiado
    p = desmaiado_pose(dano, k + 3)
    cv = monta(p)
    orbita(cv, 64, 6, 8, 1.6, [f * 3 + a for a in (0, 2.094, 4.189)])
    if k < 2:
        pingo(cv, 86, B - 9 + k)
    return cv


def desmaiado_pose(dano, i):
    f = 2 * math.pi * i / 16.0
    return Pose(dano=dano, olho="x", cab_dy=2, dorso_plano=True, cristas_deitadas=True,
                lingua=2 + (i // 4) % 2, lingua_dx=(0, 0, 1, 1)[(i // 2) % 4] if i % 8 < 6 else 0,
                cauda=lambda x: onda(f, x, 1.6) if x < 24 else 0,
                pt=(0, (i // 4) % 2, 6), pf=(0, ((i + 2) // 4) % 2, 6))


def desmaiado(i, dano):
    f = 2 * math.pi * i / 16.0
    cv = monta(desmaiado_pose(dano, i))
    orbita(cv, 64, 6, 9, 1.8, [f + a for a in (0, 2.094, 4.189)])
    s = i % 8
    if s < 6:
        bolha(cv, 80 + (s % 2), _topo(cv, 81) - 4 - s * 1)
    return cv


FUNCS = (nado, salto, mordida, preso, dano_q, desmaio, desmaiado)


def quadro(q, dano):
    b, i = divmod(q, 16)
    return FUNCS[b](i, dano)


def tira():
    return [[quadro(q, d) for q in range(QUADROS)] for d in range(ESTAGIOS)]


# ----------------------------------------------------------------------------- conferencia
PAL = {tuple(c) for c in ENDESGA32}


def confere(linhas):
    probs = []
    for d, linha in enumerate(linhas):
        for b in range(len(BLOCOS)):
            bloco = linha[b * 16:(b + 1) * 16]
            assin = {tuple(tuple(r) for r in q.px) for q in bloco}
            if len(assin) < 16:
                probs.append("linha %d %s: %d distintos" % (d, BLOCOS[b], len(assin)))
        for q, cv in enumerate(linha):
            for y in range(H):
                for x in range(W):
                    c = cv.px[y][x]
                    if c is None:
                        continue
                    if tuple(c[:3]) not in PAL:
                        probs.append("linha %d q%d: cor fora %s" % (d, q, c))
                    if not any(0 <= x + ex < W and 0 <= y + ey < H and cv.px[y + ey][x + ex] is not None
                               for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                        probs.append("linha %d q%d: pixel solto em %d,%d" % (d, q, x, y))
            # nada encostado na borda do quadro (cortado)
            for x in range(W):
                if cv.px[0][x] is not None or cv.px[H - 1][x] is not None:
                    probs.append("linha %d q%d: encosta em cima/embaixo (x=%d)" % (d, q, x))
                    break
            for y in range(H):
                if cv.px[y][0] is not None or cv.px[y][W - 1] is not None:
                    probs.append("linha %d q%d: encosta nos lados (y=%d)" % (d, q, y))
                    break
    # barriga parada: nado/mordida/preso/desmaiado com o contorno de baixo do corpo em B - 1
    for q in list(range(0, 16)) + list(range(32, 64)) + list(range(96, 112)):
        cv = linhas[0][q]
        x = PX
        fundo = max(y for y in range(H) if cv.px[y][x] is not None and y < B + 1)
        if fundo != B - 1:
            probs.append("q%d: barriga na coluna %d em %d (esperado %d)" % (q, x, fundo, B - 1))
    # dorso do desmaiado plano e parado
    for q in range(96, 112):
        cv = linhas[0][q]
        for x in range(PLAT_X0, PLAT_X1 + 1):
            t = min([y for y in range(H) if cv.px[y][x] is not None
                     and cv.px[y][x] not in (AMARELO, BRANCO, PRETO, AZUL_ESC, CIANO)] or [H])
            if t != PLAT_Y:
                probs.append("q%d: dorso do desmaiado na coluna %d em %d (esperado %d)" % (q, x, t, PLAT_Y))
                break
    return probs


def _png(linhas, path):
    img = Image.new("RGBA", (W * QUADROS, H * ESTAGIOS), (0, 0, 0, 0))
    px = img.load()
    for d, linha in enumerate(linhas):
        for q, cv in enumerate(linha):
            for y in range(H):
                for x in range(W):
                    c = cv.px[y][x]
                    if c is not None:
                        px[q * W + x, d * H + y] = tuple(c[:3]) + (255,)
    img.save(path)


def _previa(linhas, path, escala=3):
    fundo = (58, 68, 102, 255)
    img = Image.new("RGBA", (16 * (W + 2), len(BLOCOS) * (H + 2) * 2), fundo)
    for k, d in enumerate((0, 4)):
        for b in range(len(BLOCOS)):
            for i in range(16):
                cv = linhas[d][b * 16 + i]
                ox, oy = i * (W + 2), (k * len(BLOCOS) + b) * (H + 2)
                for y in range(H):
                    for x in range(W):
                        c = cv.px[y][x]
                        img.putpixel((ox + x, oy + y), tuple(c[:3]) + (255,) if c else (70, 82, 120, 255))
    img = img.resize((img.width * escala, img.height * escala), Image.NEAREST)
    img.save(path)


def _tronco_png():
    p = os.path.join(ARTE, "tronco_boiando.png")
    return Image.open(p).convert("RGBA") if os.path.exists(p) else None


def _previa_preso(linhas, path):
    """O preso no jogo: tronco de 3 blocos afundado 3 px (mordido), jacare com a barriga 8 px
    abaixo da origem do tronco e a ponta do focinho 14 px por cima da ponta esquerda do tronco;
    agua cobrindo (veu) o que esta abaixo da superficie. Como em jacare_chefe.gd (_frente), so
    as linhas da cabeca entre o topo do tronco (a linha do pe do pato) e a agua vao na frente do
    tronco (os dentes sobre a madeira); a maxila e os olhos ficam atras (e atras do pato). A
    silhueta magenta e o pe do pato parado na ponta do tronco: nada da cabeca passa na frente."""
    tr = _tronco_png()
    quadros = []
    for i in range(16):
        img = Image.new("RGBA", (150, 50), (40, 60, 80, 255))
        sup = 30
        jx = 10  # canto do quadro do jacare
        tx = jx + VAO_PRESO
        cv = linhas[0][48 + i]
        ty = sup + 3  # origem do tronco mordido (afundado 3 px)
        jy = ty + 8 - B
        # corpo atras de tudo
        for y in range(H):
            for x in range(W):
                c = cv.px[y][x]
                if c is not None:
                    img.putpixel((jx + x, jy + y), tuple(c[:3]) + (255,))
        # agua (veu quadriculado) abaixo da superficie: cobre o corpo submerso (Entidades)
        for y in range(sup, 50):
            for x in range(150):
                if (x + y) % 2 == 0:
                    img.putpixel((x, y), (24, 78, 110, 255))
        # o tronco fica na frente da agua (-475 contra -480)
        if tr is not None:
            for k, lin in enumerate((0, 3, 2)):
                q = (i + k * 5) % 16
                peca = tr.crop((q * 16, lin * 16, q * 16 + 16, lin * 16 + 16))
                img.alpha_composite(peca, (tx + k * 16, ty - 10))
        # dentes na frente do tronco: so entre o topo do tronco (ty - 6) e a agua
        for y in range(H):
            for x in range(56, W):
                c = cv.px[y][x]
                if c is not None and ty - 6 <= jy + y < sup:
                    img.putpixel((jx + x, jy + y), tuple(c[:3]) + (255,))
        # pe do pato parado na ponta do tronco (Jogador -500: atras do tronco e do _frente,
        # na frente do resto da cabeca): so o contorno da mascara de 15x15, acima de ty - 6
        px0 = tx + 4
        for k in range(15):
            for (xx, yy) in ((px0 + k, ty - 21), (px0 + k, ty - 7), (px0, ty - 21 + k), (px0 + 14, ty - 21 + k)):
                img.putpixel((xx, yy), (255, 0, 255, 255))
        quadros.append(img)
    tira_img = Image.new("RGBA", (150 * 4, 50 * 4), (0, 0, 0, 255))
    for i in range(16):
        tira_img.paste(quadros[i], ((i % 4) * 150, (i // 4) * 50))
    tira_img = tira_img.resize((tira_img.width * 3, tira_img.height * 3), Image.NEAREST)
    tira_img.save(path)


def main():
    linhas = tira()
    probs = confere(linhas)
    for pr in probs[:60]:
        print("PROBLEMA:", pr)
    print("%d problemas" % len(probs))
    _previa(linhas, os.path.join(OUT, "revisao_32_jacare.png"))
    _previa_preso(linhas, os.path.join(OUT, "revisao_32_preso_tronco.png"))
    for b, nome in enumerate(BLOCOS):
        save_gif(os.path.join(OUT, "revisao_32_%s.gif" % nome), linhas[0][b * 16:(b + 1) * 16],
                 delay_cs=8, scale=4, bg=(58, 68, 102))
    if "--salvar" in sys.argv:
        _png(linhas, PNG)
        print("gravado", PNG, (W * QUADROS, H * ESTAGIOS))


if __name__ == "__main__":
    main()
