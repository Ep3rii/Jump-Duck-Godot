"""Animacoes da Pata (16 quadros cada): parada, andando, feliz, agarrada, recebe e pulo alegre;
a tira da Pata e a soma delas (96 quadros)."""
from revisao_08_cutscene_partes.cores import PE, PE_E
from revisao_08_cutscene_partes.grade import N
from revisao_08_cutscene_partes.pata import pata, pernas_passo, pernas_pose


def parada():
    """16 quadros: respiracao de 1 px (a cabeca desce e o peito estufa), a cauda abana, as fitas
    do laco balancam ao vento e uma piscada."""
    q = []
    for i in range(N):
        resp = 1 if 5 <= i <= 10 else 0
        cauda = [0, 0, 1, 1, 2, 1, 0, 0, 0, 0, -1, -1, 0, 0, 3, 1][i]
        fita = [0, 1, 4, 4, 3, 4, 0, 1, 1, 2, 2, 1, 1, 0, 4, 1][i]
        laco = [0, 0, 0, 1, 1, 0, 0, 0, 2, 2, 0, 0, 0, 0, 1, 0][i]
        olho = {12: "meio", 13: "fechado"}.get(i, "aberto")
        q.append(pata(head_dy=resp, cauda=cauda, fita=fita, laco=laco, olho=olho,
                      peito=1 if resp and i in (6, 7, 8, 9) else 0))
    return q


def andando():
    q = []
    for i in range(N):
        f = i / N
        bob = 1 if (i % 8) in (2, 3, 4) else 0  # o corpo desce no apoio de cada pe
        nod = 1 if (i % 8) in (3, 4, 5) else 0  # e a cabeca vem atras (gingado)
        cauda = [1, 1, 0, -1, -1, 0, 1, 1, 3, 3, 0, -1, -1, 0, 3, 3][i]
        fita = [3, 4, 0, 1, 2, 0, 4, 3, 3, 4, 0, 1, 2, 1, 4, 3][i]
        q.append(pata(body_dy=bob, head_dy=nod - bob if nod >= bob else 0, cauda=cauda, fita=fita,
                      laco=[0, 1, 1, 0, 0, 2, 2, 0][i % 8], pernas=pernas_passo(f, bob),
                      olho="meio" if i == 11 else "aberto"))
    return q


# feliz: pulinhos no lugar (o jogo sobe o quadro pela tabela SALTO_FELIZ), asas batendo
FELIZ = [  # (body_dy, asa, pernas, olho, laco, fita)
    (1, "dobrada", "agacha", "feliz", 0, 0),
    (1, "baixa", "agacha", "feliz", 3, 1),
    (0, "meia", "estica", "feliz", 3, 1),
    (0, "aberta", "estica", "feliz", 2, 2),
    (0, "alta", "recolhe", "feliz", 2, None),
    (0, "muito", "recolhe", "aberto", 1, None),
    (0, "alta", "recolhe", "aberto", 1, None),
    (0, "aberta", "estica", "aberto", 0, 3),
    (0, "meia", "estica", "feliz", 0, 4),
    (1, "baixa", "agacha", "feliz", 3, 0),
    (1, "dobrada", "agacha2", "feliz", 3, 1),
    (0, "meia", "estica2", "feliz", 3, 2),
    (0, "alta", "recolhe2", "feliz", 2, None),
    (0, "muito", "recolhe2", "feliz", 1, None),
    (0, "aberta", "estica2", "aberto", 0, 3),
    (0, "baixa", "estica", "meio", 0, 4),
]
SALTO_FELIZ = [0, 0, 1, 2, 4, 5, 4, 2, 1, 0, 0, 1, 3, 4, 2, 0]  # px para cima, por quadro


def feliz():
    q = []
    for bdy, asa, pern, olho, laco, fita in FELIZ:
        q.append(pata(body_dy=bdy, asa=asa, pernas=pernas_pose(pern, bdy), olho=olho, laco=laco,
                      fita=fita, cauda=1 if bdy == 0 else 2))
    return q


def agarrada():
    """Pendurada pelas costas: pes balancando (chutando um de cada vez), asas se debatendo,
    bico aberto gritando e o olho apertado; o corpo balanca 1 px como um pendulo."""
    asas = ["alta", "muito", "alta", "aberta", "meia", "baixa", "meia", "aberta"]
    q = []
    for i in range(N):
        kick = [(0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0), (1, 1)][i % 8]
        balanca = [0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0][i]
        pern = [(5, 12, kick[0], 13, PE_E, True), (8, 12, kick[1], 13, PE, True)]
        olho = "aperta" if i % 4 in (0, 1) else "susto"
        q.append(pata(head_dy=balanca, asa=asas[i % 8], asa_dx=0, pernas=pern, olho=olho,
                      aberto=(i % 4) in (0, 1, 2), laco=3 if i % 2 else 1, fita=[3, 4, 2, 1][i % 4],
                      cauda=[-1, 0, 1, 2][i // 4], sem_bochecha=True))
    return q


def recebe():
    """Estende as asas para a frente e abraca o buque (que o jogo desenha na frente dela); os 8
    ultimos quadros sao o abraco balancando (o jogo repete 8..15 enquanto ela segura)."""
    seq = [  # (asa, olho, head_dx, head_dy, body_dy, cauda, fita)
        ("dobrada", "aberto", 0, 0, 0, 0, 0),
        ("meia", "susto", 0, 0, 0, 1, 1),
        ("frente", "susto", 0, 0, 0, 1, 2),
        ("frente2", "aberto", 1, 0, 0, 2, 2),
        ("frente2", "feliz", 1, 0, 0, 2, 1),
        ("abraco", "feliz", 0, 0, 0, 1, 0),
        ("abraco2", "feliz", 0, 1, 0, 1, 0),
        ("abraco2", "fechado", 0, 1, 1, 0, 0),
        ("abraco2", "fechado", 0, 1, 0, 0, 4),
        ("abraco2", "fechado", -1, 1, 0, 1, 3),
        ("abraco", "fechado", -1, 1, 0, 2, 4),
        ("abraco", "feliz", -1, 0, 0, 1, 0),
        ("abraco", "feliz", 0, 0, 0, 0, 1),
        ("abraco2", "feliz", 0, 0, 0, -1, 2),
        ("abraco2", "fechado", 0, 1, 0, -1, 1),
        ("abraco2", "fechado", -1, 1, 1, 0, 0),
    ]
    q = []
    for asa, olho, hdx, hdy, bdy, cauda, fita in seq:
        q.append(pata(asa=asa, olho=olho, head_dx=hdx, head_dy=hdy, body_dy=bdy, cauda=cauda,
                      fita=fita, laco=1 if fita in (3, 4) else 0,
                      pernas=None if bdy == 0 else pernas_pose("agacha", bdy)))
    return q


# pulo alegre: agacha, sobe esticada, encolhe no alto com as asas para cima, desce abrindo as
# asas e amortece. O jogo sobe o quadro pela tabela SALTO_PULO.
PULO = [  # (body_dy, head_dy, asa, pernas, olho, laco, fita, aberto)
    (0, 0, None, "chao", "aberto", 0, 0, False),
    (1, 0, "dobrada", "agacha", "aberto", 0, 1, False),
    (2, 0, "baixa", "agacha", "fechado", 3, 1, False),
    (1, 0, "baixa", "agacha2", "fechado", 3, 0, False),
    (0, 0, "aberta", "estica", "feliz", 2, 2, True),
    (0, 0, "alta", "estica2", "feliz", 2, None, True),
    (0, 0, "muito", "recolhe", "feliz", 1, None, True),
    (0, 0, "muito", "recolhe2", "feliz", 1, None, False),
    (0, 0, "alta", "recolhe2", "feliz", 1, None, False),
    (0, 1, "alta", "recolhe", "aberto", 0, 3, False),
    (0, 1, "aberta", "estica", "aberto", 0, 3, False),
    (0, 0, "meia", "estica2", "aberto", 0, 4, False),
    (0, 0, "baixa", "estica", "aberto", 3, 1, False),
    (2, 0, "dobrada", "agacha", "fechado", 3, 1, False),
    (1, 0, "dobrada", "agacha2", "feliz", 3, 0, False),
    (0, 1, None, "chao", "feliz", 0, 0, False),
]
SALTO_PULO = [0, 0, 0, 0, 2, 5, 8, 10, 10, 9, 7, 4, 1, 0, 0, 0]


def pulo_alegre():
    q = []
    for bdy, hdy, asa, pern, olho, laco, fita, aberto in PULO:
        q.append(pata(body_dy=bdy if bdy < 2 else 1, head_dy=hdy + (1 if bdy == 2 else 0),
                      asa=asa, pernas=pernas_pose(pern, min(bdy, 1)), olho=olho, laco=laco,
                      fita=fita, aberto=aberto, cauda=2 if bdy == 0 and asa else (1 if bdy else 0)))
    return q


def pata_tira():
    return parada() + andando() + feliz() + agarrada() + recebe() + pulo_alegre()
