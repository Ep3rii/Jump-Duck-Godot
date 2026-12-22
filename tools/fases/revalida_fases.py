"""Revalida os pulos obrigatorios da fazenda e do brejo (scenes/tutorial, fase1, fase3; a
fase2 tem as proprias conferencias em brejo_longo.py e na secao dela em tests/)
com o pulo de 30 px (spd_pulo -3.75, pedido 2026-11-28d).

Para cada fase:
  1. confere com simulacao direta (revalida_pulos_partes.alcanca) as passagens que precisam de caixa,
     plataforma e as que NAO podem dar sem a caixa (o desafio continua);
  2. roda a busca de revalida_pulos_partes.busca do inicio ate a placa de saida, so com pousos sem dano,
     usando as passagens do passo 1 como ligacoes manuais, e lista o caminho.

Uso: python tools/fases/revalida_fases.py [tutorial|fase1|fase3|todas]
Sai com codigo 1 se alguma conferencia falha.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from caminho_longo_partes.relevo import ARVORE_OCA, BALANCOS, PLATAFORMAS, PRATELEIRAS, pe  # noqa: E402
from jacare_longo_partes.relevo import ARENA_ANDOU  # noqa: E402
from revalida_pulos_partes.alcanca import alcanca  # noqa: E402
from revalida_pulos_partes.mundo import Mundo  # noqa: E402
from revalida_pulos_partes.relatorio import relatorio  # noqa: E402

T = 16
ARENA = ARENA_ANDOU * T  # quanto a arena do jacare andou para a direita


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
    passagens = [
        # feno no pe do paredao (coluna 61, topo 240): de cima dele sim, do chao nao
        ("paredao do feno (4 bl) sem o feno", (950, 304), (976, 240, 1200), [], False),
        ("paredao do feno de cima do feno (x 968)", (968, 288), (976, 240, 1200), [caixa(968, 304)], True),
        # caixa 2 levada por cima do murinho (2 blocos): o duplo sobe 2 blocos com a caixa no colo
        ("murinho de 2 (colunas 126-127) com a caixa no colo", (1958, 272), (2016, 240, 2046), [], True),
        # paredao de 4 (coluna 136, topo 208)
        ("paredao de 4 (coluna 136) sem caixa", (2148, 272), (2176, 208, 2288), [], False),
        ("paredao de 4 de cima da caixa 2 (x 2168)", (2168, 256), (2176, 208, 2288), [caixa(2168, 272)], True),
        # cercado da raposa 2 (2 abaixo): volta com o duplo
        ("sair do cercado da raposa 2 (sobe 2)", (2668, 304), (2688, 272, 2788), [], True),
        ("lombada de 3 com flor (coluna 178)", (2828, 272), (2848, 224, 2903), [], True),
    ]
    deu = confere_passagens(m, passagens, erros)
    for (p, x, y, rot) in deu:
        lig.append(_lig(p, (x, y), rot))
    return m, lig


# ------------------------------------------------------------------ fase1 (caminho -> brejo)
def fase1(erros):
    m = Mundo.da_cena("fase1")
    print("== fase1 (caminho ate o brejo)")
    lig = []
    # plataformas moveis: levam de uma ponta a outra (caminho_longo_partes/relevo.py)
    for nome, coluna, altura, (dx, sobe), _ in PLATAFORMAS:
        x0, y0 = coluna * T + 24, pe(altura)
        x1, y1 = x0 + dx * T, y0 - sobe * T
        lig += [_lig((x0, y0), (x1, y1), nome), _lig((x1, y1), (x0, y0), nome + " volta")]
    muro4, muro5 = 312 * T, 500 * T
    chao4, chao5 = pe(12), pe(2)
    passagens = [
        ("muro de 4 (coluna 312) sem caixa", (muro4 - 20, chao4), (muro4, pe(16), muro4 + 60), [], False),
        ("muro de 4 de cima da caixa", (muro4 - 8, chao4 - 16), (muro4, pe(16), muro4 + 60),
         [caixa(muro4 - 8, chao4)], True),
        ("muro de 5 (coluna 500) com uma caixa", (muro5 - 8, chao5 - 16), (muro5, pe(7), muro5 + 120),
         [caixa(muro5 - 8, chao5)], False),
        ("muro de 5 de cima de duas caixas", (muro5 - 8, chao5 - 32), (muro5, pe(7), muro5 + 120),
         [caixa(muro5 - 8, chao5), caixa(muro5 - 8, chao5 - 16)], True),
        ("penhasco (coluna 205) direto do vale", (191 * T, pe(1)), (205 * T, pe(12), 218 * T), [], False),
    ]
    for (p, x, y, rot) in confere_passagens(m, passagens, erros):
        lig.append(_lig(p, (x, y), rot))
    return m, lig + _ladeira_da_carroca(m, erros) + _arvore_oca(m, erros) + _tabuas_que_balancam()


def _ladeira_da_carroca(m, erros):
    """A vala (colunas 132 a 141) so se passa de cima da carroca encostada; a flor, so com ela andando."""
    fim_da_vala, fundo = 142 * T, pe(-2)
    carroca = (fim_da_vala - 48.0, fundo - 32.0, 48.0, 32.0)
    confere_passagens(m, [
        ("vala (coluna 132) de margem a margem", (131 * T, pe(1)), (fim_da_vala, pe(3), 147 * T), [], False),
        ("barranco da vala (coluna 142) sem a carroca", (fim_da_vala - 10, fundo), (fim_da_vala, pe(3), 147 * T), [], False),
        ("barranco da vala de cima da carroca", (fim_da_vala - 20, fundo - 32), (fim_da_vala, pe(3), 147 * T), [carroca], True),
        ("flor da ladeira a pe, do alto", (110 * T, pe(4)), (123 * T, pe(6), 127 * T), [], False),
        ("flor da ladeira a pe, do degrau", (114 * T + 8, pe(3)), (123 * T, pe(6), 127 * T), [], False),
        ("flor da ladeira do barranco", (142 * T + 8, pe(3)), (123 * T, pe(6), 127 * T), [carroca], False),
    ], erros)
    return [_lig((137 * T, fundo), (145 * T, pe(3)), "carroca")]


def _arvore_oca(m, erros):
    """Sobe de prateleira em prateleira (passarela.gd: 8 px de tabua) ate a saida no alto."""
    c0, c1, chao = ARVORE_OCA
    prateleiras = [(coluna * T, pe(altura), largura * T, 8.0) for _, coluna, largura, altura in PRATELEIRAS]
    pontos = [((c0 + c1 + 1) * T / 2, pe(chao))] + [(x + w / 2, y) for x, y, w, _ in prateleiras]
    alvos = [(x, y, x + w) for x, y, w, _ in prateleiras] + [((c1 + 1) * T, pe(12), (c1 + 4) * T)]
    confere_passagens(m, [("arvore oca, lance %d" % (i + 1), ponto, alvo, prateleiras, True)
                          for i, (ponto, alvo) in enumerate(zip(pontos, alvos))], erros)
    return [_lig(pontos[0], ((c1 + 3) * T, pe(12)), "arvore oca")]


def _tabuas_que_balancam():
    """O balanco muda o vao a cada quadro: os pulos se conferem no jogo (secao_fase1_novidades.gd)."""
    apoios = [(418 * T, pe(9))] + [(x, pe(9)) for _, x, _ in BALANCOS] + [(449 * T, pe(9))]
    return [_lig(a, b, "tabua que balanca") for a, b in zip(apoios, apoios[1:])]


# ------------------------------------------------------------------ fase3 (arena do jacare)
def fase3(erros):
    m = Mundo.da_cena("fase3")
    print("== fase3 (arena do jacare)")
    lig = []
    # arena (agua 816..1296, mais ARENA): cinco troncos de 32 px com 48 px de agua entre eles (topo 298). A
    # mordida presa no tronco pede pular do tronco mordido para o vizinho e voltar para pisar no
    # jacare preso (o dorso dele fica rente ao topo do tronco).
    troncos = tuple(ARENA + x for x in (864, 944, 1024, 1104, 1184))
    passagens = [("margem esquerda -> tronco 1", (ARENA + 800, 304), (ARENA + 866, 298, ARENA + 894), [], True)]
    for i, (a, b) in enumerate(zip(troncos, troncos[1:])):
        passagens.append(("tronco %d -> tronco %d" % (i + 1, i + 2), (a + 28, 298), (b + 2, 298, b + 30), [], True))
        passagens.append(("tronco %d -> tronco %d" % (i + 2, i + 1), (b + 4, 298), (a + 2, 298, a + 30), [], True))
    passagens += [
        ("tronco 5 -> margem direita (vao 80)", (ARENA + 1212, 298), (ARENA + 1298, 304, ARENA + 1420), [], True),
        ("nadando -> tronco 3", (ARENA + 1008, 310), (ARENA + 1026, 298, ARENA + 1054), [], True),
    ]
    for (p, x, y, rot) in confere_passagens(m, passagens, erros):
        lig.append(_lig(p, (x, y), rot))
    return m, lig


# ------------------------------------------------------------------ principal
FASES = {"tutorial": tutorial, "fase1": fase1, "fase3": fase3}
# a busca ate a saida nao conhece passarelas nem mergulhos: aqui so se conferem os pulos da arena (o caminho
# e testado no jogo, em tests/secoes/fases/secao_fase3_caminho.gd)
SO_PASSAGENS = ("fase3",)


def roda(fase, erros):
    _, lig = FASES[fase](erros)
    if fase in SO_PASSAGENS:
        return
    _, b, cam = relatorio(fase, lig)
    if cam is None:
        erros.append("%s: saida nao alcancada sem dano" % fase)
        print("trechos alcancados:")
        for i in range(len(b.trechos)):
            print("  ", i, b.descreve(i))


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
