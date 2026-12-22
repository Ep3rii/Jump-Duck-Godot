"""Arvores vistas de longe: moitas redondas, pinheiros e a arvore de copa caida do brejo."""
from pixelkit.canvas import Canvas
from revisao_43_horizontes_partes.medidas import COR, LARGURA, ruido_fixo


def que_emenda(arvores: list[tuple]) -> list[tuple]:
    """As arvores (x primeiro) e as copias uma largura para cada lado: a cortada na beirada
    continua do outro lado e a tira emenda."""
    return [(arvore[0] + volta * LARGURA, *arvore[1:]) for volta in (-1, 0, 1) for arvore in arvores]


def pinta_moita(tela: Canvas, x: int, chao: int, raio: int, luz: str, base: str) -> None:
    """Copa redonda com a luz em cima, a esquerda."""
    copa = tela.mask_ellipse(x, chao - raio * 0.6, raio * 1.15, raio)
    tela.fill(copa, COR[base])
    brilho = tela.mask_ellipse(x - raio * 0.35, chao - raio * 1.0, raio * 0.6, raio * 0.45)
    tela.fill(set(brilho) & set(copa), COR[luz])


def pinta_bosque(tela: Canvas, crista: list[int], faixa: tuple[int, int], luz: str, base: str,
                 semente: int) -> None:
    """Fileira de moitas de tamanhos variados ao longo da crista, de faixa[0] a faixa[1]."""
    x = faixa[0]
    while x < faixa[1]:
        raio = 2 + int(ruido_fixo(x, 1, semente) * 3.2)
        for x_da_copia, *_ in que_emenda([(x,)]):
            pinta_moita(tela, x_da_copia, crista[x] + 1, raio, luz, base)
        x += raio + 1 + int(ruido_fixo(x, 2, semente) * 3)


def pinta_pinheiral(tela: Canvas, crista: list[int], faixa: tuple[int, int], luz: str, base: str,
                    semente: int) -> None:
    """Pinheiros em triangulo fino, encostados, com a beira esquerda clara."""
    x = faixa[0]
    while x < faixa[1]:
        altura = 5 + int(ruido_fixo(x, 4, semente) * 6)
        for x_da_copia, *_ in que_emenda([(x,)]):
            _pinta_pinheiro(tela, x_da_copia, crista[x] + 2, altura, luz, base)
        x += 3 + int(ruido_fixo(x, 5, semente) * 4)


def _pinta_pinheiro(tela: Canvas, x: int, chao: int, altura: int, luz: str, base: str) -> None:
    for linha in range(altura):
        meia = min(3, (linha + 1) // 3 + linha % 2)
        for dx in range(-meia, meia + 1):
            clara = dx == -meia and meia > 0
            tela.set(x + dx, chao - altura + linha, COR[luz if clara else base])


def pinta_copa_caida(tela: Canvas, x: int, chao: int, altura: int, meia: int, tons: tuple[str, str, str]) -> None:
    """Arvore de copa caida: domo largo de onde pendem fios ate perto da agua. tons = (luz, base, sombra)."""
    luz, base, sombra = tons
    topo = chao - altura
    tela.fill(tela.mask_rect(x - 1, topo + 4, 3, altura - 4), COR[sombra])
    for dx in range(-meia, meia + 1):
        arco = (dx / (meia + 0.5)) ** 2
        y0 = int(topo + altura * 0.42 * arco + ruido_fixo((x + dx) % LARGURA // 3, 6) * 2)
        fio = altura * (0.36 + 0.34 * ruido_fixo((x + dx) % LARGURA, 7) * (0.4 + arco))
        _pinta_fio(tela, x + dx, y0, int(y0 + fio), (luz if dx < meia * 0.3 else base, base, sombra))


def _pinta_fio(tela: Canvas, x: int, y0: int, y1: int, tons: tuple[str, str, str]) -> None:
    luz, base, sombra = tons
    for y in range(y0, y1):
        no_vao = ruido_fixo(x % LARGURA, y // 7, 8) > 0.72 and y > y0 + 4
        cor = luz if y < y0 + 2 else (sombra if no_vao else base)
        tela.set(x, y, COR[cor])
