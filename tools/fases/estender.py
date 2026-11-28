"""Ajustes nas fases que nao sao geradas (gerar.py): fim estendido e entrada andando.
(Os portais de saida e de chegada sairam do jogo: a saida e a placa com seta e o pato entra
andando; a placa, a paisagem e o chao do fim ficam em tools/fases/mescla_fim.py.)
Idempotente: so estende quando a largura ainda e a ORIGINAL de antes da reforma. Ja aplicada nas cenas; para rodar de novo: python tools/fases/estender.py --refazer"""
import base64, re, struct, os, sys

if "--refazer" not in sys.argv:
    sys.exit("migracao ja aplicada; use --refazer")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EXTRA = 10  # colunas a mais no fim das fases de ceu aberto
# fase: (estende, portal da saida, portal de chegada)
AJUSTES = {
    "tutorial": (True, "portal_caminho", ""),
    "fase1": (True, "portal_lago", "portal_caminho"),
    "fase2": (True, "portal_pantano", "portal_lago"),
    "fase3": (True, "portal_torre", "portal_pantano"),
    "fase6": (False, "portal_vento", "portal_escadaria"),
    "fase7": (False, "portal_poco", "portal_vento"),
    "fase8": (False, "portal_topo", "portal_poco"),
}

def cells_of(s):
    m = re.search(r'tile_map_data = PackedByteArray\("([^"]+)"\)', s)
    b = base64.b64decode(m.group(1))
    cells = {}
    for i in range(2, len(b), 12):
        x, y, src, ax, ay, alt = struct.unpack("<hhHHHH", b[i:i + 12])
        cells[(x, y)] = (src, ax, ay, alt)
    return m, b[:2], cells

def pack(head, cells):
    b = bytearray(head)
    for (x, y), (src, ax, ay, alt) in sorted(cells.items()):
        b += struct.pack("<hhHHHH", x, y, src, ax, ay, alt)
    return base64.b64encode(bytes(b)).decode()

def node_body(s, name):
    m = re.search(r'(\[node name="%s"[^\]]*\]\n)((?:[^\[\n][^\n]*\n)*)' % name, s)
    return m

def set_prop(s, name, key, val):
    m = node_body(s, name)
    body = m.group(2)
    if re.search(r'^%s = ' % key, body, re.M):
        body = re.sub(r'^%s = .*$' % key, '%s = %s' % (key, val), body, flags=re.M)
    else:
        body = body.rstrip("\n") + "\n%s = %s\n" % (key, val)
    return s[:m.start(2)] + body + s[m.end(2):]

def get_vec(s, name, key):
    m = node_body(s, name)
    v = re.search(r'^%s = Vector2i?\(([-\d.]+), ([-\d.]+)\)' % key, m.group(2), re.M)
    return float(v.group(1)), float(v.group(2))

ORIGINAL = {"tutorial": 1792, "fase1": 2240, "fase2": 1792, "fase3": 1440}

for fase, (estende, saida, chegada) in AJUSTES.items():
    p = os.path.join(ROOT, "scenes", fase + ".tscn")
    s = open(p, encoding="utf-8").read()
    if estende and int(get_vec(s, "Level", "room_size")[0]) == ORIGINAL[fase]:
        w, h = get_vec(s, "Level", "room_size")
        w, h = int(w), int(h)
        m, head, cells = cells_of(s)
        last = w // 16 - 1
        col = {y: v for (x, y), v in cells.items() if x == last}
        for k in range(1, EXTRA + 1):
            for y, v in col.items():
                cells[(last + k, y)] = v
        s = s[:m.start(1)] + pack(head, cells) + s[m.end(1):]
        s = set_prop(s, "Level", "room_size", "Vector2i(%d, %d)" % (w + EXTRA * 16, h))
        px_, py_ = get_vec(s, "ParedeDir", "position")
        s = set_prop(s, "ParedeDir", "position", "Vector2(%d, %d)" % (px_ + EXTRA * 16, py_))
        tm = re.search(r'tiles_w = (\d+)', node_body(s, "Teto").group(2))
        if tm:
            s = set_prop(s, "Teto", "tiles_w", str(int(tm.group(1)) + EXTRA))
        sx, sy = get_vec(s, "Saida", "position")
        s = set_prop(s, "Saida", "position", "Vector2(%d, %d)" % (sx + (EXTRA - 2) * 16, sy))
        s = s.replace('[node name="Level"', '; # estendido: fim da fase com mais 10 colunas (tools/fases/estender.py)\n[node name="Level"', 1)
    if chegada:  # (o nome do portal antigo so marca que a fase tem entrada andando)
        s = set_prop(s, "Level", "entrada_andando", "true")
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print(fase, "ok", get_vec(s, "Saida", "position"), get_vec(s, "Level", "room_size"))
