"""Revalida os pulos obrigatorios da fase 9 (scenes/fase8.tscn, "O POCO ALTO") com a fisica do
pato portada em alcance_pulo.py (spd_pulo atual -3.75; --antigo usa -4.0), sem abrir o Godot.

Monta os solidos da cena (Terreno + pedras que caem + porta 1 ja aberta + portao fechado) e,
para cada trecho do caminho obrigatorio, procura os apertos de PULO que levam de um ponto ao
outro andando sempre no mesmo sentido. Para cada vao mostra quantos pulos precisa e a JANELA
(quadros em que apertar o pulo simples da certo): janela larga = folgado.

Vento horizontal: o pior caso e o empurrao cheio o tempo todo (a rajada ligada desde o comeco,
contra o pato); tambem roda com a rajada desligada. Vento a favor (VentoFavor): roda com ele e
sem ele (o vao tem de passar das duas formas).
Pedras que caem (plataforma_cai.gd): depois do primeiro toque o pato tem tempo_tremendo (30)
quadros para sair; ficar mais conta como falha.
Quedas: aponta qualquer pouso de mais de 96 px (FALL_DAMAGE_HEIGHT do player/andar_pular_pato.gd).
Fora do porte: as correntes para cima (o pato boia ate o topo; ali a queda e de 32 px).

Uso: python tools/fases/valida_fase8.py [--antigo]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alcance_pulo_partes import fisica as ap_fisica  # noqa: E402
from alcance_pulo_partes.medidas import altura_dupla, altura_simples  # noqa: E402
import cena_util as cu  # noqa: E402
from valida_fase8_partes.busca_trecho import trecho  # noqa: E402
from valida_fase8_partes.cena_fase8 import forca, solidos, vento_rect  # noqa: E402

FASE = "fase8"
QUEDA_DANO = 96.0


def casos_da_fase(s):
    """(nome, ventos, x0, y0, x1, sentido) de cada trecho do caminho obrigatorio."""
    r1 = vento_rect(s, "Rajada1")
    r2 = vento_rect(s, "Rajada2")
    rf = vento_rect(s, "VentoFavor")
    f1, f2, ff = forca(s, "Rajada1"), forca(s, "Rajada2"), forca(s, "VentoFavor")
    # direcao 1 = esquerda, 0 = direita
    d1 = -1 if (cu.prop(s, "Rajada1", "direcao") or "0") == "1" else 1
    d2 = -1 if (cu.prop(s, "Rajada2", "direcao") or "0") == "1" else 1
    return [
        ("andar 0: vaos de 2 blocos ate a chave 1, rajada 1 contra (%.2f)" % f1,
         [(r1, d1 * f1)], 40, 576, 360, 1),
        ("andar 0: vaos de 2 blocos ate a chave 1, rajada 1 desligada", [], 40, 576, 360, 1),
        ("andar 0: porta 1 (aberta) e pedras 1-2 sobre o poco", [], 440, 576, 672, 1),
        ("andar 1: pedras 4-5, rajada 2 contra (%.2f)" % f2, [(r2, d2 * f2)], 520, 384, 260, -1),
        ("andar 1: pedras 4-5, rajada 2 desligada", [], 520, 384, 260, -1),
        ("alto: pedras 6-8, vento a favor (%.2f)" % ff, [(rf, ff)], 180, 192, 572, 1),
        ("alto: pedras 6-8, SEM o vento a favor", [], 180, 192, 572, 1),
        ("alto: chao ate a frente do portao", [], 572, 192, 664, 1),
    ]


def mostra_vaos(vaos, queda):
    for bx, n, jan in vaos:
        tipo = {0: "NAO PASSA", 1: "pulo simples", 2: "pulo duplo"}[n]
        print("      beirada x=%4d: %-12s janela %d %s" % (
            bx, tipo, jan, "quadros" if n == 1 else "combinacoes"))
    print("      pior queda no caminho: %.0f px%s" % (queda, "  (MACHUCA)" if queda >= QUEDA_DANO else ""))


def main():
    spd = ap_fisica.SPD_PULO_ANTIGO if "--antigo" in sys.argv else ap_fisica.SPD_PULO
    s = cu.ler(FASE)
    sol, pedras = solidos(s)
    casos = casos_da_fase(s)
    print("spd_pulo %.2f (pulo simples %.1f px, duplo %.1f px)" % (
        spd, altura_simples(spd), altura_dupla(spd)[0]))
    tudo = True
    for nome, ventos, x0, y0, x1, sentido in casos:
        ok, vaos, queda = trecho(sol, pedras, ventos, x0, y0, x1, sentido, spd, y0)
        tudo = tudo and ok and queda < QUEDA_DANO
        print("%s %s" % ("OK  " if ok else "FALHA", nome))
        mostra_vaos(vaos, queda)
    # correntes para cima: o pato boia ate o topo da area e sai andando para o piso do lado
    for nome, piso in (("Corrente1", 384), ("Corrente2", 192)):
        x, y, w, h = vento_rect(s, nome)
        print("OK   %s: boia ate y=%d e sai para o piso em y=%d (queda de %d px, dentro da corrente nao machuca)"
              % (nome, y, piso, piso - y))
    print("RESULTADO: %s" % ("todos os pulos obrigatorios passam" if tudo else "HA PULO QUE NAO PASSA"))
    return 0 if tudo else 1


if __name__ == "__main__":
    sys.exit(main())
