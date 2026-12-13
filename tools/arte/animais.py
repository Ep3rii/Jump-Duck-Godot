"""Animais da fazenda (enfeite com quem o pato conversa, sem colisao): galinha, porco, vaca e
ovelha, cada um com a animacao parada de 16 quadros (a exigencia e 15 ou mais).
Mesmo jeito do pato16.py: cada desenho e um mapa de caracteres direto na grade do jogo, sem
reducao. O mapa so traz o miolo; o contorno de 1 px sai sozinho em volta da silhueta e a luz
de cima/esquerda sai sozinha nos materiais com rampa (claro, medio, escuro). Todos olham para
a DIREITA (o jogo espelha) e pisam na ultima linha do quadro. So cores da Endesga 32.
Cada quadro da tira = pose (mapa inteiro ou remendos) + respiracao (tudo acima das pernas
desce 1 px) + piscada.
Uso: python tools/arte/animais.py [--salvar]
  previa: GIFs e folha ampliada em tools/arte/saida/, tiras 1:1 em tools/arte/saida/animais/
  --salvar: grava as tiras 1:1 em assets/sprites/arte/<nome>.png (PIL direto, sem reducao)
As partes ficam em tools/arte/animais_partes/ (mapa, bicho, um modulo por bicho, catalogo,
conferencia, imagens); aqui so a entrada. O revisao_09_bichos.py usa o render e a conferencia."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from animais_partes.bicho import N  # noqa: E402
from animais_partes.catalogo import OBSOLETOS, pecas  # noqa: E402
from animais_partes.conferencia import confere, distintos  # noqa: E402
from animais_partes.imagens import salva_folha, tira_pil  # noqa: E402
from pixelkit.gif import save_gif  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
OUT_TIRAS = os.path.join(OUT, "animais")
ESCALA_FOLHA = 6


def _salva_tiras(tiras):
    for nome, t in tiras.items():
        if nome in OBSOLETOS:
            print("PULEI %s (agora e do %s)" % (nome, OBSOLETOS[nome]))
            continue
        t.save(os.path.join(ARTE, nome + ".png"))
    print("salvo em assets/sprites/arte/ (exceto os PULEI)")


def main():
    p = pecas()
    os.makedirs(OUT_TIRAS, exist_ok=True)
    tiras = {}
    ok = True
    for nome, qs in p.items():
        erros = confere(nome, qs)
        ok = ok and not erros
        for e in erros[:10]:
            print("  ERRO", nome, e)
        print("%-8s %dx%d, %d quadros, %d desenhos diferentes" % (nome, qs[0].w, qs[0].h, len(qs), distintos(qs)))
        t = tira_pil(qs)
        t.save(os.path.join(OUT_TIRAS, nome + ".png"))
        tiras[nome] = t
        save_gif(os.path.join(OUT, "animal_%s.gif" % nome), qs, delay_cs=12, scale=8, bg=(118, 194, 246))
    salva_folha(tiras, N, ESCALA_FOLHA, os.path.join(OUT, "animais_quadros.png"))
    if "--salvar" in sys.argv:
        _salva_tiras(tiras)
    print("ok" if ok else "COM ERROS")


if __name__ == "__main__":
    main()
