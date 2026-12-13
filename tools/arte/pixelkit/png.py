"""PNG em Python puro (sem PIL): grava RGBA de 8 bits e le PNG de 8 bits (RGB, RGBA, cinza,
cinza+alfa ou paleta), sem entrelacamento. Pixels sao (r, g, b, a) ou None (transparente)."""
from __future__ import annotations

import struct
import zlib
from itertools import product

ASSINATURA_PNG = b"\x89PNG\r\n\x1a\n"
# bytes por pixel de cada tipo de cor do PNG (6 RGBA, 2 RGB, 3 paleta, 0 cinza, 4 cinza+alfa)
_BYTES_POR_PIXEL = {6: 4, 2: 3, 3: 1, 0: 1, 4: 2}


def _bytes_do_pixel(c) -> bytes:
    if c is None:
        return b"\x00\x00\x00\x00"
    if len(c) == 4:
        return bytes(c[:4])
    return bytes(c) + b"\xff"


def _bloco(tipo: bytes, dados: bytes) -> bytes:
    return struct.pack(">I", len(dados)) + tipo + dados + struct.pack(">I", zlib.crc32(tipo + dados) & 0xffffffff)


def escreve_png(path: str, px: list[list], w: int, h: int) -> None:
    """Grava a grade 'px' (linhas de pixels) como PNG RGBA de 8 bits."""
    raw = bytearray()
    for row in px:
        raw.append(0)
        raw += b"".join(_bytes_do_pixel(c) for c in row)
    png = ASSINATURA_PNG + _bloco(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
    png += _bloco(b"IDAT", zlib.compress(bytes(raw), 9)) + _bloco(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def _le_blocos(data: bytes) -> dict:
    """Cabecalho, paleta, transparencia e dados comprimidos do PNG."""
    pos = 8
    info = {"w": 0, "h": 0, "ctype": 6, "palette": None, "trns": None, "idat": b""}
    while pos < len(data):
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        typ = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + ln]
        if typ == b"IHDR":
            info["w"], info["h"], depth, info["ctype"], _, _, inter = struct.unpack(">IIBBBBB", body)
            assert depth == 8 and inter == 0, "so PNG de 8 bits sem entrelacamento"
        elif typ == b"PLTE":
            info["palette"] = [tuple(body[i:i + 3]) for i in range(0, len(body), 3)]
        elif typ == b"tRNS":
            info["trns"] = body
        elif typ == b"IDAT":
            info["idat"] += body
        pos += 12 + ln
    return info


def _paeth(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    return a if pa <= pb and pa <= pc else (b if pb <= pc else c)


def _desfiltra_linha(filtro: int, line: bytearray, prev: bytearray, bpp: int) -> None:
    """Desfaz o filtro PNG da linha (no lugar), usando a linha anterior ja desfiltrada."""
    for x in range(len(line)):
        a = line[x - bpp] if x >= bpp else 0
        b = prev[x]
        c = prev[x - bpp] if x >= bpp else 0
        if filtro == 1:
            line[x] = (line[x] + a) & 255
        elif filtro == 2:
            line[x] = (line[x] + b) & 255
        elif filtro == 3:
            line[x] = (line[x] + ((a + b) >> 1)) & 255
        elif filtro == 4:
            line[x] = (line[x] + _paeth(a, b, c)) & 255


def _linhas_desfiltradas(raw: bytes, h: int, stride: int, bpp: int) -> list[bytearray]:
    rows = []
    prev = bytearray(stride)
    i = 0
    for _ in range(h):
        line = bytearray(raw[i + 1:i + 1 + stride])
        _desfiltra_linha(raw[i], line, prev, bpp)
        i += 1 + stride
        rows.append(line)
        prev = line
    return rows


def _rgba_do_pixel(row: bytearray, x: int, info: dict) -> tuple[int, int, int, int]:
    ctype = info["ctype"]
    if ctype == 6:
        return tuple(row[x * 4:x * 4 + 4])
    if ctype == 2:
        r, g, b = row[x * 3:x * 3 + 3]
        return r, g, b, 255
    if ctype == 3:
        idx = row[x]
        r, g, b = info["palette"][idx]
        trns = info["trns"]
        return r, g, b, (trns[idx] if trns and idx < len(trns) else 255)
    if ctype == 4:
        return row[x * 2], row[x * 2], row[x * 2], row[x * 2 + 1]
    return row[x], row[x], row[x], 255


def decodifica_png(data: bytes) -> tuple[int, int, list[list]]:
    """(largura, altura, linhas de pixels); alfa > 127 vira opaco, o resto None."""
    assert data[:8] == ASSINATURA_PNG, "nao e PNG"
    info = _le_blocos(data)
    w, h = info["w"], info["h"]
    bpp = _BYTES_POR_PIXEL[info["ctype"]]
    rows = _linhas_desfiltradas(zlib.decompress(info["idat"]), h, w * bpp, bpp)
    px = [[None] * w for _ in range(h)]
    for y, x in product(range(h), range(w)):
        r, g, b, al = _rgba_do_pixel(rows[y], x, info)
        if al > 127:
            px[y][x] = (r, g, b, 255)
    return w, h, px
