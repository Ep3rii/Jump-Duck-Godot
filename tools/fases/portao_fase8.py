"""Fim da fase 9 (scenes/fase8.tscn, "O POCO ALTO") vira a SALA DO PORTAO. Idempotente.

Antes: a Porta2 trancada (96, 384), ao lado da Corrente2, dava para passar por cima (quique num
gaviao + pulo duplo ate o alto) e a Chave2 ficava sem uso; o fim nao tinha climax.
Agora:
  - a Porta2 e a parede em cima dela (coluna 6, linhas 14..20) saem: a Corrente2 leva direto ao
    alto, onde o pato pousa na plataforma da esquerda (linha 12) e encontra a Chave2 (152, 192)
    no caminho;
  - o alto (linhas 2..11) e a sala do portao: o PORTAO DO TOPO (portao_topo.tscn, 48x64) fica nas
    colunas 43..45 em cima do chao da linha 12, com a parede fechada dele ate o teto (colunas
    43..46, linhas 2..7) e a linha 8 da coluna 46 (o corredor atras dele tem 3 de altura, como a
    abertura da borda nas linhas 9..11). Nao ha rota por fora: o portao e a unica passagem e so
    abre com a chave. A placa de saida fica atras dele, perto da borda;
  - claraboia no teto (colunas 38..41, linhas 0..1): por ali o Rei Gaviao desce, provoca e some
    (rei_passagem.tscn, disparado quando o pato pousa na plataforma da esquerda do alto);
  - duas tochas de parede na frente do portao; a AguiaExtra1 vai um pouco para a esquerda (longe
    de onde o Rei para).
Pedido 2026-11-28d (lote fase8-cena):
  - o portao fica em PRIMEIRO PLANO (portao_topo.gd, lote 35): em (712, 192), modo 0 (saida),
    direcao 1 e muro_frente no padrao (-1 = muro de 32 px ate a borda, x 736..768, y 128..192).
    O pato some dentro dele. Atras do portao (colunas 46..47, linhas 9..11, o corredor ate a
    borda) entra um FUNDO ESCURO (Polygon2D "FundoPortao", z -860) para nunca aparecer a
    paisagem de fora por ali, mesmo sem a arte do muro;
  - a placa de saida (Saida, 752, 192) fica INVISIVEL (saida.gd invisivel = true): continua sendo
    o grupo "exit" atras do portao, mas quem mostra a saida e o portao;
  - Rajada1 forca 1.3 -> 0.5 (vento mais suave; o teto antigo cortava para 0.7);
  - gaviaozinhos (nunca entre plataformas na diagonal): GaviaoExtra3 (680, 280) com
    altura_voo = 0.0 (nao pode descer para y >= 332 entre x 616 e 768: saida da Corrente1);
    GaviaoExtra1 desce para a patrulha baixa (152, 364), chao 384 nivelado e sem corrente na
    faixa; Gaviao1, Gaviao2 e GaviaoExtra2 ficam sobre os vaos;
  - pulos revalidados com o pulo novo (-3.75): python tools/fases/valida_fase8.py.
A mescla do fim (mescla_fim.py, tipo "tapete" de 38 a 47) continua valendo: o piso com tapete
passa pela soleira do portao ate a borda, como o comeco da fase 10 (fase_final.tscn), que sai do
mesmo portao.

Uso: python tools/fases/portao_fase8.py        (grava scenes/fase8.tscn)
     python tools/fases/portao_fase8.py --ver  (so mostra o mapa, nao grava)
"""
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cena_util as cu  # noqa: E402

FASE = "fase8"
CHEIO = (0, 1, 3, 0)  # bloco de pedra (o auto-tile do level.gd escolhe o desenho)
PORTAO_COLS = (43, 45)
PORTAO_X, PORTAO_Y = 712, 192  # meio da soleira (colunas 43..45, chao da linha 12)
CLARABOIA = (38, 41)
EXT = [
    ("PackedScene", "res://scenes/portao_topo.tscn", "portao_topo"),
    ("PackedScene", "res://scenes/rei_passagem.tscn", "rei_passagem"),
    ("PackedScene", "res://scenes/decoracao.tscn", "decoracao_f8"),
]
TOCHAS = [(584, 152), (648, 152)]
# fundo escuro atras do portao (Endesga 32 #181425), entre a ombreira de dentro e a borda
FUNDO_COR = "0.0941, 0.0784, 0.1451, 1"


def tiles(cells):
    for y in range(14, 21):
        cells.pop((6, y), None)  # parede em cima da antiga Porta2
    for y in range(2, 8):
        for x in range(PORTAO_COLS[0], 47):
            cells[(x, y)] = CHEIO  # parede do portao ate o teto
    cells[(46, 8)] = CHEIO
    for y in range(8, 12):
        for x in range(PORTAO_COLS[0], PORTAO_COLS[1] + 1):
            cells.pop((x, y), None)  # o vao do portao (o portao e solido sozinho)
    for y in (0, 1):
        for x in range(CLARABOIA[0], CLARABOIA[1] + 1):
            cells.pop((x, y), None)
    return cells


def poe_ext(s):
    for tipo, path, ident in EXT:
        if 'id="%s"' % ident in s:
            continue
        linha = '[ext_resource type="%s" path="%s" id="%s"]\n' % (tipo, path, ident)
        i = s.index("\n\n", s.index("[ext_resource")) + 1  # fim do bloco de ext_resource
        s = s[:i] + linha + s[i:]
    return s


def depois_de(s, nome, bloco):
    """Insere 'bloco' (texto de um ou mais nos) logo depois do corpo do no 'nome'."""
    m = cu.corpo(s, nome)
    fim = m.end(2)
    return s[:fim] + cu.NL + bloco.rstrip(cu.NL) + cu.NL + s[fim:]


def no(nome, pai, ident, props):
    linhas = ['[node name="%s" type="Node2D" parent="%s" instance=ExtResource("%s")]' % (nome, pai, ident)]
    linhas += ["%s = %s" % kv for kv in props]
    return cu.NL.join(linhas) + cu.NL


def nos(s):
    s = cu.tira_no(s, "Porta2")
    s = cu.poe_prop(s, "Chave2", "position", "Vector2(152, 192)")
    s = cu.poe_prop(s, "Saida", "position", "Vector2(752, 192)")
    s = cu.poe_prop(s, "Saida", "direcao", "1")
    s = cu.poe_prop(s, "Saida", "invisivel", "true")
    s = cu.poe_prop(s, "Rajada1", "forca", "0.5")
    s = cu.poe_prop(s, "GaviaoExtra3", "altura_voo", "0.0")
    s = cu.poe_prop(s, "GaviaoExtra1", "position", "Vector2(152, 364)")
    s = cu.poe_prop(s, "AguiaExtra1", "position", "Vector2(520, 72)")
    if cu.corpo(s, "PortaoTopo") is None:
        s = depois_de(s, "Corrente2", no("PortaoTopo", "Mecanicas", "portao_topo", [
            ("position", "Vector2(%d, %d)" % (PORTAO_X, PORTAO_Y))]))
    if cu.corpo(s, "ReiPassagem") is None:
        s = depois_de(s, "GaviaoExtra3", no("ReiPassagem", "Entidades", "rei_passagem", [
            ("position", "Vector2(640, -40)")]))
    s = cu.poe_prop(s, "ReiPassagem", "position", "Vector2(640, -40)")
    if cu.corpo(s, "Decoracao") is None:
        bloco = '[node name="Decoracao" type="Node2D" parent="."]' + cu.NL + "z_index = -850" + cu.NL
        for i, (x, y) in enumerate(TOCHAS):
            bloco += cu.NL + no("Tocha%d" % (i + 1), "Decoracao", "decoracao_f8", [
                ("position", "Vector2(%d, %d)" % (x, y)), ("tipo", "16")])
        s = depois_de(s, "Terreno", bloco)
    if cu.corpo(s, "FundoPortao") is None:
        x0, x1 = (PORTAO_COLS[1] + 1) * 16, 48 * 16
        y0, y1 = PORTAO_Y - 64, PORTAO_Y
        bloco = cu.NL.join([
            '[node name="FundoPortao" type="Polygon2D" parent="."]',
            "z_index = -860",
            "color = Color(%s)" % FUNDO_COR,
            "polygon = PackedVector2Array(%d, %d, %d, %d, %d, %d, %d, %d)" % (
                x0, y0, x1, y0, x1, y1, x0, y1)]) + cu.NL
        s = depois_de(s, "Tocha%d" % len(TOCHAS), bloco)
    return s


def main():
    s = cu.ler(FASE)
    m, head, cells = cu.celulas(s)
    cells = tiles(cells)
    s = cu.troca_celulas(s, "Terreno", head, cells)
    s = poe_ext(s)
    s = nos(s)
    if "--ver" not in sys.argv:
        cu.gravar(FASE, s)
        print("gravado scenes/%s.tscn" % FASE)
    else:
        print("(so o mapa; nada gravado)")
    mapa(s)


def mapa(s):
    """Mapa ascii do Terreno com o portao (G), a chave (k), a placa invisivel (S), os
    gaviaozinhos (v), o fundo escuro atras do portao (=) e as correntes (^)."""
    _, _, cells = cu.celulas(s)
    w, h = cu.vec(cu.prop(s, "Level", "room_size"))
    cols, rows = int(w // 16), int(h // 16)
    g = [["#" if (x, y) in cells else "." for x in range(cols)] for y in range(rows)]
    for (x, y), v in cells.items():
        if v[2] == 11:
            g[y][x] = "t"
    _marca_portao(g, cols)
    _marca_nos(s, g, [("Chave1", "k"), ("Chave2", "k"), ("Saida", "S"), ("Player", "P"),
                      ("Checkpoint1", "C"), ("Checkpoint2", "C"), ("Checkpoint3", "C"),
                      ("Porta1", "D")], 1)
    _marca_nos(s, g, [(nome, "v") for nome in
                      ("Gaviao1", "Gaviao2", "GaviaoExtra1", "GaviaoExtra2", "GaviaoExtra3")], 0)
    for nome in ("Corrente1", "Corrente2"):
        _marca_corrente(s, g, nome)
    print("   " + "".join(str(i // 10) if i % 10 == 0 else " " for i in range(cols)))
    for y in range(rows):
        print("%2d %s" % (y, "".join(g[y])))


def _marca_portao(g, cols):
    """Portao (G) nas linhas 8..11 e o fundo escuro (=) no vazio atras dele ate a borda."""
    for y, x in itertools.product(range(8, 12), range(PORTAO_COLS[0], PORTAO_COLS[1] + 1)):
        g[y][x] = "G"
    for y, x in itertools.product(range(8, 12), range(PORTAO_COLS[1] + 1, cols)):
        if g[y][x] == ".":
            g[y][x] = "="


def _marca_nos(s, g, nomes_e_letras, sobe):
    """Letra na celula de cada no que existe; sobe = 1 para nos com a posicao no pe (y - 1)."""
    for nome, ch in nomes_e_letras:
        v = cu.prop(s, nome, "position")
        if not v:
            continue
        x, y = cu.vec(v)
        g[int((y - sobe) // 16)][int(x // 16)] = ch


def _marca_corrente(s, g, nome):
    """Corrente para cima (^) no vazio da area dela."""
    x, y = cu.vec(cu.prop(s, nome, "position"))
    tw = int(cu.prop(s, nome, "tiles_w") or 1)
    th = int(cu.prop(s, nome, "tiles_h") or 1)
    for yy, xx in itertools.product(range(int(y // 16) - th, int(y // 16)),
                                    range(int(x // 16), int(x // 16) + tw)):
        if g[yy][xx] == ".":
            g[yy][xx] = "^"


if __name__ == "__main__":
    main()
