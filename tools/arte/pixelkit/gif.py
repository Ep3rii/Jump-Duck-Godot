"""GIF animado em Python puro (previas das tiras em tools/arte/saida/)."""
from __future__ import annotations

import struct
from itertools import product

LIMITE_TABELA_LZW = 4096  # o GIF limita os codigos a 12 bits


def save_gif(path, frames, delay_cs=10, scale=1, bg=(255, 255, 255)):
    """GIF animado (laco infinito) a partir de Canvases do mesmo tamanho. delay_cs = centesimos
    de segundo por quadro. Transparente vira 'bg'. Ate 255 cores."""
    w, h = frames[0].w * scale, frames[0].h * scale
    pal = [bg]
    idx_frames = [_indices_do_quadro(fr, w, h, scale, bg, pal) for fr in frames]
    bits = max(2, (len(pal) - 1).bit_length())
    size = 1 << bits
    pal += [(0, 0, 0)] * (size - len(pal))
    out = bytearray(b"GIF89a")
    out += struct.pack("<HHBBB", w, h, 0x80 | ((bits - 1) << 4) | (bits - 1), 0, 0)
    for c in pal:
        out += bytes(c)
    out += b"\x21\xff\x0bNETSCAPE2.0\x03\x01\x00\x00\x00"
    for idx in idx_frames:
        out += b"\x21\xf9\x04\x00" + struct.pack("<H", delay_cs) + b"\x00\x00"
        out += b"\x2c" + struct.pack("<HHHHB", 0, 0, w, h, 0)
        out += bytes([bits])
        out += blocos_de_255(codifica_lzw(idx, bits))
        out += b"\x00"
    out += b"\x3b"
    with open(path, "wb") as f:
        f.write(out)


def _indices_do_quadro(fr, w, h, scale, bg, pal) -> list[int]:
    """Indices na paleta de cada pixel do quadro ampliado; cores novas entram em 'pal'."""
    idx = []
    for y, x in product(range(h), range(w)):
        c = fr.px[y // scale][x // scale]
        rgb = bg if c is None else tuple(c[:3])
        if rgb not in pal:
            pal.append(rgb)
        idx.append(pal.index(rgb))
    return idx


def blocos_de_255(data: bytes) -> bytes:
    """Sub-blocos do GIF: cada um com o tamanho (ate 255) na frente."""
    out = bytearray()
    for i in range(0, len(data), 255):
        chunk = data[i:i + 255]
        out += bytes([len(chunk)]) + chunk
    return bytes(out)


class _EscritorDeBits:
    """Junta codigos de tamanho variavel em bytes, bit menos significativo primeiro (GIF)."""

    def __init__(self, tamanho_codigo: int):
        self.saida = bytearray()
        self.buffer = 0
        self.bits = 0
        self.tamanho_codigo = tamanho_codigo

    def emite(self, codigo: int) -> None:
        self.buffer |= codigo << self.bits
        self.bits += self.tamanho_codigo
        while self.bits >= 8:
            self.saida.append(self.buffer & 255)
            self.buffer >>= 8
            self.bits -= 8

    def termina(self) -> bytes:
        if self.bits:
            self.saida.append(self.buffer & 255)
        return bytes(self.saida)


def _tabela_inicial(clear: int) -> dict:
    return {(i,): i for i in range(clear)}


def _tamanho_apos_entrada(proximo: int, tamanho: int) -> int:
    if proximo - 1 == (1 << tamanho) and tamanho < 12:
        return tamanho + 1
    return tamanho


def codifica_lzw(indices, min_bits: int) -> bytes:
    """Compressao LZW do GIF (com codigo de limpeza quando a tabela enche)."""
    clear = 1 << min_bits
    eoi = clear + 1
    escritor = _EscritorDeBits(min_bits + 1)
    table = _tabela_inicial(clear)
    nxt = eoi + 1
    escritor.emite(clear)
    w = ()
    for k in indices:
        wk = w + (k,)
        if wk in table:
            w = wk
            continue
        escritor.emite(table[w])
        if nxt < LIMITE_TABELA_LZW:
            table[wk] = nxt
            nxt += 1
            escritor.tamanho_codigo = _tamanho_apos_entrada(nxt, escritor.tamanho_codigo)
        else:
            escritor.emite(clear)
            table = _tabela_inicial(clear)
            nxt = eoi + 1
            escritor.tamanho_codigo = min_bits + 1
        w = (k,)
    if w:
        escritor.emite(table[w])
    escritor.emite(eoi)
    return escritor.termina()
