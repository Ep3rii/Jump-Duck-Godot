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
 ("fase4", "buraco de 3 blocos (colunas 73-75)", 0, 48, 1),
 ("fase4", "ressalto da chave (sobe 3 = 48 px, obrigatorio p/ a porta)", -3, 16, 2),
 ("fase4", "estantes da biblioteca (sobe 3, vao 48)", -3, 48, 2),
 ("fase4", "estante -> estante macica (cai 1, vao 32)", 1, 32, 1),
 ("fase4", "chao -> lustre (sobe 1, vao ate 64)", -1, 64, 1),
 ("fase4", "lustre -> lustre (vao ate 128, nivelado)", 0, 128, 2),
 ("fase4", "lustre -> lustre (sobe 1, vao ate 128)", -1, 128, 2),
 ("fase4", "plataforma movel -> lustre (sobe 1, vao ate 88)", -1, 88, 2),
 ("fase4", "lustre -> chao (cai 1, vao ate 96)", 1, 96, 1),
 ("fase5", "chao -> laje solta (sobe 1, vao 32)", -1, 32, 1),
 ("fase5", "laje -> laje (vao 16, nivelado)", 0, 16, 1),
 ("fase5", "laje -> chao (cai 1, vao 16)", 1, 16, 1),
 ("fase5", "chao -> mesa (sobe 2)", -2, 16, 2),
 ("fase5", "mesa -> ressalto da flor (sobe 3)", -3, 16, 2),
 ("fase5", "andar alto da adega -> prateleira da pena (sobe 3)", -3, 16, 2),
 ("fase5", "subida da escada depois da arena (3 degraus)", -1, 0, 1),
 ("fase6", "pedras das passarelas (vao 32, nivelado)", 0, 32, 1),
 ("fase6", "ressaltos finos da linha 43 (opcional, sobe 3)", -3, 16, 2),
 ("fase_final", "buraco de 4 blocos (colunas 31-34)", 0, 64, 1),
 ("fase_final", "degrau novo (coluna 49, sobe 1)", -1, 16, 1),
 ("fase_final", "degrau -> bloco 50-52 (sobe 1)", -1, 16, 1),
 ("fase_final", "bloco 50-52 -> chao (cai 2)", 2, 16, 1),
 ("fase_final", "chao -> plataforma movel (sobe 1, vao 16)", -1, 16, 1),
 ("fase_final", "plataforma -> chao (cai 1, vao ate 32)", 1, 32, 1),
 ("fase_final", "chao da arena -> meio-bloco fino (sobe 3 = 48 px)", -3, 16, 2),
]
print("pulo simples %.1f px, duplo %.1f px" % (altura_simples(), altura_dupla(SPD_PULO)[0]))
for fase, nome, q, vao, pul in P:
    mx = vao_max(q, pul)
    mx_s = vao_max(q, 1)
    ok = mx >= vao
    print("%-10s %-58s pede %s: alcance %s px (simples %s) -> %s" % (fase, nome, "duplo" if pul == 2 else "simples", mx, mx_s, "OK" if ok else "FALHA"))
print("antigo bloco 50-52 sem degrau (sobe 2 no simples):", sobe(2, 1), "| antiga plataforma da fase4/5 a 32 px (sobe 2 no simples):", vao_max(-2, 1))
