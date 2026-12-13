"""Fases 2, 3 e 4 do jogo (scenes/fase1.tscn, fase2.tscn e fase3.tscn): da fazenda ao brejo.

Pedido de 28/11/2026 (itens 4, 5 e 6), na numeracao do jogo:
  fase 2 (fase1.tscn)  TRANSICAO GRADUAL fazenda -> brejo. Comeca na estrada de terra em que a
                       fase 1 (tutorial.tscn) termina (camada ChaoAnterior) e o chao vai ficando
                       umido: grama -> grama umida -> lama do brejo (camadas TerrenoUmido e
                       TerrenoSeguinte, tools/fases/mescla_fim.py tipo "brejo"); o parallax vai do
                       Caminho para o Brejo ao longo de quase toda a fase (transicao 1600). A placa
                       de pressao e a porta sairam (isso e so da torre): no lugar, um muro de 4
                       blocos no planalto (era 5 com o pulo antigo) que so se sobe com a caixa +
                       pulo duplo (o mesmo desafio do paredao do feno da fase 1), com um degrau do
                       outro lado para descer sem dano. Sem placa (pedido 2026-11-28d).
                       Decoracao: da fazenda (cerca, milho, espantalho) para juncos, taboas,
                       tocos, cogumelos, arvores mortas e um mangue na beira do brejo.
  fase 3 (fase2.tscn)  BREJO inteiro: tileset do brejo, agua turva (Agua estilo "brejo"), parallax
                       Brejo -> Brejo fundo, decoracao do brejo, vitorias-regias, dois troncos
                       boiando. A coluna de pedra de nadar por baixo virou RAIZES DE MANGUE
                       (raizes_mangue.tscn: mesmo desafio, mergulhar por baixo; o tronco vai ate o
                       teto da sala para ninguem pular por cima).
  fase 4 (fase3.tscn)  arena do jacare no brejo: tileset do brejo, agua turva, parallax Brejo
                       fundo -> Base da torre. A arena nao e mais fechada por barrancos de terra
                       (sem as colunas 50-51 e 72-73 do teto): barreira INVISIVEL
                       (ArenaChefe.portoes_invisiveis). As plataformas flutuantes (linha 16, 48 px
                       acima d'agua) viraram TRONCOS BOIANDO na superficie (tronco_boiando.tscn).
                       A coluna de pedra do lago B tambem virou raizes de mangue.

Pulo de 30 px (spd_pulo -3.75, pedido 2026-11-28d): os pulos obrigatorios das tres fases sao
revalidados por tools/fases/revalida_fases.py (simulacao da fisica do player.gd).

Idempotente: pode rodar de novo (tira e refaz os nos que cria; as celulas mexidas sao fixas).
Chama mescla_fim.mescla() de cada fase no fim (chao do fim, paisagem, hora).
Uso: python tools/fases/brejo_fases.py            grava as 3 cenas, mostra os mapas e confere
     python tools/fases/brejo_fases.py --previa   so mostra e confere (nao grava)
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alcance_pulo as ap  # noqa: E402
import cena_util as cu  # noqa: E402
import mescla_fim  # noqa: E402

T = 16
QUEDA_DANO = 96   # player/andar_pular_pato.gd FALL_DAMAGE_HEIGHT
# pulo do pato (spd_pulo -3.75, pedido 2026-11-28d; tools/fases/alcance_pulo.py)
PULO_APICE = int(ap.altura_simples())     # 30 px: o simples sobe 1 bloco
PULO_DUPLO = int(ap.altura_dupla()[0])    # 60 px: o duplo sobe 3 blocos (4 = 64 nao)
PULO_DUPLO_MAX = PULO_DUPLO
CAIXA = 16

DEC = "res://scenes/decoracao.tscn"
RAIZES = "res://scenes/raizes_mangue.tscn"
TRONCO = "res://scenes/tronco_boiando.tscn"
BREJO_TRES = mescla_fim.BREJO_TRES
BREJO_ID = mescla_fim.BREJO_ID

# tipos de decoracao.gd
JUNCO, ARVORE_MORTA, MANGUE, TABOA, COGUMELOS, TOCO, VITORIA = 6, 17, 18, 19, 20, 21, 22
NEVOA = 23  # faixa de nevoa (tiles_w blocos; origem no meio da faixa)
# vitoria-regia na frente da agua (no Agua: z -480) e do pato (-500), atras do tronco (-475)
Z_VITORIA = -476

# ---------------------------------------------------------------- fase 2 (fase1.tscn)
# muro de 4 (topo y=160; era 5, topo 144, com o pulo antigo) e degrau de 3 do outro lado (y=176), longe do bloco solto da Flor2
# (coluna 47, topo y=176): de cima dele o pulo duplo alcanca ~100 px, e o muro fica a 144
# descida do lado de la do muro: andando, o pato passa direto por um degrau de 1 bloco (cai 16 px
# em ~11 quadros e anda 22 px), entao as quedas se somam (do topo do muro ao chao baixo daria 128
# px). Patamar de 3 blocos em y=208 (colunas 60..62): do muro ele cai no patamar e do patamar no
# chao baixo (64 px cada), sem dano.
F1_DESCIDA = [(60, 13)] + [(x, y) for x in (61, 62) for y in range(13, 17)]
# pulo de 30 px (pedido 2026-11-28d): o muro baixou para 4 blocos acima do planalto (topo y=160):
# sem caixa faltam 64 px (o duplo vai a 60), de cima da caixa 48
F1_MURO = [(57, y) for y in range(10, 14)] + [(58, y) for y in range(10, 14)] + \
          [(59, y) for y in range(11, 14)] + F1_DESCIDA
# Outros ajustes do pulo novo (celulas fixas: rodar de novo nao muda nada):
#  - o chao entre o ressalto e o paredao do comeco (colunas 34-39) subiu 1 bloco (vira um
#    ressalto so, ate o paredao): a caixa 1 empurrada ate o paredao fica 16 px mais alta e de
#    cima dela faltam 48 px (antes, da caixa no chao, faltavam 64, hoje impossivel); do ressalto
#    sem a caixa faltam 64;
#  - o alto depois do patamar da raposa 2 (colunas 75-90) baixou 1 bloco (topo y=208): do
#    patamar (y=256) faltam 48 px; do chao baixo (272) faltam 64 (continua sem dar);
#  - (57|58, 9): a linha de cima do muro antigo.
F1_RESSALTO = [(x, 18) for x in range(34, 40)]
F1_TIRA_CEL = [(57, 9), (58, 9)] + [(x, 12) for x in range(75, 91)]
# objetos que acompanham o chao novo (no, x, y)
F1_POSICOES = [("Cenoura1", 592, 288), ("Flor3", 1304, 208), ("Arvore3", 1376, 208)]
F1_TIRA = ["Porta1", "Placa1", "Arbusto3", "Cerca2"]
# (no, tipo, x, extras); o y e o topo do chao na coluna de x
F1_DECOR = [
    ("Junco1", JUNCO, 1144, {}),
    ("Junco2", JUNCO, 1256, {}),
    ("Toco1", TOCO, 1616, {}),
    ("Taboa1", TABOA, 1712, {}),
    ("Cogumelos1", COGUMELOS, 1768, {}),
    ("ArvoreMorta1", ARVORE_MORTA, 1880, {}),
    ("Taboa2", TABOA, 1952, {}),
    ("Toco2", TOCO, 2008, {}),
    ("ArvoreMorta2", ARVORE_MORTA, 2136, {}),
    ("Cogumelos2", COGUMELOS, 2200, {}),
    ("Taboa3", TABOA, 2232, {}),
    ("Mangue1", MANGUE, 2344, {"tiles_h": 3}),
]
F1_CAIXA2 = (872, 224)  # no planalto, 2 blocos antes do muro
# Guardas de caixa (scripts/objetos/guarda_caixas.gd). A caixa arremessada no pulo duplo voa ~13 px
# acima do que o pato sobe de cima dela, entao todo degrau que se sobe com caixa + pulo duplo
# tambem deixa a caixa parar la em cima (ou do outro lado), onde o pato nao chega. A guarda
# devolve a caixa ao inicio quando ela fica parada fora de 'alcance' e o pato esta em 'lado'.
# (no, caixas, alcance (x, y, w, h), lado (x, y, w, h))
GUARDA = "res://scripts/objetos/guarda_caixas.gd"
F1_GUARDAS = [
    # paredao do comeco (coluna 40, planalto em y=224): a Caixa1 serve no chao baixo (x < 633)
    ("GuardaCaixa1", ["Caixa1"], (0, 240, 633, 200), (0, 200, 640, 200)),
    # muro (colunas 57-58, topo 144): a Caixa2 serve no planalto antes dele (x 640..904)
    ("GuardaCaixa2", ["Caixa2"], (640, 0, 265, 232), (640, 0, 272, 232)),
]
F1_ARVORE2 = (984, 272)  # a arvore do planalto saiu de tras do muro
F1_VACA = ["MUUU... DAQUI PARA A FRENTE|O CHÃO VIRA BREJO", "CUIDE-SE NA LAMA,|PATO. MUUU!"]

# ---------------------------------------------------------------- fase 3 (fase2.tscn)
F2_COLUNA = [(x, y) for x in (68, 69) for y in range(0, 22)]
F2_DECOR = [
    ("ArvoreMorta1", ARVORE_MORTA, 40, {}),
    ("Taboa1", TABOA, 184, {}),
    ("VitoriaRegia1", VITORIA, 264, {"agua": True}),
    ("Junco1", JUNCO, 456, {}),
    ("Taboa2", TABOA, 476, {}),
    ("Cogumelos1", COGUMELOS, 516, {}),
    ("VitoriaRegia2", VITORIA, 720, {"agua": True}),
    ("Toco1", TOCO, 828, {}),
    ("ArvoreMorta2", ARVORE_MORTA, 900, {}),
    ("VitoriaRegia3", VITORIA, 1168, {"agua": True}),
    ("Taboa3", TABOA, 1312, {}),
    ("Toco2", TOCO, 1440, {}),
    ("ArvoreMorta3", ARVORE_MORTA, 1580, {}),
    ("Cogumelos2", COGUMELOS, 1640, {}),
    ("Taboa4", TABOA, 1704, {}),
    ("Mangue1", MANGUE, 1776, {"tiles_h": 3}),
    ("Taboa5", TABOA, 1880, {}),
    ("Junco2", JUNCO, 1920, {}),
]
# (no, cena, x, y, propriedades)
F2_MECANICAS = [
    ("RaizesMangue1", "raizes", 1088, 304, {"altura_tiles": 19, "fundo_px": 48}),
    ("Tronco1", "tronco", 368, 304, {"tiles_w": 3}),
    ("Tronco2", "tronco", 960, 304, {"tiles_w": 3, "fase": 0.4}),
]
F2_DICA = "A ÁGUA DO BREJO É TURVA:|CUIDADO COM OS JACARÉS"

# ---------------------------------------------------------------- fase 4 (fase3.tscn)
F3_TIRA_CELULAS = [(x, y) for x in (36, 37) for y in range(0, 22)] + \
                  [(x, y) for x in (50, 51, 72, 73) for y in range(0, 16)] + \
                  [(x, 16) for x in list(range(55, 58)) + list(range(60, 64)) + list(range(66, 69))]
F3_DECOR = [
    ("ArvoreMorta1", ARVORE_MORTA, 48, {}),
    ("Taboa1", TABOA, 160, {}),
    ("VitoriaRegia1", VITORIA, 232, {"agua": True}),
    ("Taboa2", TABOA, 416, {}),
    ("Cogumelos1", COGUMELOS, 448, {}),
    ("VitoriaRegia2", VITORIA, 512, {"agua": True}),
    ("Toco1", TOCO, 776, {}),
    ("JuncoBarrancoEntrada", JUNCO, 808, {}),
    ("VitoriaRegia3", VITORIA, 1136, {"agua": True}),
    ("JuncoBarrancoSaida", JUNCO, 1176, {}),
    ("Taboa3", TABOA, 1200, {}),
    ("ArvoreMorta2", ARVORE_MORTA, 1264, {}),
    ("Cogumelos2", COGUMELOS, 1300, {}),
    ("Mangue1", MANGUE, 1328, {"tiles_h": 3}),
    # nevoa baixa ate a borda: emenda com a do comeco da fase4 (fases_torre.corredor_do_rei,
    # faixas em y = chao - 10 e chao - 22 a partir de x 0), que comeca na beira do brejo
    ("NevoaSaida1", NEVOA, 1424, {"tiles_w": 11, "dy": -10}),
    ("NevoaSaida2", NEVOA, 1456, {"tiles_w": 9, "dy": -22}),
]
F3_MECANICAS = [
    ("RaizesMangue1", "raizes", 576, 304, {"altura_tiles": 19, "fundo_px": 48}),
    # troncos da arena, no lugar das plataformas antigas (colunas 55-57, 60-63 e 66-68)
    ("TroncoArena1", "tronco", 880, 304, {"tiles_w": 3}),
    ("TroncoArena2", "tronco", 960, 304, {"tiles_w": 4, "fase": 0.35}),
    ("TroncoArena3", "tronco", 1056, 304, {"tiles_w": 3, "fase": 0.7}),
]
F3_FLOR3 = (992, 384)  # no fundo da arena, embaixo do tronco do meio (antes: na plataforma do meio)
F3_DICA = "DIZEM QUE UM JACARÉ|GIGANTE GUARDA O BREJO"


# ---------------------------------------------------------------- texto da cena
def garante_ext(s, tipo, caminho, ident):
    """Garante o ext_resource; devolve (s, id em uso)."""
    m = re.search(r'\[ext_resource type="%s" path="%s" id="([^"]+)"\]' % (tipo, re.escape(caminho)), s)
    if m:
        return s, m.group(1)
    linha = '[ext_resource type="%s" path="%s" id="%s"]\n' % (tipo, caminho, ident)
    i = s.index("\n\n", s.index("[ext_resource")) + 1
    return s[:i] + linha + s[i:], ident


def limpa_ext(s):
    """Tira os ext_resource que ninguem mais usa."""
    for ident in re.findall(r'\[ext_resource [^\n]*id="([^"]+)"\]', s):
        if 'ExtResource("%s")' % ident not in s:
            s = re.sub(r'\[ext_resource [^\n]*id="%s"\]\n' % re.escape(ident), "", s)
    return s


def filhos(s, pai):
    return re.findall(r'\[node name="([^"]+)"[^\n]*parent="%s"[^\n]*\]' % re.escape(pai), s)


def tira_filhos(s, pai):
    for n in filhos(s, pai):
        s = cu.tira_no(s, n)
    return s


def fmt(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, float):
        return ("%.2f" % v).rstrip("0").rstrip(".") if v != int(v) else "%.1f" % v
    if isinstance(v, str):
        return v
    return str(v)


def poe_no(s, nome, pai, inst=None, tipo=None, props=()):
    """Cria (ou recria) o no 'nome' como ULTIMO filho de 'pai' ("." = raiz)."""
    s = cu.tira_no(s, nome)
    cab = '[node name="%s"' % nome
    if tipo:
        cab += ' type="%s"' % tipo
    cab += ' parent="%s"' % pai
    if inst:
        cab += ' instance=ExtResource("%s")' % inst
    cab += "]"
    bloco = cab + "\n" + "".join("%s = %s\n" % (k, fmt(v)) for k, v in props)
    irmaos = filhos(s, pai)
    if pai == ".":
        ancora = irmaos[-1] if irmaos else None
        # o ultimo no da raiz pode ter filhos: insere depois do ultimo descendente dele
        while ancora is not None and filhos(s, ancora):
            ancora = filhos(s, ancora)[-1]
    else:
        ancora = irmaos[-1] if irmaos else pai
        while ancora != pai and filhos(s, ancora):
            ancora = filhos(s, ancora)[-1]
    m = cu.corpo(s, ancora)
    fim = m.end(2)
    return s[:fim] + "\n" + bloco + s[fim:]


def pos(x, y):
    num = lambda v: str(int(v)) if v == int(v) else repr(float(v))  # noqa: E731
    return "Vector2(%s, %s)" % (num(x), num(y))


# ---------------------------------------------------------------- terreno
def todas_celulas(s):
    cells = {}
    for nome in ("Terreno", "TerrenoUmido", "TerrenoSeguinte"):
        _, _, c = cu.celulas(s, nome)
        cells.update(c)
    return cells


def topo(cells, col, abaixo_de=0):
    ys = [y for (x, y) in cells if x == col and y >= abaixo_de]
    return min(ys) if ys else None


def aguas(s):
    """[(nome, Rect em px: x0, y_superficie, x1, y_fundo)] dos nos Agua."""
    out = []
    for nome in filhos(s, "Agua"):
        x, y = cu.vec(cu.prop(s, nome, "position"))
        w = int(cu.prop(s, nome, "tiles_w") or 4)
        h = int(cu.prop(s, nome, "tiles_h") or 3)
        out.append((nome, x, y - h * T, x + w * T, y))
    return out


def superficie(s, x):
    for _, x0, ys, x1, _ in aguas(s):
        if x0 <= x < x1:
            return ys
    return None


def decor_props(s, cells, tipo, x, extra):
    if extra.get("agua"):
        y = superficie(s, x)
        assert y is not None, "vitoria-regia fora d'agua (x=%d)" % x
    else:
        t = topo(cells, int(x // T))
        assert t is not None, "decoracao sem chao (x=%d)" % x
        y = t * T
    y += extra.get("dy", 0)  # nevoa: um pouco acima do chao
    props = [("position", pos(x, y)), ("tipo", tipo)]
    for k in ("tiles_w", "tiles_h"):
        if k in extra:
            props.append((k, extra[k]))
    if tipo == VITORIA:
        props += [("z_as_relative", False), ("z_index", Z_VITORIA)]
    return props


def poe_decoracao(s, cells, lista):
    s, dec = garante_ext(s, "PackedScene", DEC, "brejo_decoracao")
    for nome, tipo, x, extra in lista:
        s = poe_no(s, nome, "Decoracao", dec, props=decor_props(s, cells, tipo, x, extra))
    return s


def poe_mecanicas(s, lista):
    s, rid = garante_ext(s, "PackedScene", RAIZES, "brejo_raizes")
    s, tid = garante_ext(s, "PackedScene", TRONCO, "brejo_tronco")
    if cu.corpo(s, "Mecanicas") is None:
        s = poe_no(s, "Mecanicas", ".", tipo="Node2D", props=[("z_index", -750)])
    for nome, cena, x, y, extra in lista:
        props = [("position", pos(x, y))] + list(extra.items())
        s = poe_no(s, nome, "Mecanicas", rid if cena == "raizes" else tid, props=props)
    return s


def terreno_do_brejo(s):
    s, bid = garante_ext(s, "TileSet", BREJO_TRES, BREJO_ID)
    s = cu.poe_prop(s, "Terreno", "tile_set", 'ExtResource("%s")' % bid)
    for nome in filhos(s, "Agua"):
        s = cu.poe_prop(s, nome, "estilo", '"brejo"')
    return s


def mexe_celulas(s, poe=(), tira=()):
    m, head, cells = cu.celulas(s)
    for q in tira:
        cells.pop(q, None)
    for q in poe:
        cells[q] = (0, 1, 3, 0)  # bloco cheio; o auto-tile do level.gd escolhe o desenho
    return cu.troca_celulas(s, "Terreno", head, cells)


def tira_terreno_das_camadas(s, tira):
    """Tira as celulas tambem das camadas de mescla (rodando de novo depois do mescla_fim)."""
    for nome in ("TerrenoUmido", "TerrenoSeguinte"):
        m, head, cells = cu.celulas(s, nome)
        if m is None:
            continue
        for q in tira:
            cells.pop(q, None)
        s = cu.troca_celulas(s, nome, head, cells)
    return s


# ---------------------------------------------------------------- as tres fases
def fase1(s):
    for n in F1_TIRA:
        s = cu.tira_no(s, n)
    s = mexe_celulas(s, poe=F1_MURO + F1_RESSALTO, tira=F1_TIRA_CEL)
    s = tira_terreno_das_camadas(s, F1_TIRA_CEL)
    for nome, x, y in F1_POSICOES:
        s = cu.poe_prop(s, nome, "position", pos(x, y))
    s = cu.poe_prop(s, "Caixa2", "position", pos(*F1_CAIXA2))
    s = cu.poe_prop(s, "Arvore2", "position", pos(*F1_ARVORE2))
    # menos placas (pedido 2026-11-28d): a da fase 2 saiu (a Vaca ja avisa do brejo)
    s = cu.tira_no(s, "Dica1")
    s = cu.poe_prop(s, "Vaca", "falas", "PackedStringArray(%s)" % ", ".join('"%s"' % f for f in F1_VACA))
    for nome, _, _, _ in F1_DECOR:
        s = cu.tira_no(s, nome)
    s = poe_decoracao(s, todas_celulas(s), F1_DECOR)
    s, gid = garante_ext(s, "Script", GUARDA, "brejo_guarda")
    for nome, caixas, alc, lado in F1_GUARDAS:
        caminhos = ", ".join('NodePath("../../Itens/%s")' % c for c in caixas)
        s = poe_no(s, nome, "Mecanicas", tipo="Node2D", props=[
            ("script", 'ExtResource("%s")' % gid),
            ("caixas", "Array[NodePath]([%s])" % caminhos),
            ("alcance", "Rect2(%d, %d, %d, %d)" % alc),
            ("lado", "Rect2(%d, %d, %d, %d)" % lado)])
    return s


def fase2(s):
    s = cu.tira_no(s, "Pilar1")
    s = tira_filhos(s, "Decoracao")
    s = mexe_celulas(s, tira=F2_COLUNA)
    s = terreno_do_brejo(s)
    s = cu.poe_prop(s, "Dica1", "texto", '"%s"' % F2_DICA)
    s = poe_decoracao(s, todas_celulas(s), F2_DECOR)
    s = poe_mecanicas(s, F2_MECANICAS)
    return s


def fase3(s):
    s = cu.tira_no(s, "Pilar1")
    s = tira_filhos(s, "Decoracao")
    s = mexe_celulas(s, tira=F3_TIRA_CELULAS)
    s = tira_terreno_das_camadas(s, F3_TIRA_CELULAS)
    s = terreno_do_brejo(s)
    s = cu.poe_prop(s, "ArenaChefe", "portoes_invisiveis", "true")
    s = cu.poe_prop(s, "Flor3", "position", pos(*F3_FLOR3))
    s = cu.poe_prop(s, "Dica1", "texto", '"%s"' % F3_DICA)
    s = poe_decoracao(s, todas_celulas(s), F3_DECOR)
    for nome, _, _, _, _ in F3_MECANICAS:
        s = cu.tira_no(s, nome)
    s = poe_mecanicas(s, F3_MECANICAS)
    return s


FASES = {"fase1": fase1, "fase2": fase2, "fase3": fase3}


# ---------------------------------------------------------------- mapas e conferencias
def objetos(s):
    """[(marca, x, y)] dos objetos que aparecem no mapa."""
    out = []
    for pai, marca in (("Itens", None), ("Entidades", None), ("Dicas", "?"), ("Animais", "a")):
        for n in filhos(s, pai):
            p = cu.prop(s, n, "position")
            if p is None:
                continue
            x, y = cu.vec(p)
            m = marca
            if m is None:
                m = {"Flor": "*", "Vida": "V", "Caixa": "b", "Checkpoint": "C", "Saida": "S",
                     "Raposa": "R", "Jacare": "J"}.get(re.sub(r"\d+$", "", n), "o")
                if n == "JacareGigante":
                    m = "G"
            out.append((m, x, y))
    for n in filhos(s, "Jogador"):
        x, y = cu.vec(cu.prop(s, n, "position"))
        out.append(("P", x, y))
    return out


def mapa(s, c0=None, c1=None):
    cells = todas_celulas(s)
    _, _, umida = cu.celulas(s, "TerrenoUmido")
    _, _, seg = cu.celulas(s, "TerrenoSeguinte")
    _, _, est = cu.celulas(s, "ChaoAnterior")
    w, h = cu.vec(cu.prop(s, "Level", "room_size"))
    cols, rows = int(w // T), int(h // T)
    c0 = 0 if c0 is None else c0
    c1 = cols - 1 if c1 is None else c1
    marcas = {}
    for _, x0, ys, x1, yf in aguas(s):
        for cx in range(int(x0 // T), int(x1 // T)):
            for cy in range(int(ys // T), int(yf // T)):
                marcas[(cx, cy)] = "~"
    for n in filhos(s, "Mecanicas"):
        p = cu.prop(s, n, "position")
        if p is None:
            continue
        x, y = cu.vec(p)
        if n.startswith("RaizesMangue"):
            alt = int(cu.prop(s, n, "altura_tiles"))
            fundo = int(cu.prop(s, n, "fundo_px"))
            for cx in (int(x // T), int(x // T) + 1):
                for cy in range(int(y // T) - alt, int((y + fundo) // T)):
                    marcas[(cx, cy)] = "M"
        elif n.startswith("Tronco"):
            for i in range(int(cu.prop(s, n, "tiles_w") or 3)):
                marcas[(int(x // T) + i, int(y // T) - 1)] = "T"
        elif n.startswith("Plataforma"):
            for i in range(3):
                marcas[(int(x // T) + i, int(y // T))] = "="
    for m, x, y in objetos(s):
        marcas[(int(x // T), int((y - 1) // T))] = m
    out = []
    for y in range(rows):
        linha = ""
        for x in range(c0, c1 + 1):
            if (x, y) in marcas:
                linha += marcas[(x, y)]
            elif (x, y) in est:
                linha += "e"
            elif (x, y) in seg:
                linha += "%"
            elif (x, y) in umida:
                linha += "u"
            elif (x, y) in cells:
                linha += "#"
            else:
                linha += "."
        out.append("%3d %s" % (y, linha))
    return "\n".join(out)


def alcance(sobe, pulos=2, vel=2.0):
    """Maior distancia horizontal (px) de um pulo (simples ou duplo, o 2o pulo no melhor quadro)
    que termina 'sobe' px acima do ponto de saida (negativo = abaixo). Fisica do player.gd:
    pulo ap.SPD_PULO (-3.75), gravidade 0.25, queda maxima 6, corrida 2 px/quadro."""
    melhor = -1.0
    for q2 in ([None] if pulos == 1 else range(1, 40)):
        y, vy, x, t = 0.0, ap.SPD_PULO, 0.0, 0
        while t < 400:
            t += 1
            if q2 is not None and t == q2:
                vy = ap.SPD_PULO
            vy = min(vy + 0.25, 6.0)
            y += vy
            x += vel
            if vy > 0 and y >= -sobe:
                melhor = max(melhor, x)
                break
    return melhor


def voo_caixa(cells, x, fundo, dir=1):
    """Onde para a caixa arremessada (caixa.gd: THROW_SPEED (3.5,-2.5), gravidade 0.25,
    queda maxima 6) saindo com a base em (x, fundo). Devolve (x, y) parada, 'fora' (caiu do
    mapa: caixa.gd a devolve sozinha) ou None (sem espaco para soltar)."""
    def bate(px, py):
        X, Y = round(px), round(py)
        for cx in range(int((X - 8) // T), int((X + 7) // T) + 1):
            for cy in range(int((Y - 16) // T), int((Y - 1) // T) + 1):
                if (cx, cy) in cells:
                    return True
        return False
    if bate(x, fundo):
        return None
    vx, vy, y = 3.5 * dir, -2.5, float(fundo)
    for _ in range(600):
        if vx and bate(x + vx, y):
            g = 0
            while not bate(x + (1 if vx > 0 else -1), y) and g < 16:
                x += 1 if vx > 0 else -1
                g += 1
            vx = 0
        x += vx
        vy = min(vy + 0.25, 6.0)
        if bate(x, y + vy):
            y = round(y)
            passo = 1 if vy > 0 else -1
            g = 0
            while not bate(x, y + passo) and g < 64:
                y += passo
                g += 1
            if vy > 0:
                return (round(x), round(y))
            vy = 0.0
        y += vy
        if y > 352 + 64:
            return "fora"
    return "fora"


def confere_guardas(s, cells, erros):
    """Toda caixa arremessada de 'lado' para (no alcance) ou cai do mapa ou fica fora do
    alcance (e a guarda a devolve); e o alcance so tem lugares onde o pato pega a caixa."""
    for nome, caixas, alc, lado in F1_GUARDAS:
        if cu.corpo(s, nome) is None:
            erros.append("%s faltando" % nome)
            continue
        ax, ay, aw, ah = alc
        for c in caixas:
            x, y = cu.vec(cu.prop(s, c, "position"))
            if not (ax <= x < ax + aw and ay <= y < ay + ah):
                erros.append("%s comeca fora do alcance da %s" % (c, nome))
        lx, ly, lw, lh = lado
        conta = {"alcance": 0, "fora": 0, "guarda": 0}
        for px in range(int(lx), int(lx + lw), 2):
            chao = topo(cells, int(px // T), int(ly // T))
            if chao is None:
                continue
            chao *= T
            # pes do pato: do chao ate o ponto mais alto do pulo duplo
            for pe in range(chao, chao - PULO_DUPLO - 1, -2):
                if not (ly <= pe < ly + lh):
                    continue
                for d in (1, -1):
                    r = voo_caixa(cells, px, pe - 15, d)
                    if r is None:
                        continue
                    if r == "fora":
                        conta["fora"] += 1
                    elif ax <= r[0] < ax + aw and ay <= r[1] < ay + ah:
                        conta["alcance"] += 1
                    else:
                        conta["guarda"] += 1
        print("%s: arremessos que param no alcance %d, caem do mapa %d, a guarda devolve %d"
              % (nome, conta["alcance"], conta["fora"], conta["guarda"]))


def confere(fase, s):
    erros = []
    cells = todas_celulas(s)

    def solido(x, y):
        return (int(x // T), int(y // T)) in cells

    # objetos no chao (ou na agua / num tronco)
    for m, x, y in objetos(s):
        if m in ("J", "G"):
            continue
        no_chao = solido(x, y) and not solido(x, y - 1)
        if not no_chao and superficie(s, x) is None and m not in ("*", "V"):
            erros.append("%s fora do chao em (%d, %d)" % (m, x, y))
    if fase == "fase1":
        # muro: so com caixa + pulo duplo; descida do outro lado sem dano
        chao, muro, degrau, depois = 224, 160, 176, 208
        if chao - muro <= PULO_DUPLO:
            erros.append("muro pulavel sem caixa")
        if chao - CAIXA - muro > PULO_DUPLO:
            erros.append("muro alto demais mesmo com a caixa")
        for a, b in ((muro, degrau), (degrau, depois), (depois, 272)):
            if b - a + PULO_APICE >= QUEDA_DANO:
                erros.append("descida de %d px machuca (pulando)" % (b - a))
        # do bloco solto da Flor2 (coluna 47, topo 176, borda direita x=768) ate o muro
        d = alcance(176 - muro)
        if 768 + d >= 57 * T:
            erros.append("do bloco da Flor2 o pulo duplo alcanca o muro (%d px)" % d)
        print("muro: do bloco da Flor2 o pulo duplo vai %d px (o muro fica a %d)" % (d, 57 * T - 768))
        for n in ("Porta1", "Placa1"):
            if cu.corpo(s, n) is not None:
                erros.append("%s ainda na fase" % n)
        # muro: sem a caixa faltam 64 px e o pulo duplo vai a 60; de cima da caixa faltam 48
        print("muro: sem caixa faltam %d px, de cima da caixa %d (pulo duplo: ate %d)"
              % (chao - muro, chao - CAIXA - muro, PULO_DUPLO_MAX))
        confere_guardas(s, cells, erros)
    if fase in ("fase2", "fase3"):
        if "tipo = 7" in s:
            erros.append("pilar de pedra ainda na fase")
        if 'estilo = "brejo"' not in s:
            erros.append("agua sem estilo brejo")
    if fase == "fase2":
        # raizes: o vao de baixo (fundo d'agua - fundo do solido) deixa o pato passar mergulhando
        for (cx, cy) in F2_COLUNA:
            if (cx, cy) in cells:
                erros.append("coluna de pedra ainda no terreno em %s" % ((cx, cy),))
                break
        vao = 384 - (304 + 48)
        if vao < 24:
            erros.append("vao debaixo das raizes pequeno demais (%d px)" % vao)
    if fase == "fase3":
        for (cx, cy) in F3_TIRA_CELULAS:
            if (cx, cy) in cells:
                erros.append("celula %s ainda no terreno" % ((cx, cy),))
                break
        if cu.prop(s, "ArenaChefe", "portoes_invisiveis") != "true":
            erros.append("arena sem barreira invisivel")
        # troncos dentro da agua da arena, sem encostar nos portoes (16 px cada)
        for n, _, x, y, ex in F3_MECANICAS:
            if n.startswith("TroncoArena"):
                x1 = x + ex["tiles_w"] * T
                if not (816 + 32 <= x and x1 <= 1168 - 32):
                    erros.append("%s encosta no portao" % n)
                if y != 304:
                    erros.append("%s fora da superficie" % n)
    return erros


def principal(gravar):
    total = []
    for fase, func in FASES.items():
        s = func(cu.ler(fase))
        if gravar:
            cu.gravar(fase, s)
            mescla_fim.mescla(fase)
            s = cu.ler(fase)
            s = limpa_ext(s)
            cu.gravar(fase, s)
        w, _ = cu.vec(cu.prop(s, "Level", "room_size"))
        cols = int(w // T)
        print("== %s  (%d colunas)" % (fase, cols))
        for c0 in range(0, cols, 100):
            print("colunas %d..%d" % (c0, min(cols, c0 + 100) - 1))
            print(mapa(s, c0, min(cols, c0 + 100) - 1))
        erros = confere(fase, s)
        flores = len([n for n in filhos(s, "Itens") if n.startswith("Flor")])
        print("flores: %d" % flores)
        for e in erros:
            print("ERRO:", e)
        total += erros
    if total:
        sys.exit(1)


if __name__ == "__main__":
    principal("--previa" not in sys.argv)
