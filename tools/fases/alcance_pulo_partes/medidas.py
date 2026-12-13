"""Medidas do pulo com a fisica portada: alturas, tempo no ar e o maior vao atravessado."""
from alcance_pulo_partes.fisica import GRAVIDADE, T, Pato

CHAO_LONGE = (-4000.0, 0.0, 8000.0, 64.0)  # chao plano com topo em y = 0
# quadro em que o pato, andando desde x = -40, sai da beirada (mascara deixa o chao em x = 0)
BEIRADA = 23


def rodar(p, comandos, quadros, parar=None):
    """comandos: funcao(quadro) -> (move, aperta). Devolve lista de (x, y) por quadro."""
    rastro = []
    for q in range(quadros):
        m, a = comandos(q)
        p.passo(m, a)
        rastro.append((p.x, p.y))
        if parar is not None and parar(p, q):
            break
    return rastro


def altura_simples(spd=None):
    p = Pato(0, 0, [CHAO_LONGE], spd)
    r = rodar(p, lambda q: (0, q == 0), 120)
    return -min(y for _, y in r)


def altura_dupla(spd=None):
    """Melhor quadro para o 2o pulo (o mais alto que o pe chega) -> (altura, quadro)."""
    melhor = (0.0, 0)
    for k in range(1, 60):
        p = Pato(0, 0, [CHAO_LONGE], spd)
        r = rodar(p, lambda q, k=k: (0, q == 0 or q == k), 200)
        h = -min(y for _, y in r)
        if h > melhor[0]:
            melhor = (h, k)
    return melhor


def tempo_no_ar(spd=None):
    p = Pato(0, 0, [CHAO_LONGE], spd)
    q = 0
    p.passo(0, True)
    q += 1
    while not p.no_chao() and q < 400:
        p.passo(0, False)
        q += 1
    return q


def altura_com_velocidade(v0):
    """Quanto sobe um impulso vertical v0 (negativo) so com a gravidade (ex.: quique do pisao)."""
    h, v = 0.0, v0
    while v < 0:
        h -= v
        v += GRAVIDADE
    return h


def _mundo_vao(gap, queda):
    """Chao da esquerda ate x = 0 (topo y = 0); outro chao a partir de x = gap, com topo em
    y = queda * 16 (queda negativa = subir). O da direita vai bem para baixo (parede)."""
    esq = (-4000.0, 0.0, 4000.0, 400.0)
    topo = queda * T
    dir_ = (float(gap), float(topo), 4000.0, 400.0 - topo + 200.0)
    return [esq, dir_], topo


def _tenta(gap, queda, js, spd):
    """Anda para a direita desde x = -40; aperta PULO nos quadros js. True se pousa no chao
    da direita."""
    sol, topo = _mundo_vao(gap, queda)
    p = Pato(-40, 0, sol, spd)
    for q in range(400):
        p.passo(1, q in js)
        if p.no_chao() and abs(p.y - topo) < 0.01 and p.x + 8.0 > gap:
            return True  # em pe no chao da direita (a mascara passa da beirada dele)
        if p.y > topo + 4 * T or p.y > 300:
            return False
    return False


def _consegue(gap, queda, pulos, spd):
    js_range = range(BEIRADA - 25, BEIRADA + 30)
    if pulos == 0:
        return _tenta(gap, queda, set(), spd)
    if pulos == 1:
        return any(_tenta(gap, queda, {j}, spd) for j in js_range)
    # 2o pulo de 1 a 59 quadros depois do 1o (a mesma ordem de busca: para no primeiro que da)
    return any(_tenta(gap, queda, {j, k}, spd) for j in js_range for k in range(j + 1, j + 60))


def vao_max(queda, pulos, spd=None, limite=320):
    """Maior vao em px (entre a beirada e o chao do outro lado) atravessado andando para a
    direita, caindo `queda` blocos (negativo = subir), apertando PULO `pulos` vezes (0 = so
    sair andando). -1 = impossivel. Busca binaria (alcance e monotono no vao)."""
    if not _consegue(0, queda, pulos, spd):
        return -1
    lo, hi = 0, limite
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if _consegue(mid, queda, pulos, spd):
            lo = mid
        else:
            hi = mid - 1
    return lo


def sobe(n, pulos, spd=None):
    """Sobe N blocos encostado na parede (vao 0)?"""
    return _consegue(0, -n, pulos, spd)
