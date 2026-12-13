"""Revisao de arte, lote 35: o PORTAO DO TOPO em PRIMEIRO PLANO (o pato ADENTRA o portao).

O portao fica em duas camadas (scripts/objetos/portao_topo.gd):
  FUNDO   portao_topo.png (tools/arte/revisao_30_portao.py), atras do pato: a moldura inteira,
          as folhas e o corredor com profundidade (tunel com ponto de fuga, tapete e a portinha
          acesa la no fundo).
  FRENTE  as pecas abaixo, NA FRENTE do pato (z absoluto -490; o Jogador e -500). Cada pixel da
          frente e copia exata do pixel do fundo no mesmo lugar, entao sem o pato nada muda na
          tela; com o pato passando, a frente o cobre: a ombreira e a folha do lado para onde ele
          entra, uma "sombra" pontilhada (Bayer) na metade de dentro do vao que o apaga aos poucos
          no escuro do corredor, e o muro de pedra que continua a ombreira ate a borda da sala.

Pecas (1 px do arquivo = 1 px do jogo, so Endesga 32, alfa 0/255):
  portao_topo_frente.png      768x64  16 quadros de 48x64, mesmos quadros do portao_topo.png
                              (0-3 brilho, 4-7 destrancando, 8 fechado, 9-15 abrindo). Frente do
                              LADO DIREITO: ombreira direita (colunas 41-47), a folha direita
                              (fechada ou girando) e a sombra pontilhada nas colunas 30-41 (so com
                              as folhas abertas). Usada quando o pato entra/sai pela direita
                              (fase8.tscn, modo saida, direcao 1).
  portao_topo_frente_esq.png  768x64  o mesmo do LADO ESQUERDO (colunas 0-6, folha esquerda,
                              sombra nas colunas 6-17): fase_final.tscn, modo entrada, direcao 1
                              (o pato vem da borda esquerda, de dentro do portao).
  portao_topo_muro.png        16x64   muro de pedra (continua a ombreira, fiadas de 7 px como a
                              moldura) que repete de 16 em 16 px da ombreira ate a borda da sala,
                              na frente do pato: e atras dele que o pato some (fase 9) ou de onde
                              ele sai (fase 10). Peca estatica (1 quadro).

Uso: python tools/arte/revisao_35_portao_frente.py [--salvar]
  sem argumento: previa ampliada em tools/arte/saida/revisao_35.png (+ GIF revisao_35_entrando.gif
  com o pato atravessando o portao, nos dois modos)
  --salvar: grava os PNGs 1:1 (so se a paleta e os 16 quadros distintos passarem). Rode antes
  "python tools/arte/revisao_30_portao.py --salvar" (o fundo); a frente e copiada dele.
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import revisao_30_portao as r30  # noqa: E402

ROOT = r30.ROOT
ARTE = r30.ARTE
OUT = r30.OUT
N, W, H = r30.N, r30.W, r30.H
VAO = r30.VAO
SEAM = r30.SEAM

# Bayer 4x4 (0..15): pontilhado da sombra
BAYER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))
OMBREIRA = 7          # colunas da ombreira copiadas na frente (6 de pedra + o contorno de dentro)
SOMBRA = 12           # colunas de sombra pontilhada a partir da ombreira, para dentro do vao


def _densidade(u):
    """Fracao de pixels da sombra a u colunas da beira de dentro da ombreira (0 = encostado)."""
    if u < 0 or u >= SOMBRA:
        return 0.0
    return max(0.0, 0.95 - u * 0.075)


def frente(f, direita=True):
    """Quadro f da camada da frente: so os pixels que cobrem o pato, copiados do fundo."""
    fundo = r30.quadro(f)
    corredor = r30._corredor()
    aberto = r30._abre(f) > 0.0
    src = fundo.load()
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = im.load()
    for y in range(H):
        for x in range(W):
            # u: colunas a partir da beira de fora do portao no lado da frente
            u = (W - 1 - x) if direita else x
            p = src[x, y]
            if p[3] == 0:
                continue
            if u < OMBREIRA:
                d[x, y] = p                       # ombreira (e o arco acima dela)
                continue
            if (x, y) not in VAO:
                continue
            na_metade = (x >= SEAM) if direita else (x < SEAM)
            folha = na_metade and (not aberto or corredor.get((x, y)) != p[:4])
            if folha:
                d[x, y] = p                       # a folha do lado da frente
                continue
            if aberto and BAYER[y % 4][x % 4] < _densidade(u - OMBREIRA) * 16:
                d[x, y] = p                       # sombra: o corredor "por cima" do pato
    return im


def muro():
    """Muro de 16x64 que continua a ombreira: fiadas de 7 px, juntas alternadas, luz de cima e da
    esquerda, contorno em cima e embaixo (como a moldura). Repete na horizontal."""
    px = {}
    for y in range(H):
        for x in range(16):
            fiada = y // 7
            junta = 3 if fiada % 2 else 11
            px[(x, y)] = r30.REJ if (y % 7 == 0 or x == junta) else r30.PEDRA
    for (x, y), cor in list(px.items()):
        if cor != r30.PEDRA:
            continue
        cima, esq = px.get((x, y - 1)), px.get(((x - 1) % 16, y))
        baixo, dir_ = px.get((x, y + 1)), px.get(((x + 1) % 16, y))
        if cima == r30.REJ or esq == r30.REJ:
            px[(x, y)] = r30.P_LUZ
        elif baixo == r30.REJ or dir_ == r30.REJ:
            px[(x, y)] = r30.P_SOMBRA
    # musgo e lascas para o muro nao ficar chapado (sem quebrar a repeticao de 16 px)
    for (x, y) in ((6, 20), (7, 20), (13, 41), (1, 55)):
        px[(x, y)] = r30.P_SOMBRA
    for (x, y) in ((8, 33), (5, 47)):
        px[(x, y)] = r30.P_BRILHO
    for x in range(16):
        px[(x, 0)] = r30.ESC
        px[(x, r30.CHAO)] = r30.ESC
    im = Image.new("RGBA", (16, H), (0, 0, 0, 0))
    for (x, y), cor in px.items():
        im.putpixel((x, y), cor)
    return im


# ------------------------------------------------------------------ previa (com o pato)
def _pato(q=0):
    """Um quadro do pato correndo (pato_correndo.png, 16 quadros de 16x16), olhando a direita."""
    im = Image.open(os.path.join(ARTE, "pato_correndo.png")).convert("RGBA")
    fw = im.width // 16
    return im.crop((q % 16 * fw, 0, q % 16 * fw + fw, im.height))


def cena(f, pato_x, direita=True, muro_px=32, pato_q=0):
    """Cena 1:1: fundo, pato (pe na soleira), frente e muro; pato_x = x do meio do pato no quadro."""
    larg = W + muro_px
    ox = 0 if direita else muro_px
    im = Image.new("RGBA", (larg, H + 4), (24, 20, 37, 255))
    im.alpha_composite(r30.quadro(f), (ox, 0))
    pato = _pato(pato_q)
    im.alpha_composite(pato, (ox + int(pato_x) - pato.width // 2, H - pato.height))
    im.alpha_composite(frente(f, direita), (ox, 0))
    m = muro()
    for k in range(0, muro_px, 16):
        x = ox + W + k if direita else muro_px - 16 - k
        im.alpha_composite(m, (x, 0))
    for x in range(larg):
        for y in range(H, H + 4):
            im.putpixel((x, y), r30.PEDRA if y > H else r30.ESC)
    return im


def previa(fr_dir, fr_esq, m):
    escuro = (24, 20, 37, 255)
    sep = 2
    lin = Image.new("RGBA", ((W + sep) * 8, (H + sep) * 4), escuro)
    for i, q in enumerate(fr_dir):
        lin.alpha_composite(q, ((i % 8) * (W + sep), (i // 8) * (H + sep)))
    for i, q in enumerate(fr_esq):
        lin.alpha_composite(q, ((i % 8) * (W + sep), (2 + i // 8) * (H + sep)))
    lin = lin.resize((lin.width * 4, lin.height * 4), Image.NEAREST)
    # o pato entrando (saida, direita) em 6 posicoes, e saindo de dentro (entrada, esquerda)
    passos = [(15, x) for x in (24, 32, 38, 44, 52, 62)]
    tiras = [cena(f, x, True, 32, i * 3) for i, (f, x) in enumerate(passos)]
    tiras += [cena(15, x, False, 16, i * 3) for i, x in enumerate((-6, 2, 8, 14, 22, 30))]
    cw, ch = tiras[0].width, tiras[0].height
    cw2 = tiras[6].width
    pas = Image.new("RGBA", (max(cw, cw2) * 6 + 5 * sep, ch * 2 + sep), escuro)
    for i, t in enumerate(tiras):
        pas.alpha_composite(t, ((i % 6) * (max(cw, cw2) + sep), (i // 6) * (ch + sep)))
    pas = pas.resize((pas.width * 4, pas.height * 4), Image.NEAREST)
    mm = m.resize((m.width * 8, m.height * 8), Image.NEAREST)
    out = Image.new("RGBA", (max(lin.width, pas.width) + mm.width + 12,
                             max(lin.height + pas.height + 12, mm.height)), (90, 90, 90, 255))
    out.alpha_composite(lin, (0, 0))
    out.alpha_composite(pas, (0, lin.height + 12))
    out.alpha_composite(mm, (max(lin.width, pas.width) + 12, 0))
    out.save(os.path.join(OUT, "revisao_35.png"))
    # GIF: abre, o pato entra e some (saida); depois sai de dentro e o portao fecha (entrada)
    fr = []
    for f in range(8, 16):
        fr.append(cena(f, 4, True))
    for k in range(0, 72, 3):
        fr.append(cena(15, 20 + k, True, 32, k // 3))
    for k in range(0, 60, 3):
        fr.append(cena(15, -10 + k, False, 16, k // 3))
    for f in range(15, 7, -1):
        fr.append(cena(f, 50, False, 16, 0))
    fr = [g.convert("RGB").resize((g.width * 5, g.height * 5), Image.NEAREST) for g in fr]
    fr[0].save(os.path.join(OUT, "revisao_35_entrando.gif"), save_all=True, append_images=fr[1:],
               duration=90, loop=0, disposal=1)


def confere_copia(fr, direita):
    """Toda a frente tem de ser identica ao fundo (sem o pato, a tela nao muda)."""
    for f, q in enumerate(fr):
        a, b = q.load(), r30.quadro(f).load()
        for y in range(H):
            for x in range(W):
                if a[x, y][3] and a[x, y] != b[x, y]:
                    return False
    return True


def main():
    fr_dir = [frente(f, True) for f in range(N)]
    fr_esq = [frente(f, False) for f in range(N)]
    m = muro()
    ok = True
    for nome, fr in (("portao_topo_frente", fr_dir), ("portao_topo_frente_esq", fr_esq)):
        im = r30.tira(fr)
        n, idx = r30.distintos(fr)
        bom = r30.checa_paleta(im) and n == N and confere_copia(fr, nome.endswith("frente"))
        ok = ok and bom
        print("%-24s %dx%d  %d distintos %s%s" % (nome, im.width, im.height, n, idx,
                                                   "" if bom else "  !! reprovada"))
    bom = r30.checa_paleta(m)
    ok = ok and bom
    print("%-24s %dx%d  estatico%s" % ("portao_topo_muro", m.width, m.height,
                                        "" if bom else "  !! reprovada"))
    previa(fr_dir, fr_esq, m)
    print("previa: tools/arte/saida/revisao_35.png (+ revisao_35_entrando.gif)")
    if "--salvar" in sys.argv:
        if not ok:
            print("NAO gravei: corrija os avisos acima")
            return
        for nome, im in (("portao_topo_frente", r30.tira(fr_dir)),
                         ("portao_topo_frente_esq", r30.tira(fr_esq)),
                         ("portao_topo_muro", m)):
            dest = os.path.join(ARTE, nome + ".png")
            im.save(dest)
            print("gravado", os.path.relpath(dest, ROOT))


if __name__ == "__main__":
    main()
