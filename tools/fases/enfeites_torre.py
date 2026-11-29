"""Enfeites da torre (decoracao.gd tipos 24..36, lote revisao_34_torre_decor.py) espalhados
pelas fases verticais (fase6 A ESCADARIA e fase7 VENTO FORTE) por regras, sem cobrir caminho,
itens, inimigos, placas, tochas nem vento (Fase.decor_erro, gerar.py).

Chame DEPOIS de f.tochas_auto() (as tochas ficam onde ficavam; os enfeites desviam delas).
Cada funcao recebe 'regiao' = (x0, y0, x1, y1) em px e so poe pecas dentro dela.

- pecas_de_chao: nas fileiras de piso reto (chao, passarela, patamar) com pelo menos 'largura_min'
  blocos, uma peca a cada ~'passo' px, alternando a lista (as grandes onde cabem, senao as
  pequenas: barril e velas cabem num bloco junto da parede).
- pecas_de_parede: quadros, tapecarias, escudos e janelas pendurados na parede do fundo, com a
  borda de baixo 24..40 px acima de um piso (a cabeca do pato passa por baixo), longe uns dos
  outros ('dist' px) e alternando a lista; nada na faixa de um lance (a caixa nao pode tocar tile).
- teias: nos cantos de verdade (teto em cima e parede do lado), longe umas das outras.
- correntes: penduradas na borda de baixo de um tile, no 'comprimento' que couber (3..max).
Luzes (velas, candelabro, janela): no maximo LUZ_TELA delas numa tela (384x216)."""
from gerar import (T, DECOR_TORRE, DECOR_LUZ, ESTANTE, BARRIL, PILHA_BARRIS, ARMADURA, CORRENTES,
                   TAPECARIA, CAIXOTES, RETRATO, JANELA_GRADE, TEIA, VELAS, CANDELABRO, ESCUDO,
                   caixa_decor)

LUZ_TELA = 2
TELA = (384, 216)


def _dentro(regiao, x, y):
    x0, y0, x1, y1 = regiao
    return x0 <= x < x1 and y0 <= y < y1


def _luzes(f):
    return [(o[2][0], o[2][1]) for o in f.objs
            if o[0] == "decoracao" and o[3].get("tipo") in DECOR_LUZ]


def _luz_ok(f, tipo, x, y):
    if tipo not in DECOR_LUZ:
        return True
    perto = [1 for lx, ly in _luzes(f) if abs(lx - x) < TELA[0] * 0.75 and abs(ly - y) < TELA[1] * 0.75]
    return len(perto) < LUZ_TELA


def _tenta(f, x, y, tipo, **props):
    if not _luz_ok(f, tipo, x, y):
        return False
    return f.decor(x, y, tipo, obrigatorio=False, **props)


def _fileiras(f, regiao):
    """Fileiras de piso reto: [(linha, col_ini, col_fim)] (colunas consecutivas com piso e ar em
    cima), dentro da regiao."""
    cel = {}
    for cx in range(1, f.mapa.cols - 1):  # nada nas aberturas da borda
        for cy in range(1, f.mapa.rows):
            t = f._tile((cx, cy))
            if t is None or (t[1] in (9, 10) and t != (2, 10)) or t[1] == 8:
                continue
            if f._tile((cx, cy - 1)) is not None:
                continue
            if _dentro(regiao, cx * T + 8, cy * T - 1):
                cel.setdefault(cy, []).append(cx)
    out = []
    for cy, cols in sorted(cel.items()):
        cols.sort()
        ini = ant = cols[0]
        for c in cols[1:] + [None]:
            if c is not None and c == ant + 1:
                ant = c
                continue
            out.append((cy, ini, ant))
            if c is not None:
                ini = ant = c
    return out


def pecas_de_chao(f, regiao, tipos, passo=88, largura_min=1, deslocar=0):
    """Pecas de chao nas fileiras de piso da regiao. Devolve quantas pos."""
    n = 0
    k = deslocar
    for cy, a, b in _fileiras(f, regiao):
        if b - a + 1 < largura_min:
            continue
        y = cy * T
        x = a * T + 12
        while x < (b + 1) * T - 4:
            pos = False
            for j in range(len(tipos)):
                tipo = tipos[(k + j) % len(tipos)]
                props = {}
                if tipo in (ESTANTE, BARRIL, CAIXOTES):
                    props["variacao"] = (x // T + cy) % 2
                x0, x1, _, _ = caixa_decor(tipo, props)
                for dx in (0, 4, -4, 8, -8):
                    xx = x + dx
                    if xx + x0 < a * T or xx + x1 > (b + 1) * T:
                        continue
                    if _tenta(f, xx, y, tipo, **props):
                        pos = True
                        break
                if pos:
                    k += j + 1
                    n += 1
                    break
            x += passo if pos else 16
    return n


def pecas_de_parede(f, regiao, tipos, dist=104, deslocar=0, acima=(28, 36, 44, 56, 72)):
    """Pecas de parede penduradas acima dos pisos da regiao. Devolve quantas pos."""
    postas = [(o[2][0], o[2][1]) for o in f.objs if o[0] == "decoracao"
              and DECOR_TORRE.get(o[3].get("tipo"), ("",))[0] == "parede"]
    n = 0
    k = deslocar
    for cy, a, b in _fileiras(f, regiao):
        y_piso = cy * T
        for cx in range(a, b + 1):
            x = cx * T + 8
            if any(abs(px_ - x) < dist and abs(py_ - (y_piso - 60)) < dist * 0.75 for px_, py_ in postas):
                continue
            pos = False
            for j in range(len(tipos)):
                tipo = tipos[(k + j) % len(tipos)]
                props = {"variacao": (cx + cy) % 3} if tipo == ESCUDO else {}
                _, _, y0, y1 = caixa_decor(tipo, props)
                for folga in acima:
                    y = y_piso - folga - y1
                    if not _dentro(regiao, x, y):
                        continue
                    if _tenta(f, x, y, tipo, **props):
                        postas.append((x, y))
                        pos = True
                        break
                if pos:
                    k += j + 1
                    n += 1
                    break
    return n


def teias(f, regiao, dist=160, maximo=99):
    """Teias nos cantos (teto + parede) da regiao. Devolve quantas pos."""
    postas = [(o[2][0], o[2][1]) for o in f.objs if o[0] == "decoracao" and o[3].get("tipo") == TEIA]
    n = 0
    for cy in range(1, f.mapa.rows):
        for cx in range(f.mapa.cols):
            if n >= maximo:
                return n
            if f._tile((cx, cy)) is not None or f._tile((cx, cy - 1)) is None:
                continue
            for espelhado, lado in ((False, -1), (True, 1)):
                if f._tile((cx + lado, cy)) is None:
                    continue
                x = cx * T if not espelhado else (cx + 1) * T
                y = cy * T
                if not _dentro(regiao, x, y):
                    continue
                if any(abs(px_ - x) + abs(py_ - y) < dist for px_, py_ in postas):
                    continue
                if _tenta(f, x, y, TEIA, espelhado=espelhado):
                    postas.append((x, y))
                    n += 1
                    break
    return n


def correntes(f, pontos, maximo=6, minimo=3):
    """Correntes nos pontos (x, y_teto) dados (y = borda de baixo de um tile): o maior
    comprimento de 'maximo' ate 'minimo' blocos que couber. Devolve quantas pos."""
    n = 0
    for x, y in pontos:
        for th in range(maximo, minimo - 1, -1):
            if _tenta(f, x, y, CORRENTES, tiles_h=th):
                n += 1
                break
    return n


def resumo(f):
    """Contagem dos enfeites da torre por tipo (para o relatorio do gerador)."""
    nomes = {ESTANTE: "estante", BARRIL: "barril", PILHA_BARRIS: "pilha", ARMADURA: "armadura",
             CORRENTES: "correntes", TAPECARIA: "tapecaria", CAIXOTES: "caixotes",
             RETRATO: "retrato", JANELA_GRADE: "janela", TEIA: "teia", VELAS: "velas",
             CANDELABRO: "candelabro", ESCUDO: "escudo"}
    cont = {}
    for o in f.objs:
        t = o[3].get("tipo") if o[0] == "decoracao" else None
        if t in nomes:
            cont[nomes[t]] = cont.get(nomes[t], 0) + 1
    return cont
