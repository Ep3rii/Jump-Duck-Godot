"""Revalida os pulos obrigatorios da fazenda e do brejo (scenes/tutorial, fase1, fase2, fase3)
com o pulo de 30 px (spd_pulo -3.75, pedido 2026-11-28d).

Para cada fase:
  1. confere com simulacao direta (revalida_pulos_partes.alcanca) as passagens que precisam de caixa,
     cipo ou plataforma e as que NAO podem dar sem a caixa (o desafio continua);
  2. roda a busca de revalida_pulos_partes.busca do inicio ate a placa de saida, so com pousos sem dano,
     usando as passagens do passo 1 como ligacoes manuais, e lista o caminho.

Uso: python tools/fases/revalida_fases.py [tutorial|fase1|fase2|fase3|todas]
Sai com codigo 1 se alguma conferencia falha.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from revalida_pulos_partes.alcanca import alcanca  # noqa: E402
from revalida_pulos_partes.mundo import Mundo  # noqa: E402
from revalida_pulos_partes.relatorio import relatorio  # noqa: E402

T = 16


def caixa(x, pe):
    """Rect da caixa (caixa.gd: 16x16, origem = meio da base)."""
    return (x - 8.0, pe - 16.0, 16.0, 16.0)


def confere_passagens(m, lista, erros):
    """lista: (rotulo, (x, y) de partida, alvo (x0, y_pe, x1), extras, espera) com espera True
    (tem que dar) ou False (nao pode dar). Devolve as ligacoes das que deram."""
    lig = []
    for rot, (x, y), alvo, extras, espera in lista:
        r = alcanca(m, x, y, alvo, extras)
        deu = r is not None and not r[0]
        como = "nao da" if r is None else ("%s%s" % ({1: "pulo simples", 2: "pulo duplo"}[r[1]],
                                                       " (MACHUCA)" if r[0] else ""))
        ok = deu == espera
        print("  [%s] %-58s %s" % ("ok" if ok else "ERRO", rot, como))
        if not ok:
            erros.append(rot)
        if deu and espera:
            # a ligacao parte do chao embaixo das caixas
            lig.append(((x, y + 16 * len(extras)), (alvo[0] + alvo[2]) / 2.0, alvo[1], rot))
    return lig


def _lig(p1, p2, rot):
    return (p1, p2, rot)


# ------------------------------------------------------------------ tutorial (fazenda)
def tutorial(erros):
    m = Mundo.da_cena("tutorial")
    print("== tutorial (fazenda)")
    lig = []
    # cipo 1: desce o penhasco (topo y 176) ate o chao (304); cipo 2: sobe ate a beirada (160)
    lig.append(_lig((766, 176), (790, 304), "cipo 1 (desce)"))
    lig.append(_lig((2030, 272), (2060, 160), "cipo 2 (sobe)"))
    passagens = [
        # feno no pe do paredao (coluna 61, topo 240): de cima dele sim, do chao nao
        ("paredao do feno (4 bl) sem o feno", (950, 304), (976, 240, 1200), [], False),
        ("paredao do feno de cima do feno (x 968)", (968, 288), (976, 240, 1200), [caixa(968, 304)], True),
        # caixa 2 levada por cima do murinho (2 blocos): o duplo sobe 2 blocos com a caixa no colo
        ("murinho de 2 (colunas 158-159) com a caixa no colo", (2470, 272), (2528, 240, 2558), [], True),
        # paredao de 4 (coluna 168, topo 208)
        ("paredao de 4 (coluna 168) sem caixa", (2660, 272), (2688, 208, 2800), [], False),
        ("paredao de 4 de cima da caixa 2 (x 2680)", (2680, 256), (2688, 208, 2800), [caixa(2680, 272)], True),
        # laje da flor alta (colunas 212-213, topo 208): de cima da caixa 4
        ("laje da flor alta do chao", (3376, 272), (3392, 208, 3424), [], False),
        ("laje da flor alta de cima da caixa (x 3376)", (3376, 256), (3392, 208, 3424), [caixa(3376, 272)], True),
        # paredao de 5 (coluna 226, topo 192): duas caixas empilhadas
        ("paredao de 5 (coluna 226) com uma caixa", (3606, 256), (3616, 192, 3720), [caixa(3606, 272)], False),
        ("paredao de 5 de cima de duas caixas", (3606, 240), (3616, 192, 3720),
         [caixa(3606, 272), caixa(3606, 256)], True),
        # cercado da raposa 2 (2 abaixo): volta com o duplo
        ("sair do cercado da raposa 2 (sobe 2)", (3180, 304), (3200, 272, 3300), [], True),
        # lombadas
        ("lombada de 2 (coluna 258)", (4110, 272), (4128, 240, 4190), [], True),
        ("lombada de 3 com flor (coluna 280)", (4460, 272), (4480, 224, 4535), [], True),
    ]
    deu = confere_passagens(m, passagens, erros)
    for (p, x, y, rot) in deu:
        lig.append(_lig(p, (x, y), rot))
    return m, lig


# ------------------------------------------------------------------ fase1 (caminho -> brejo)
def fase1(erros):
    m = Mundo.da_cena("fase1")
    print("== fase1 (caminho ate o brejo)")
    # plataforma movel (1456 -> 1568, topo 192): leva de uma ponta a outra
    lig = [_lig((1480, 192), (1592, 192), "plataforma movel")]
    passagens = [
        ("paredao do comeco (coluna 40) do ressalto, sem caixa", (620, 288), (642, 224, 900), [], False),
        ("paredao do comeco de cima da caixa 1 (x 632)", (632, 272), (642, 224, 900), [caixa(632, 288)], True),
        ("bloco da Flor2 (coluna 47) do planalto", (740, 224), (752, 176, 768), [], True),
        ("muro (colunas 57-58) sem caixa", (890, 224), (912, 160, 944), [], False),
        ("muro de cima da caixa 2 (x 896)", (896, 208), (912, 160, 944), [caixa(896, 224)], True),
        ("muro do bloco da Flor2 (sem caixa)", (760, 176), (912, 160, 944), [], False),
        ("alto (colunas 75-90) do chao baixo", (1100, 272), (1202, 208, 1450), [], False),
        ("alto do patamar da raposa 2", (1176, 256), (1202, 208, 1450), [], True),
    ]
    for (p, x, y, rot) in confere_passagens(m, passagens, erros):
        lig.append(_lig(p, (x, y), rot))
    return m, lig


# ------------------------------------------------------------------ fase2 (brejo)
def fase2(erros):
    m = Mundo.da_cena("fase2")
    print("== fase2 (brejo)")
    lig = []
    # a ilha alta (colunas 51-58, topo 240) se sobe da caixa 1 boiando encostada nela (caixa.gd:
    # base 4 px abaixo da linha d'agua, y 304); da agua sem a caixa faltam 70 px
    passagens = [
        ("ilha alta (coluna 51) nadando, sem a caixa", (800, 310), (818, 240, 940), [], False),
        ("ilha alta de cima da caixa boiando (x 808)", (808, 292), (818, 240, 940), [caixa(808, 308)], True),
        ("tronco 2 (x 960) da ilha alta", (930, 240), (962, 298, 1006), [], True),
    ]
    for (p, x, y, rot) in confere_passagens(m, passagens, erros):
        lig.append(_lig(p, (x, y), rot))
    return m, lig


# ------------------------------------------------------------------ fase3 (arena do jacare)
def fase3(erros):
    m = Mundo.da_cena("fase3")
    print("== fase3 (arena do jacare)")
    lig = []
    # arena (agua 816..1168, de portao a portao): troncos 880-928, 960-1024 e 1056-1104 (topo
    # 298). A mordida presa no tronco pede pular do tronco mordido para o vizinho e voltar para
    # pisar no jacare preso (o dorso dele fica rente ao topo do tronco).
    passagens = [
        ("margem esquerda -> tronco 1 (vao 64)", (800, 304), (882, 298, 926), [], True),
        ("tronco 1 -> tronco 2 (vao 32)", (920, 298), (962, 298, 1022), [], True),
        ("tronco 2 -> tronco 1", (968, 298), (882, 298, 926), [], True),
        ("tronco 2 -> tronco 3 (vao 32)", (1016, 298), (1058, 298, 1102), [], True),
        ("tronco 3 -> tronco 2", (1064, 298), (962, 298, 1022), [], True),
        ("tronco 3 -> margem direita (vao 64)", (1096, 298), (1170, 304, 1300), [], True),
        ("nadando -> tronco 2", (944, 310), (962, 298, 1022), [], True),
    ]
    for (p, x, y, rot) in confere_passagens(m, passagens, erros):
        lig.append(_lig(p, (x, y), rot))
    return m, lig


# ------------------------------------------------------------------ principal
FASES = {"tutorial": tutorial, "fase1": fase1, "fase2": fase2, "fase3": fase3}


def roda(fase, erros):
    m, lig = FASES[fase](erros)
    _, b, cam = relatorio(fase, lig)
    if cam is None:
        erros.append("%s: saida nao alcancada sem dano" % fase)
        print("trechos alcancados:")
        for i in range(len(b.trechos)):
            print("  ", i, b.descreve(i))
    return b


def main():
    alvo = sys.argv[1] if len(sys.argv) > 1 else "todas"
    erros = []
    for f in (FASES if alvo == "todas" else [alvo]):
        roda(f, erros)
    for e in erros:
        print("ERRO:", e)
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
