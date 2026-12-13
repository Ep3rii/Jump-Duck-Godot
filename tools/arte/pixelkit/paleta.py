"""Paleta Endesga 32: cores em hexadecimal, distancia de cor em OKLab e mapeamento das cores
de um desenho para a paleta preservando a rampa de luz e sombra."""
from __future__ import annotations

import math

Cor = tuple[int, ...]

ENDESGA32: list[tuple[int, int, int]] = [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in (
    "be4a2f d77643 ead4aa e4a672 b86f50 733e39 3e2731 a22633 e43b44 f77622 feae34 fee761 "
    "63c74d 3e8948 265c42 193c3e 124e89 0099db 2ce8f5 ffffff c0cbdc 8b9bb4 5a6988 3a4466 "
    "262b44 181425 ff0044 68386c b55088 f6757a e8b796 c28569").split()]
_COR_NA_PALETA_CACHE: dict[Cor, Cor] = {}
_PALETA_OKLAB: list | None = None


def hexc(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def rgba(cor) -> tuple[int, int, int, int]:
    """'3e2731' / '#3e2731' / (r, g, b) / (r, g, b, a) -> (r, g, b, 255)."""
    if isinstance(cor, str):
        return hexc(cor)
    return (int(cor[0]), int(cor[1]), int(cor[2]), 255)


def luminancia(c: Cor) -> float:
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def _linear(v: float) -> float:
    v = v / 255.0
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def oklab(c: Cor) -> tuple[float, float, float]:
    """Cor em OKLab (luminosidade L, eixos de cor a e b): distancias aqui seguem o olho."""
    r, g, b = (_linear(v) for v in c[:3])
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3.0)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3.0)
    s_ = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3.0)
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s_,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s_,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s_)


def _candidatas(c: Cor) -> list:
    """Cores da paleta da mais parecida para a menos (OKLab, o tom pesa o dobro da luz: um
    verde claro vira verde, nao cinza)."""
    global _PALETA_OKLAB
    if _PALETA_OKLAB is None:
        _PALETA_OKLAB = [(p, oklab(p)) for p in ENDESGA32]
    L, a, b = oklab(c)
    return sorted(_PALETA_OKLAB,
                  key=lambda q: (q[1][0] - L) ** 2 + 2.0 * ((q[1][1] - a) ** 2 + (q[1][2] - b) ** 2))


def na_paleta(c: Cor | None) -> Cor | None:
    """Cor mais proxima da Endesga 32."""
    if c is None:
        return None
    k = c[:3]
    r = _COR_NA_PALETA_CACHE.get(k)
    if r is None:
        r = _COR_NA_PALETA_CACHE[k] = _candidatas(k)[0][0] + (255,)
    return r


def _matiz_ok(c: Cor, cand: Cor) -> bool:
    """A candidata tem o mesmo matiz da cor (cores acinzentadas so aceitam cinzas)."""
    _, a1, b1 = oklab(c)
    _, a2, b2 = oklab(cand)
    c1, c2 = math.hypot(a1, b1), math.hypot(a2, b2)
    if c1 < 0.04:
        return c2 < 0.07
    if c2 < 0.03:
        return False
    d = abs(math.atan2(b1, a1) - math.atan2(b2, a2))
    return min(d, 2 * math.pi - d) < math.radians(35)


def mapa_paleta(cores: list[Cor], contagem: dict | None = None) -> dict[Cor, Cor]:
    """Mapeia as cores de UM desenho para a paleta preservando a rampa de luz e sombra: quando
    tons diferentes do mesmo material caem na mesma cor, o tom mais usado fica com ela e os
    outros vao para a vizinha da rampa (mais escura ou mais clara) DO MESMO MATIZ, para o
    volume nao sumir; sem vizinha boa, juntam."""
    cores = [c[:3] for c in cores]
    contagem = contagem or {}
    alvo = {c: na_paleta(c)[:3] for c in cores}
    grupos: dict[Cor, list[Cor]] = {}
    for c in cores:
        grupos.setdefault(alvo[c], []).append(c)
    usados = set(alvo.values())
    for destino, fontes in grupos.items():
        if len(fontes) >= 2:
            _separa_tons_do_grupo(destino, fontes, contagem, alvo, usados)
    return {c: alvo[c] + (255,) for c in cores}


def _separa_tons_do_grupo(destino: Cor, fontes: list[Cor], contagem: dict, alvo: dict,
                          usados: set) -> None:
    """O tom mais usado fica com 'destino'; os outros buscam vizinha na rampa (muda 'alvo')."""
    luz_destino = oklab(destino)[0]
    fica = max(fontes, key=lambda c: (contagem.get(c, 0), -abs(oklab(c)[0] - luz_destino)))
    luz_fica = oklab(fica)[0]
    for c in sorted(fontes, key=lambda c: abs(oklab(c)[0] - luz_fica)):
        luz_c = oklab(c)[0]
        if c == fica or abs(luz_c - luz_fica) < 0.05:
            continue
        vizinha = _vizinha_na_rampa(c, destino, luz_destino, luz_c < luz_fica, usados)
        if vizinha is not None:
            alvo[c] = vizinha
            usados.add(vizinha)


def _vizinha_na_rampa(c: Cor, destino: Cor, luz_destino: float, escuro: bool,
                      usados: set) -> Cor | None:
    for p, lab in _candidatas(c)[1:10]:
        if p in usados and p != destino:
            continue
        if not ((lab[0] < luz_destino - 0.03) if escuro else (lab[0] > luz_destino + 0.03)):
            continue
        if _matiz_ok(c, p):
            return p
    return None
