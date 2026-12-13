"""Revisao de arte, lote 12: ambiente e particulas (bichinhos, decalques de chao, bolhas, folha/pena).

Tudo 1:1 (1 px do arquivo = 1 px do jogo), so cores da Endesga 32, alfa 0 ou 255, luz de cima/
esquerda e contorno externo de 1 px na cor da familia. Cada animacao tem 16 quadros e cada quadro
e um desenho diferente (o script confere e para se repetir).

Pecas (quadros lado a lado; linhas empilhadas de cima para baixo):
  ambiente/borboleta.png       128x16  quadros 8x8, centro (4,4). Linha 0 amarela, linha 1 laranja.
                                       Batida de asas em 16 fases (descida e subida com a ponta da
                                       asa dobrando diferente), corpo subindo 1 px na batida.
                                       Contorno 3e2731.
  ambiente/libelula.png        128x8   quadros 8x8, centro (4,4), olhando para a DIREITA. Asas da
                                       frente e de tras batendo defasadas (como a libelula de
                                       verdade) e o rabo curvando. Contorno 3e2731 no corpo E nas
                                       asas (miolo c0cbdc, nervura 8b9bb4; nenhum pixel da borda em
                                       c0cbdc/ffffff, que sao as faixas de baixo do ceu de dia).
                                       Olho 262b44 na cabeca, a direita.
  ambiente/decalques_chao.png  128x72  quadros 8x8 (16 por linha):
                                         linha 0  tufo baixo      (base (4,7))  contorno 193c3e
                                         linha 1  tufo alto       (base (4,7))  contorno 193c3e
                                         linha 2  florzinha branca  (base (4,7)) contorno 193c3e
                                         linha 3  florzinha amarela
                                         linha 4  florzinha rosa
                                         linha 5  florzinha roxa
                                         linha 6  musgo pendurado curto (topo (4,0)) contorno 193c3e
                                         linha 7  musgo pendurado longo (topo (4,0))
                                         linha 8  quadros unicos: 0 pedrinha (3e2731), 1 entulho
                                                  da torre (181425), 2 teia de canto (canto em
                                                  (0,0), espelhar para o canto direito; fio de
                                                  1 px sem contorno fechado -- EXCECAO a regra de
                                                  contorno, so para o fundo escuro da torre), 3 musgo de chao
                                                  da torre (193c3e)
                                       Tufo: so as pontas das folhas andam 1 px (mesma silhueta nos
                                       16 quadros, colunas 0 e 7 sempre vazias). Flor balanca 1 px
                                       (a base fica presa); o musgo
                                       pendurado oscila a partir do topo (sem contorno em cima).
  bolhas.png                   256x32  linhas de 8 px: 0 pequena (3x3), 1 media (5x5), 2 grande
                                       (7x7), em quadros 8x8 (so os 128 px da esquerda); 3 domo de
                                       aviso em quadros 16x8 (base = linha da agua na linha 7).
                                       Cada linha e a vida inteira da bolha: 0-1 nasce, 2-11 sobe
                                       oscilando (achata, estica, o brilho anda), 12-15 estoura.
                                       Contorno 124e89, miolo 2ce8f5/ffffff (vazado no meio).
  particulas.png               128x48  quadros 8x8, desenho centrado em (4,4):
                                         linha 0  folha verde (copa)      contorno 193c3e
                                         linha 1  folha amarela (outono)  contorno 193c3e
                                         linha 2  pena b86f50/ead4aa      contorno 3e2731
                                         linha 3  pelo laranja            contorno 3e2731
                                         linha 4  pelo branco (la)        contorno 3e2731
                                         linha 5  pedrinha                contorno 3e2731
                                       16 rotacoes (folha e pena giram e viram de lado; pelo e
                                       pedrinha giram com a luz sempre de cima/esquerda).
                                       Tamanho maximo contando o contorno: folha/pena 6x5, pelo e
                                       pedrinha 4x4 (o script confere).

Uso: python tools/arte/revisao_12_ambiente.py [--salvar]
  sem argumento: previa ampliada em tools/arte/saida/revisao_12.png e GIFs revisao_12_*.gif
  --salvar: grava os PNG acima 1:1 com PIL em assets/sprites/arte/.
As partes ficam em tools/arte/revisao_12_ambiente_partes/ (cores, grade, bichos, decalques,
estaticos, bolha, domo, particulas, montagem, conferencia, previa); aqui so a entrada.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_12_ambiente_partes.conferencia import confere  # noqa: E402
from revisao_12_ambiente_partes.montagem import pecas  # noqa: E402
from revisao_12_ambiente_partes.previa import previa  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)


def main():
    out, _estaticos = pecas()
    print("Lote 12 (ambiente e particulas):")
    ok = confere(out)
    previa(out, OUT)
    print("previa: tools/arte/saida/revisao_12.png (+ GIFs revisao_12_*.gif)")
    if not ok:
        print("ATENCAO: ha quadros repetidos; nada gravado.")
        return 1
    if "--salvar" in sys.argv:
        for arq, (im, _) in out.items():
            caminho = os.path.join(ARTE, *arq.split("/"))
            os.makedirs(os.path.dirname(caminho), exist_ok=True)
            im.save(caminho)
            print("gravado:", os.path.relpath(caminho, ROOT), im.size)
    return 0


if __name__ == "__main__":
    sys.exit(main())
