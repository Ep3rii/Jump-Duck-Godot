"""Curva de dificuldade (reforma da torre): mais inimigos nas fases 7 a 9 (fase6..fase8) e
escadas de grama na fazenda e no caminho. Idempotente (nomes fixos). Ja aplicada nas cenas; para rodar de novo: python tools/fases/inimigos_extra.py --refazer"""
import base64, os, re, struct, sys

if "--refazer" not in sys.argv:
    sys.exit("migracao ja aplicada; use --refazer")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

EXTRA = {
    # fase: [(tipo, nome, x, y)]
    "fase6": [("gaviaozinho", "GaviaoExtra1", 328, 664), ("aguia", "AguiaExtra1", 360, 488),
              ("gaviaozinho", "GaviaoExtra2", 232, 136)],
    "fase7": [("aguia", "AguiaExtra1", 200, 760), ("gaviaozinho", "GaviaoExtra1", 120, 408),
              ("gaviaozinho", "GaviaoExtra2", 296, 184)],
    "fase8": [("aguia", "AguiaExtra1", 600, 72), ("gaviaozinho", "GaviaoExtra1", 152, 296),
              ("gaviaozinho", "GaviaoExtra2", 520, 456), ("gaviaozinho", "GaviaoExtra3", 680, 280)],
}
ESCADAS = {"tutorial": [(11, 18, (0, 9)), (16, 18, (1, 9))], "fase1": [(69, 16, (0, 9))]}


def ext_id(s, tipo):
    m = re.search(r'\[ext_resource type="PackedScene"(?: uid="[^"]*")? path="res://scenes/%s\.tscn" id="([^"]+)"\]' % tipo, s)
    if m:
        return s, m.group(1)
    novo = "90_%s" % tipo
    linha = '[ext_resource type="PackedScene" path="res://scenes/%s.tscn" id="%s"]\n' % (tipo, novo)
    i = s.index("\n[node ")
    return s[:i] + "\n" + linha.rstrip("\n") + s[i:], novo


for fase, lista in EXTRA.items():
    p = os.path.join(ROOT, "scenes", fase + ".tscn")
    s = open(p, encoding="utf-8").read()
    for tipo, nome, x, y in lista:
        if '[node name="%s"' % nome in s:
            continue
        s, rid = ext_id(s, tipo)
        bloco = '\n[node name="%s" type="Node2D" parent="Entidades" instance=ExtResource("%s")]\nposition = Vector2(%d, %d)\n' % (nome, rid, x, y)
        i = s.index('[node name="Dicas"')
        s = s[:i] + bloco.lstrip("\n") + "\n" + s[i:]
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print(fase, "inimigos ok")

for fase, lista in ESCADAS.items():
    p = os.path.join(ROOT, "scenes", fase + ".tscn")
    s = open(p, encoding="utf-8").read()
    m = re.search(r'tile_map_data = PackedByteArray\("([^"]+)"\)', s)
    b = base64.b64decode(m.group(1))
    cells = {}
    for i in range(2, len(b), 12):
        x, y, src, ax, ay, alt = struct.unpack("<hhHHHH", b[i:i + 12])
        cells[(x, y)] = (src, ax, ay, alt)
    for x, y, (ax, ay) in lista:
        cells[(x, y)] = (0, ax, ay, 0)
    out = bytearray(b[:2])
    for (x, y), v in sorted(cells.items()):
        out += struct.pack("<hhHHHH", x, y, *v)
    s = s[:m.start(1)] + base64.b64encode(bytes(out)).decode() + s[m.end(1):]
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print(fase, "escadas ok")
