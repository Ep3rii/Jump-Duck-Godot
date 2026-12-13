"""Utilitarios para ler e mexer nas cenas .tscn das fases feitas a mao (sem o Godot).

  python tools/fases/cena_util.py <fase> [col0 col1]   mostra o Terreno (e o TerrenoSeguinte)
                                                       em texto, das colunas col0 a col1

Usado por tools/fases/mescla_fim.py (placa de saida, entrada andando, paisagem e chao do fim).
Formato do tile_map_data (Godot 4): 2 bytes de cabecalho e 12 bytes por celula
(x, y: int16; fonte, atlas x, atlas y, alternativo: uint16).
"""
import base64
import os
import re
import struct
import sys

NL = chr(10)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def caminho(fase):
    return os.path.join(ROOT, "scenes", fase + ".tscn")


def ler(fase):
    return open(caminho(fase), encoding="utf-8").read()


def gravar(fase, s):
    """Grava mantendo o fim de linha que o arquivo ja tinha."""
    crlf = b"\r\n" in open(caminho(fase), "rb").read(4096)
    open(caminho(fase), "w", encoding="utf-8", newline="\r\n" if crlf else "\n").write(s)


def corpo(s, nome):
    """Match do no 'nome' (cabecalho em group 1, propriedades em group 2) ou None."""
    return re.search(r'(\[node name="%s"[^\n]*\]\n)((?:[^\[\n][^\n]*\n|\n(?!\[))*)' % re.escape(nome), s)


def celulas(s, nome="Terreno"):
    m = corpo(s, nome)
    if m is None:
        return None, None, {}
    d = re.search(r'tile_map_data = PackedByteArray\("([^"]*)"\)', m.group(2))
    b = base64.b64decode(d.group(1)) if d else b"\x00\x00"
    cells = {}
    for i in range(2, len(b), 12):
        x, y, src, ax, ay, alt = struct.unpack("<hhHHHH", b[i:i + 12])
        cells[(x, y)] = (src, ax, ay, alt)
    return m, b[:2] if len(b) >= 2 else b"\x00\x00", cells


def empacota(head, cells):
    b = bytearray(head)
    for (x, y), (src, ax, ay, alt) in cells.items():  # mantem a ordem lida (diff pequeno)
        b += struct.pack("<hhHHHH", x, y, src, ax, ay, alt)
    return base64.b64encode(bytes(b)).decode()


def troca_celulas(s, nome, head, cells):
    m = corpo(s, nome)
    body = m.group(2)
    dado = 'tile_map_data = PackedByteArray("%s")' % empacota(head, cells)
    if "tile_map_data = " in body:
        body = re.sub(r'tile_map_data = PackedByteArray\("[^"]*"\)', dado, body)
    else:
        body = dado + "\n" + body
    return s[:m.start(2)] + body + s[m.end(2):]


def prop(s, nome, chave):
    m = corpo(s, nome)
    if m is None:
        return None
    v = re.search(r'^%s = (.*)$' % re.escape(chave), m.group(2), re.M)
    return v.group(1) if v else None


def poe_prop(s, nome, chave, valor):
    m = corpo(s, nome)
    body = m.group(2)
    if re.search(r'^%s = ' % re.escape(chave), body, re.M):
        body = re.sub(r'^%s = .*$' % re.escape(chave), '%s = %s' % (chave, valor), body, flags=re.M)
    else:
        body = body.rstrip("\n") + "\n%s = %s\n" % (chave, valor)
    return s[:m.start(2)] + body + s[m.end(2):]


def tira_prop(s, nome, chave):
    m = corpo(s, nome)
    if m is None:
        return s
    body = re.sub(r'^%s = .*\n' % re.escape(chave), "", m.group(2), flags=re.M)
    return s[:m.start(2)] + body + s[m.end(2):]


def tira_no(s, nome):
    m = corpo(s, nome)
    if m is None:
        return s
    resto = s[m.end(2):]
    if resto.startswith(NL) and s[:m.start(1)].endswith(NL + NL):
        resto = resto[1:]  # nao deixa duas linhas em branco
    return s[:m.start(1)] + resto


def vec(txt):
    v = re.match(r'Vector2i?\(([-\d.]+), ([-\d.]+)\)', txt)
    return float(v.group(1)), float(v.group(2))


def mostra(fase, c0=None, c1=None):
    s = ler(fase)
    _, _, cells = celulas(s)
    _, _, seg = celulas(s, "TerrenoSeguinte")
    w, h = vec(prop(s, "Level", "room_size"))
    cols, rows = int(w // 16), int(h // 16)
    c0 = 0 if c0 is None else c0
    c1 = cols - 1 if c1 is None else c1
    print("%s  sala %dx%d  colunas %d..%d" % (fase, w, h, c0, c1))
    for y in range(rows):
        linha = "".join(_simbolo(x, y, cells, seg) for x in range(c0, c1 + 1))
        print("%3d %s" % (y, linha))


def _simbolo(x, y, cells, seg):
    """Letra da celula: s = TerrenoSeguinte; no Terreno, a linha do atlas (= / f t, # o resto)."""
    if (x, y) in seg:
        return "s"
    if (x, y) in cells:
        return {8: "=", 9: "/", 10: "f", 11: "t"}.get(cells[(x, y)][2], "#")
    return "."


if __name__ == "__main__":
    a = sys.argv[1:]
    mostra(a[0], *(int(v) for v in a[1:3]))
