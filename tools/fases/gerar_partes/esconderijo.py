"""Esconderijo da pena dourada (ideias extras de 2026-12-13): um NICHO de 2x2 blocos cavado numa
parede que ja existe, ao lado de um chao andavel. As celulas continuam no Terreno (o auto-tile
emenda tudo igual); no jogo a ParedeFalsa as tira da camada solida e as desenha na frente do pato,
sem colisao. Por fora a parede fica identica; o pato entra andando e acha a pena."""
import itertools

from gerar_partes.catalogo_objetos import CAIXA_OBJ
from gerar_partes.tiles import px
from gerar_partes.valores_godot import R2I

FUNDO = 1  # colunas do nicho para dentro da parede (as paredes da torre tem 1 bloco)
ALTO = 2  # linhas do nicho (o pato tem 1 bloco de altura: sobra folga)
IGNORA = ("decoracao", "gaviaozinho", "aguia", "corvo")  # nao atrapalham o nicho


def _cheio(f, cel):
    """Bloco cheio, ou fora da sala (a Moldura do .tscn segura o pato ali)."""
    if cel[0] < 0 or cel[0] >= f.mapa.cols:
        return True
    return f.tile(cel) is not None and f.bloco_cheio(cel)


def _nicho(f, col_pe, linha, lado):
    """Celulas do nicho (lista) para um pato em pe em (col_pe, linha) olhando para 'lado' (+-1),
    ou None: o pe precisa de chao e ar, o nicho de parede cheia com bloco embaixo e atras."""
    if not f.tile((col_pe, linha)) or f.tile((col_pe, linha - 1)) or f.tile((col_pe, linha - 2)):
        return None
    cols = [col_pe + lado * (k + 1) for k in range(FUNDO)]
    if min(cols) < 0 or max(cols) > f.mapa.cols - 1:
        return None
    cels = [(c, linha - 1 - k) for c, k in itertools.product(cols, range(ALTO))]
    em_volta = [(c, linha) for c in cols]  # (sem exigir teto: cair por cima no nicho so revela o segredo)
    atras = [(col_pe + lado * (FUNDO + 1), linha - 1 - k) for k in range(ALTO)]
    if all(_cheio(f, cel) for cel in cels + em_volta + atras):
        return cels
    return None


def _sem_objeto(f, cels):
    x0 = px(min(c for c, _ in cels)) - 16
    x1 = px(max(c for c, _ in cels) + 1) + 16
    y0, y1 = px(min(r for _, r in cels)), px(max(r for _, r in cels) + 2)
    for tipo, _, (x, y), _ in [o for o in f.objs if o[0] not in IGNORA]:
        cx0, cx1, cy0, cy1 = CAIXA_OBJ.get(tipo, (-8, 8, -16, 0))
        if x + cx1 > x0 and x + cx0 < x1 and y + cy1 > y0 and y + cy0 < y1:
            return False
    return True


def _poe(f, cels, linha):
    c0, r0 = min(c for c, _ in cels), min(r for _, r in cels)
    f.add("parede_falsa", 0, 0, nome="ParedeFalsa", celulas=R2I((c0, r0, FUNDO, ALTO)))
    f.add("pena_dourada", px(c0) + 8 * FUNDO, px(linha), nome="PenaDourada")


def _bolso(f, col, linha):
    """Chao falso de 1 bloco: o pato cai 16 px num buraquinho com a pena (sai com um pulo
    simples). Precisa de chao cheio na celula, embaixo dela e dos dois lados, e ar em cima."""
    perto = [(col, linha), (col, linha + 1), (col - 1, linha), (col + 1, linha)]
    if not all(_cheio(f, cel) for cel in perto):
        return None
    if f.tile((col, linha - 1)) or f.tile((col, linha - 2)):
        return None
    return [(col, linha)]


def esconderijo(f, colunas, linhas):
    """Cava um nicho numa parede ao lado do chao (ou, sem parede, um chao falso de 1 bloco) e poe
    a pena no primeiro lugar que cabe (colunas: onde o pato fica em pe; linhas: superficie do
    chao). Devolve (col, linha) ou levanta erro com o contexto."""
    for linha, col, lado in itertools.product(linhas, colunas, (1, -1)):
        cels = _nicho(f, col, linha, lado)
        if cels and _sem_objeto(f, cels):
            _poe(f, cels, linha)
            return col, linha
    for linha, col in itertools.product(linhas, colunas):
        cels = _bolso(f, col, linha)
        if cels and _sem_objeto(f, [(col, linha - 1)]):
            f.add("parede_falsa", 0, 0, nome="ParedeFalsa", celulas=R2I((col, linha, 1, 1)))
            f.add("pena_dourada", px(col) + 8, px(linha + 1), nome="PenaDourada")
            # o chao falso some da colisao no jogo: enfeite de chao ali ficaria flutuando
            f.sem_enfeite.append((px(col - 1), px(linha - 3), px(col + 2), px(linha + 1)))
            return col, linha
    raise ValueError("%s: sem parede nem chao para esconder a pena (colunas %s, linhas %s)"
                     % (f.level_id, list(colunas)[:6], linhas))
