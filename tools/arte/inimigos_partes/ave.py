"""Ave de rapina na grade de 32 (2 px do desenho = 1 px do jogo), usada pelo gaviaozinho, pela
aguia e pelo gaviao chefe. Quadradas como o pato: corpo e cabeca sao blocos de cantos
arredondados, e a asa e um bloco em escada que afina ate a ponta. Nada e girado: cada pose da
asa e desenhada em retangulos, entao as bordas ficam retas e limpas."""
from estilo import Desenho
from inimigos_partes.cores import A_BRANCO, BICO, BICO_ESC, CINZA, ESC_AVE, OLHO, PATA_ESC

# poses da asa em retangulos (x, y, w, h) relativos ao ombro, ave olhando para a direita.
# Toda peca tem 4 px ou mais na grade de 32 (vira 1 px de contorno + 1 px de miolo no jogo) e
# os vaos tem 2 px (1 px no jogo): a ponta e uma escada, com no maximo 2 dedos.
ASA_POSES = {
    "cima": [(-6, -9, 10, 10), (-8, -13, 8, 6), (-10, -17, 4, 6), (-4, -17, 4, 4)],
    "meia": [(-6, -6, 10, 9), (-12, -9, 8, 8), (-17, -12, 7, 6), (-21, -13, 6, 4)],
    "meia_baixa": [(-6, -2, 10, 7), (-12, 0, 8, 8), (-17, 4, 7, 6), (-21, 7, 6, 4)],
    "baixo": [(-6, -1, 10, 10), (-8, 6, 8, 6), (-10, 10, 4, 6), (-4, 10, 4, 4)],
    "fechada": [(-6, -4, 10, 6), (-12, -3, 8, 6), (-20, -2, 8, 4)],
}
# gaviaozinho (k = 1): pecas de 6 px ou mais na grade de 32 (3 px no jogo = contorno + miolo +
# contorno), degraus de 2 px (1 px no jogo); a ponta e um degrau quadrado com miolo, nunca dedo
ASA_POSES_GAV = {
    "meia": [(-6, -8, 10, 11), (-12, -10, 8, 9), (-18, -12, 8, 6)],
    "meia_baixa": [(-6, -2, 10, 8), (-12, 0, 8, 8), (-18, 4, 8, 6)],
    "baixo": [(-6, -2, 10, 10), (-8, 6, 8, 8), (-12, 10, 8, 6)],  # cai para tras, sem dedos
}
# batida em 6 quadros: cima, meio subindo, meio descendo, embaixo e volta
ASA_CICLO = ["cima", "meia", "meia_baixa", "baixo", "meia_baixa", "meia"]
POSE_ATAQUE = 6


def par(v):
    """Arredonda para numero par: na grade de 32 isso cai num pixel inteiro do jogo."""
    return 2 * int(round(v / 2.0))


def bloco(d, x, y, w, h, cor, parte, r=1):
    """Retangulo de cantos arredondados em 'r' px (degrau), como o pato: corta so o pixel do
    canto (r = 1) ou um degrau de 2 (r = 2)."""
    x, y, w, h = int(round(x)), int(round(y)), int(round(w)), int(round(h))
    d.rect(x, y, w, h, cor, parte)
    if not (w > 2 * r and h > 2 * r):
        return
    cantos = [(x, y), (x + w - 1, y), (x, y + h - 1), (x + w - 1, y + h - 1)]
    if r >= 2:
        cantos += [(x + 1, y), (x, y + 1), (x + w - 2, y), (x + w - 1, y + 1),
                   (x + 1, y + h - 1), (x, y + h - 2), (x + w - 2, y + h - 1), (x + w - 1, y + h - 2)]
    d.apaga(cantos)


def _asa_rects(nome, ox, oy, dx, dy, kk, env):
    out = []
    for (x, y, w, h) in ASA_POSES[nome]:
        out.append((par(ox + dx + x * kk * env), par(oy + dy + y * kk),
                    max(4, par(w * kk * env)), max(4, par(h * kk))))
    return out


def _cauda_em_leque(d, k, cauda):
    """Abre para tras (mais alta na ponta), com um corte no meio da ponta que separa duas penas."""
    cx0, cx1 = par(3 * k), par(14 * k)
    d.poli([(cx1, par(16 * k)), (cx1, par(23 * k)), (cx0, par(25 * k)), (cx0, par(14 * k))], cauda, "cauda")
    d.apaga([(cx0 + i, par(19.5 * k) + j) for i in range(2) for j in range(2)])


def _cabeca_e_bico(d, k, hx, hy, cabeca):
    """Cabeca de topo reto, um pouco a frente e acima do corpo; bico em gancho com a ponta
    descendo."""
    bloco(d, hx, hy, par(10 * k), par(10 * k), cabeca, "cabeca", r=2)
    bloco(d, hx + par(9 * k), hy + par(3 * k), max(4, par(4 * k)), max(4, par(4 * k)), BICO, "bico", r=1)
    d.rect(hx + par(11 * k), hy + par(6 * k), max(2, par(2 * k)), max(4, par(3 * k)), BICO, "bico")


def _pernas(d, k, ataque):
    """Recolhidas no voo; no ataque esticadas para a frente com as garras."""
    if not ataque:
        d.rect(par(17 * k), par(24 * k), par(6 * k), max(2, par(2 * k)), BICO, "pata")
        return
    for i in range(2):
        px = par((19 + i * 5) * k)
        d.rect(px, par(24 * k), max(2, par(2 * k)), par(4 * k), BICO, "pata")
        d.rect(px, par(27 * k), par(5 * k), max(2, par(2 * k)), BICO, "pata")


def _contorno_ave(d):
    """Contorno escuro tambem na cabeca e na cauda brancas: com o cinza elas viravam blocos
    soltos do corpo no fundo escuro do castelo."""
    d.contorno({"corpo": ESC_AVE, "cabeca": ESC_AVE, "cauda": ESC_AVE,
                "asa": ESC_AVE, "asa_longe": ESC_AVE, "bico": BICO_ESC, "pata": PATA_ESC},
               juntas=[("asa", "corpo"), ("cabeca", "corpo"), ("bico", "cabeca"), ("asa", "cauda"),
                       ("asa", "cabeca"), ("corpo", "cauda"), ("corpo", "asa_longe"), ("pata", "corpo"),
                       ("cabeca", "asa_longe")])


def _rosto(d, k, hx, hy, cabeca):
    """Olho de ponto (com cor da cabeca em volta) e a sobrancelha brava por cima."""
    d.rect(hx + par(5 * k), hy + par(4.5 * k), 2, 2, OLHO)
    d.rect(hx + par(3 * k), hy + par(2.5 * k), max(4, par(5 * k)), 2, ESC_AVE if cabeca != A_BRANCO else CINZA)
    d.rect(hx + par(11 * k), hy + par(8 * k), max(2, par(2 * k)), 2, BICO_ESC)


def ave(pose, k, corpo, asa, asa_longe, cabeca, cauda, peito=None, env=1.0):
    """Ave de rapina de lado, em voo, olhando para a direita. k = tamanho (1 = gaviaozinho);
    env = comprimento das asas. pose 0..5 = batendo as asas; 6 = ataque (asas fechadas para
    tras, cabeca baixa, garras abertas a frente)."""
    W, H = int(44 * k) // 2 * 2 + 2, int(38 * k) // 2 * 2
    d = Desenho(W, H)
    ataque = pose == POSE_ATAQUE
    nome = "fechada" if ataque else ASA_CICLO[pose]
    ox, oy = par(24 * k), par(18 * k)  # ombro
    baixa = par(2 * k) if ataque else 0  # no ataque a cabeca desce
    # asa de longe: a mesma pose, mais escura, 4 px a frente e 2 acima (aparece atras do corpo)
    for (x, y, w, h) in _asa_rects(nome, ox, oy, 3 * k, -(2 * k), k * 0.9, env):
        d.rect(x, y, w, h, asa_longe, "asa_longe")
    _cauda_em_leque(d, k, cauda)
    # corpo: bloco comprido arredondado; peito claro embaixo
    bloco(d, par(11 * k), par(13 * k), par(19 * k), par(12 * k), corpo, "corpo", r=2)
    if peito is not None:
        bloco(d, par(17 * k), par(20 * k), par(12 * k), par(4 * k), peito, None, r=1)
    hx, hy = par(27 * k), par(7 * k) + baixa
    _cabeca_e_bico(d, k, hx, hy, cabeca)
    _pernas(d, k, ataque)
    for (x, y, w, h) in _asa_rects(nome, ox, oy, 0, 0, k, env):  # asa de perto por cima de tudo
        d.rect(x, y, w, h, asa, "asa")
    _contorno_ave(d)
    _rosto(d, k, hx, hy, cabeca)
    return d.cv
