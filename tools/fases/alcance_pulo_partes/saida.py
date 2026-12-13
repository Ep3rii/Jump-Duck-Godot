"""Saida do alcance_pulo.py: a tabela de alcances e o desenho ascii do arco."""
from alcance_pulo_partes.fisica import GRAVIDADE, QUIQUE, SPD_PLAYER, T, Pato
from alcance_pulo_partes.medidas import (CHAO_LONGE, altura_com_velocidade, altura_dupla,
                                         altura_simples, rodar, sobe, tempo_no_ar, vao_max)


def _blocos(px):
    return "impossivel" if px < 0 else "%3d px = %d blocos" % (px, px // T)


def tabela(spd, titulo):
    hs = altura_simples(spd)
    hd, kd = altura_dupla(spd)
    print("== %s (spd_pulo %.2f, gravidade %.2f, %.1f px/quadro) ==" % (
        titulo, spd, GRAVIDADE, SPD_PLAYER))
    print("pulo simples: o pe sobe %.2f px (%d quadros no ar ate pousar no mesmo nivel)" % (
        hs, tempo_no_ar(spd)))
    print("pulo duplo:   o pe sobe %.2f px (2o pulo %d quadros depois do 1o)" % (hd, kd))
    print("duplo apos correr: %.2f px (nao ha corrida: a velocidade nao muda a altura)" % hd)
    print("quique do pisao: spdv %.2f -> sobe %.2f px" % (
        spd * QUIQUE, altura_com_velocidade(spd * QUIQUE)))
    print("vao maximo andando (= correndo) para a direita, beirada ate o chao do outro lado:")
    for queda in (0, 1, 2, 3):
        print("  cair %d bloco(s): sem pular %s | simples %s | duplo %s" % (
            queda, _blocos(vao_max(queda, 0, spd)), _blocos(vao_max(queda, 1, spd)),
            _blocos(vao_max(queda, 2, spd))))
    print("subir N blocos (encostado = vao 0; vao maximo com o duplo):")
    for n in range(1, 6):
        print("  subir %d: simples %-3s duplo %-3s | vao max simples %s | duplo %s" % (
            n, "sim" if sobe(n, 1, spd) else "nao", "sim" if sobe(n, 2, spd) else "nao",
            _blocos(vao_max(-n, 1, spd)), _blocos(vao_max(-n, 2, spd))))


def _marca_rastro(tela, rastro, letra, larg, alto):
    for x, y in rastro:
        cx, cy = int(x) // 4, alto - 1 - int(-y) // 4
        if 0 <= cx < larg and 0 <= cy < alto:
            tela[cy][cx] = letra


def arco(spd):
    """ASCII: o pe do pato pulando parado (S = simples) e com o duplo no melhor quadro (D)."""
    hd, kd = altura_dupla(spd)
    p1 = Pato(0, 0, [CHAO_LONGE], spd)
    r1 = rodar(p1, lambda q: (1, q == 0), 80, lambda p, q: q > 0 and p.no_chao())
    p2 = Pato(0, 0, [CHAO_LONGE], spd)
    r2 = rodar(p2, lambda q: (1, q == 0 or q == kd), 120, lambda p, q: q > 0 and p.no_chao())
    alto = int(hd) // 4 + 2
    larg = int(max(x for x, _ in r2)) // 4 + 2
    tela = [[" "] * larg for _ in range(alto)]
    for (rr, c) in ((r2, "D"), (r1, "S")):
        _marca_rastro(tela, rr, c, larg, alto)
    print("arco (1 caractere = 4 px; linha de baixo = chao; pato andando para a direita):")
    for i, linha in enumerate(tela):
        h = (alto - 1 - i) * 4
        print("%3d |%s" % (h, "".join(linha)))
    print("    +" + "-" * larg)
