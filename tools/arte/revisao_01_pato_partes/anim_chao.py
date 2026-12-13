"""Animacoes no chao: parado, correndo, andando, carregando a caixa (parado e correndo) e empurrando."""
from revisao_01_pato_partes.asas import ASAS
from revisao_01_pato_partes.cores import B, N
from revisao_01_pato_partes.pose import ANDAR, CORRIDA, FR, TR, P, base, pernas_ciclo


def parado():
    # Tres ciclos defasados, para que todo quadro tenha alguma parte em outra posicao:
    #  - respiracao (periodo 16): o corpo desce 1 px nos quadros 4-11 (joelho dobra);
    #  - aceno de cabeca (periodo 16, defasado 4): a cabeca desce 1 px nos quadros 8-15;
    #    juntos dao 4 blocos de 4 quadros com corpo/cabeca em alturas diferentes;
    #  - dentro de cada bloco a cauda (periodo 8) e a dobra da asa (periodo 4) passam por 4
    #    combinacoes que diferem 4 px ou mais entre si; piscada (palpebra #262b44) em 13-14.
    resp = [0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0]
    cab = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1]
    cau = ["n", "c", "cc", "c", "c", "n", "b", "c", "cc", "c", "n", "c", "c", "n", "b", "c"]
    asa = ["f0", "f2", "f3", "f4", "f3", "f4", "f2", "f1", "f3", "f4", "f0", "f2", "f1", "f4", "f2", "f3"]
    olh = ["o"] * 16
    olh[13] = "meio"
    olh[14] = "p"
    return [base(by=resp[i], hy=cab[i] - resp[i], cauda=cau[i], asa=asa[i], olho=olh[i],
                 pt=(5, 5, 14, FR), pf=(8, 8, 14, FR)) for i in range(N)]


def correndo():
    # duas passadas: cada perna faz o ciclo de 16 fases (a outra defasada 8); corpo desce 1 px no
    # contato, cabeca acompanha com 1 quadro de atraso, asa balanca em 4 posicoes, cauda sacode.
    bob = [0, 1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0]
    asas = ["f1", "f2", "f3", "f3", "f2", "f1", "f0", "f4", "f1", "f2", "f3", "f3", "f2", "f1", "f0", "f4"]
    caud = ["n", "n", "b", "b", "n", "c", "c", "n", "n", "n", "b", "b", "n", "c", "cc", "c"]
    out = []
    for i in range(N):
        pt, pf = pernas_ciclo(CORRIDA, i)
        hb = bob[(i - 1) % 16]
        out.append(P(by=bob[i], hy=max(0, hb - bob[i]), pt=pt, pf=pf, asa=asas[i], cauda=caud[i],
                     bico="f"))
    return out


def andando():
    # gingado de pato, bem diferente da corrida: corpo ereto (sem inclinar), passada curta, asa
    # parada. O corpo e a cabeca gingam 1 px para a frente e para tras com o passo (periodo 16:
    # o peso passa de um pe para o outro), a cabeca balanca para a frente e para tras como a de
    # um pato (periodo 8) e o corpo afunda 1 px na troca de pe (quadros 15-0 e 7-8).
    ginga = [0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0, -1, -1, -1, -1, 0]
    cab_x = [-1, -1, -1, -1, 0, 1, 0, -1] * 2  # recua devagar, da a bicada para a frente
    afunda = [1, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 1]
    caud = ["n", "c", "c", "n", "b", "b", "n", "n", "c", "cc", "cc", "c", "n", "b", "b", "n"]
    out = []
    for i in range(N):
        a = ANDAR[i]
        b = ANDAR[(i + 8) % 16]
        bx = ginga[i]
        # os pes apoiados ficam parados no chao: compensa o gingado do corpo
        pt = (5, 5 + a[0] - bx, a[1], a[2])
        pf = (8, 8 + b[0] - bx, b[1], b[2])
        out.append(P(bx=bx, by=afunda[i], hx=cab_x[i], pt=pt, pf=pf, asa="f0", cauda=caud[i]))
    return out


def _ponta_na_caixa(asa, by):
    """Com o corpo 1 px mais baixo, a ponta da asa estica 1 px para continuar na caixa (linha 0)."""
    if not by:
        return []
    x0, s = ASAS[asa][-6]
    return [(x0 + k, 0, B) for k, ch in enumerate(s) if ch == "B"]


def carregando_parado():
    # a caixa pesa: os joelhos dobram (o corpo desce 1 px num periodo de 8, pernas mais curtas);
    # as asas erguidas tremem 1 px de um lado para o outro num periodo de 4 (fora de fase com
    # os joelhos), a cauda sobe e desce num periodo de 16 e ha uma piscada em 10-11.
    joel = [0, 0, 1, 1, 1, 1, 0, 0] * 2
    asas = ["cima", "cima2", "cima_e", "cima_e2"] * 4
    cau = ["n", "c", "cc", "cc", "cc", "cc", "cc", "cc", "cc", "cc", "c", "n", "b", "b", "b", "b"]
    olh = ["o"] * 16
    olh[10], olh[11] = "meio", "p"
    out = []
    for i in range(N):
        out.append(P(by=joel[i], asa=asas[i], cauda=cau[i], olho=olh[i], pt=(5, 5, 14, FR),
                     pf=(8, 8, 14, FR), pre=_ponta_na_caixa(asas[i], joel[i])))
    return out


def carregando_correndo():
    bob = [0, 1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0]
    caud = ["n", "b", "b", "n", "c", "c", "n", "n", "n", "b", "b", "n", "c", "cc", "c", "n"]
    out = []
    for i in range(N):
        pt, pf = pernas_ciclo(CORRIDA, i)
        a = "cima" if (i // 2) % 2 == 0 else "cima2"
        p = P(by=bob[i], pt=pt, pf=pf, asa=a, cauda=caud[i])
        if bob[i]:
            p["pre"] = [(5, 0, B), (6, 0, B)] if a == "cima" else [(6, 0, B)]
        out.append(p)
    return out


def empurrando():
    # inclinado: corpo 1 px para a frente, cabeca baixa e a frente, asa esticada encostada na caixa
    # (x=15); passos curtos e lentos, olho apertado, a cauda sobe a cada empurrao.
    ciclo = [(1, 14, FR), (1, 14, FR), (0, 14, FR), (0, 14, FR), (-1, 14, FR), (-1, 14, FR),
             (-2, 14, FR), (-2, 13, TR), (-1, 13, TR), (-1, 13, FR), (0, 13, FR), (1, 13, FR),
             (2, 13, FR), (2, 14, FR), (2, 14, FR), (2, 14, FR)]
    bob = [0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0]
    caud = ["c", "cc", "cc", "c", "n", "n", "c", "c", "c", "cc", "cc", "c", "n", "n", "c", "c"]
    olh = ["esforco"] * 16
    olh[7] = olh[15] = "fechado"
    out = []
    for i in range(N):
        a = ciclo[i]
        b = ciclo[(i + 8) % 16]
        pt = (6, 6 + a[0], a[1], a[2])
        pf = (9, 9 + b[0], b[1], b[2])
        wing = {2: (7, "GGGGGBBB"), 3: (9, "GGBBBB")} if bob[i] == 0 else {2: (8, "GGGGBBB"), 3: (9, "GGBBB")}
        ASAS["_emp%d" % i] = wing
        out.append(P(bx=1, by=bob[i], hx=0, hy=2 - bob[i] + (1 if i in (4, 12) else 0), asa="_emp%d" % i,
                     pt=pt, pf=pf, cauda=caud[i], olho=olh[i], bico="f" if i % 8 else "m"))
    return out
