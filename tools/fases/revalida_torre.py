"""Revalida os pulos obrigatorios das cenas da torre geradas (fase4, fase5, fase6, fase_final) com o
pulo novo (alcance_pulo.py, spd_pulo -3.75): vao_max de cada ponto contra o vao do desenho.
Uso: python tools/fases/revalida_torre.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alcance_pulo_partes.fisica import SPD_PULO  # noqa: E402
from alcance_pulo_partes.medidas import altura_dupla, altura_simples, sobe, vao_max  # noqa: E402

# (fase, ponto, queda_blocos (neg = sobe), vao_px, pulos minimos que o desenho pede)
P = [
 ("fase4", "alcapao da sala da guarda (80 px, nivelado)", 0, 80, 1),
 ("fase4", "ressalto da chave, estante e apoios (sobe 3)", -3, 16, 2),
 ("fase4", "apoio -> andar de cima (sobe 2, vao 48)", -2, 48, 2),
 ("fase4", "estante de ponte -> outro lado (cai 3, vao 112)", 3, 112, 2),
 ("fase4", "chao -> lustre (sobe 1, vao ate 64)", -1, 64, 1),
 ("fase4", "lustre -> lustre (sobe 1, vao ate 136)", -1, 136, 2),
 ("fase4", "lustre -> chao (cai 1, vao ate 96)", 1, 96, 1),
 ("fase5", "chao -> laje solta (sobe 1, vao 32)", -1, 32, 1),
 ("fase5", "laje -> chao (cai 1, vao ate 32)", 1, 32, 1),
 ("fase5", "chao -> mesa (sobe 2)", -2, 16, 2),
 ("fase5", "ressaltos das flores e abrigos (sobe 3)", -3, 16, 2),
 ("fase5", "plataforma da galeria -> chao (cai 1, vao 16)", 1, 16, 1),
 ("fase5", "boca da adega -> sala do muro da pena (80 px, nivelado, opcional)", 0, 80, 1),
 ("fase6", "pedras das passarelas (vao 32, nivelado)", 0, 32, 1),
 ("fase6", "ressaltos finos da linha 43 (opcional, sobe 3)", -3, 16, 2),
 ("fase_final", "vao do terraco -> bando -> outro lado (32 px, nivelado)", 0, 32, 1),
 ("fase_final", "chao -> bando que leva (vao 24, nivelado)", 0, 24, 1),
 ("fase_final", "telhado 1 -> telhado 2 (sobe 3)", -3, 16, 2),
 ("fase_final", "telhado -> telhado solto (cai 2, vao 80)", 2, 80, 1),
 ("fase_final", "telhado solto -> dois andares (sobe 1, vao 80)", -1, 80, 2),
 ("fase_final", "gaiola -> gaiola do viveiro (sobe 3, vao 80)", -3, 80, 2),
 ("fase_final", "bando -> bando da revoada (48 px, nivelado)", 0, 48, 1),
 ("fase_final", "chao da arena -> meio-bloco fino (sobe 3 = 48 px)", -3, 16, 2),
]
print("pulo simples %.1f px, duplo %.1f px" % (altura_simples(), altura_dupla(SPD_PULO)[0]))
for fase, nome, q, vao, pul in P:
    mx = vao_max(q, pul)
    mx_s = vao_max(q, 1)
    ok = mx >= vao
    print("%-10s %-58s pede %s: alcance %s px (simples %s) -> %s" % (fase, nome, "duplo" if pul == 2 else "simples", mx, mx_s, "OK" if ok else "FALHA"))
print("antigo bloco 50-52 sem degrau (sobe 2 no simples):", sobe(2, 1), "| antiga plataforma da fase4/5 a 32 px (sobe 2 no simples):", vao_max(-2, 1))
