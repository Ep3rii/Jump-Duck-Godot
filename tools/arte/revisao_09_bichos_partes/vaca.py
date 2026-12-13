"""Vaca (32x24) montada por partes: corpo malhado, cabeca (chifre, orelha, boca), pescoco,
pernas e o rabo com tufo (tracos sem contorno)."""
from revisao_09_bichos_partes.grade import carimba, fecha, liga, nova, pontos
from revisao_09_bichos_partes.vaca_pernas import vac_pernas

LARGURA, ALTURA = 32, 24

# b couro branco (rampa), s mancha (rampa), H chifre, k orelha, p focinho (rampa), n narina,
# c rabo e t tufo (tracos sem contorno), u ubre, l/d pernas, h casco, O risco, e olho,
# z palpebra, o branco do olho, m boca, g capim
VAC_CORES = {
    "b": ("ffffff", "ffffff", "c0cbdc"), "s": ("3a4466", "262b44", "262b44"), "H": "e4a672",
    "k": "e8b796", "p": ("e8b796", "f6757a", "f6757a"), "n": "b55088", "c": "262b44",
    "t": "262b44", "u": "f6757a", "l": ("ffffff", "c0cbdc", "8b9bb4"), "d": "8b9bb4",
    "h": "3e2731", "O": "181425", "e": "181425", "z": "c0cbdc", "o": "ffffff", "m": "b55088",
    "g": ("63c74d", "3e8948", "265c42"), "x": "ffffff",
}
VAC_CORPO = [  # origem (4, 7)
    ".bbbbbbbbbbbbbbbbbb...",
    "bbbbsssbbbbbbbbbbbbbb.",
    "bbbsssssbbbbbbssbbbbbb",
    "bbbsssssbbbbbsssbbbbbb",
    "bbbbsssbbbbbbbsbbbbbbb",
    "bbbbbbbbbbbbbbbbbbbbbb",
    "bbbbbbbbbbbbbbbbbbbbbb",
    "bbbbbbbbbbbbbbbbbbbbbb",
    ".bbbbbbbbbbbbbbbbbbbb.",
    "..bbbbbuubbbbbbbbbbb..",
]
VAC_MANCHAS = [None, [(15, 2), (14, 3), (14, 4)]]  # variante: mancha da barriga "respira"


def vac_cabeca(boca="f", olho="e", orelha=0):
    rows = [  # origem = canto do chifre; 9x10
        "...H.....",
        "...HH....",
        "..bbbbb..",
        "kkbbbbbb.",
        "..bbbebb.",
        "..bbbbbb.",
        "..bbbbbppp",
        "..bbbbpppp",
        "..bbbbppnp",
        "...bb.pppp",
    ]
    rows = [r.ljust(10, ".") for r in rows]
    if olho == "z":
        rows[4] = "..bbbzbb.."
    elif olho == "o":
        rows[3] = "kkbbbobb.."
        rows[4] = "..bbbebb.."
    if orelha == 1:   # orelha para cima
        rows[2] = "k.bbbbb..."
        rows[3] = ".kbbbbbb.."
        if olho == "o":
            rows[3] = ".kbbbobb.."
    elif orelha == 2:  # orelha caida
        rows[3] = "..bbbbbb.."
        rows[4] = "kkbbbebb.." if olho != "z" else "kkbbbzbb.."
    if boca == "m":
        rows[9] = "...bb.ppp."
    elif boca == "a":  # queixo desce
        rows[8] = "..bbbbppnp"
        rows[9] = "...bbm...."
        rows.append("...bbppp..")
    elif boca == "c":  # mastigando de lado
        rows[9] = "...bb..ppp"
    return rows


def vac_rabo(fase):
    """Rabo (traco c) saindo do alto da anca e tufo (t); 8 posicoes de balanco."""
    R = {
        0: ([(3, 8), (2, 9)] + [(1, y) for y in range(10, 16)], [(0, 16), (1, 16), (2, 16), (0, 17), (1, 17), (2, 17), (1, 18)]),
        1: ([(3, 8), (2, 9), (1, 10), (1, 11), (1, 12)] + [(0, y) for y in range(13, 16)], [(0, 16), (1, 16), (0, 17), (1, 17)]),
        2: ([(3, 8), (2, 9), (1, 10), (1, 11), (1, 12), (1, 13)], [(0, 14), (0, 15), (1, 14), (1, 15), (2, 15)]),
        3: ([(3, 8), (2, 9), (2, 10)] + [(2, y) for y in range(11, 16)], [(1, 16), (2, 16), (3, 16), (2, 17), (3, 17), (2, 18)]),
        4: ([(3, 8), (2, 8), (1, 9), (0, 10), (0, 11)], [(0, 12), (1, 12), (0, 13), (1, 13), (0, 14)]),
        5: ([(3, 8), (2, 9), (1, 10), (1, 11)] + [(0, y) for y in range(12, 15)], [(0, 15), (1, 15), (0, 16), (1, 16), (1, 17)]),
        6: ([(3, 8), (3, 9), (2, 10)] + [(2, y) for y in range(11, 17)], [(1, 17), (2, 17), (3, 17), (2, 18), (3, 18)]),
        7: ([(3, 8), (2, 9)] + [(1, y) for y in range(10, 15)], [(0, 15), (1, 15), (2, 15), (1, 16), (2, 16), (1, 17)]),
    }
    return R[fase]


def _atras_do_corpo(g, ch, x, y):
    return ch in "Hk" and 0 <= y < ALTURA and 0 <= x < LARGURA and g[y][x] != "."


def _esconde_atras_do_corpo(g, cab, hxx, hyy):
    """Pastando: chifre e orelha que caem sobre o corpo ficam escondidos atras dele."""
    for dy, row in enumerate(cab):
        cab[dy] = "".join("." if _atras_do_corpo(g, ch, hxx + dx, hyy + dy) else ch
                          for dx, ch in enumerate(row))


def _traco_sem_contorno(g, pts, ch):
    """Rabo e tufo sao tracos sem contorno: desenhados por cima no fim (render 'linhas')."""
    for x, y in pts:
        if 0 <= y < ALTURA and 0 <= x < LARGURA and g[y][x] == ".":
            g[y][x] = ch


def _vac_cabeca_e_pescoco(g, ox, oy, hxx, hyy, cab):
    carimba(g, hxx, hyy, cab)
    for y in range(oy, hyy + 6):  # cangote quando levanta
        pontos(g, [(hxx + 1, y), (hxx + 2, y), (hxx + 3, y)], "b", True)
    for y in range(oy + 2, hyy + 6):  # pescoco quando abaixa (pastando)
        pontos(g, [(x, y) for x in range(ox + 19, hxx + 5)], "b", True)


def vaca(by=0, hx=0, hy=0, boca="f", olho="e", orelha=0, rabo=0, mancha=0, pernas="pe",
         eric=False, bx=0, capim=False):
    g = nova(LARGURA, ALTURA)
    ox, oy = 4 + bx, 7 + by
    carimba(g, ox, oy, VAC_CORPO)
    if VAC_MANCHAS[mancha]:
        pontos(g, [(ox + x, oy + y) for x, y in VAC_MANCHAS[mancha]], "s")
    if eric:
        pontos(g, [(ox + 3, oy - 1), (ox + 8, oy - 1), (ox + 13, oy - 1)], "x", True)
    hxx, hyy = min(20 + bx + hx, 21), 3 + by + hy  # focinho ate a coluna 30
    cab = vac_cabeca(boca, olho, orelha)
    if hy >= 3:
        _esconde_atras_do_corpo(g, cab, hxx, hyy)
    _vac_cabeca_e_pescoco(g, ox, oy, hxx, hyy, cab)
    if capim:
        pontos(g, [(hxx + 9, hyy + 8), (hxx + 9, hyy + 9), (hxx + 8, hyy + 10)], "g")
    rabo_pts, tufo = vac_rabo(rabo)
    rabo_pts = liga([(x + bx, y + by) for x, y in rabo_pts])
    tufo = [(x + bx, y + by) for x, y in tufo]
    vac_pernas(g, pernas, bx, oy)
    _traco_sem_contorno(g, rabo_pts, "c")
    _traco_sem_contorno(g, tufo, "t")
    return fecha(g)
