"""Verificador da arte do jogo (aceite da revisao de arte; NAO edita nenhum PNG).

Para cada PNG de assets/sprites/arte/ (inclusive cenario/ e fundo/) confere:
  1) paleta: todo pixel opaco e uma cor da Endesga 32 (pixelkit.ENDESGA32);
  2) alfa: so 0 ou 255 (nada de meia transparencia; o dither e feito no jogo);
  3) quadros: em cada bloco de 16 quadros de uma animacao, pelo menos 15 desenhos DISTINTOS
     (iguais pixel a pixel contam como repetidos). Tambem avisa quando dois quadros diferentes sao
     o MESMO desenho so deslocado (translacao inteira), que nao conta como desenho novo;
  4) contorno: na beirada externa da silhueta (pixels opacos que encostam no vazio ligado a borda
     do quadro), a cor dominante deve ser a do contorno da FAMILIA (pixelkit.CONTORNOS) e cobrir
     pelo menos LIMITE_CONTORNO da beirada;
  5) poente: <nome>_poente.png (os 6 degraus de luz empilhados) herda o catalogo de <nome> e
     cada faixa tem de ter o MESMO alfa de <nome>.png (so a cor muda; a silhueta nao);
  6) tamanho: quadros por linha da tira (5o campo opcional do CATALOGO, o mesmo numero que o
     script do jogo espera) e tamanho exato da imagem (TAMANHO_EXATO, ex.: os tilesets).

Uso: python tools/arte/verifica_arte.py [nome ...] [--so-reprovados] [--detalhe] [--estrito]
  nome: filtra pelos caminhos que contem o texto (ex.: pato_ cenario/trono)
  --so-reprovados: lista so as pecas com algum problema
  --detalhe: mostra os indices dos quadros repetidos e as cores da beirada
  --estrito: sai com codigo 1 se houver algum reprovado (para usar em script)
Sem --estrito sempre devolve codigo 0 (e um relatorio; quem decide e quem le).

CATALOGO abaixo diz, por peca, o tamanho do quadro, as linhas da tira, a familia do contorno,
se e animacao em laco de 16 e (opcional) quantos quadros a tira tem por linha. Peca nova sem entrada no catalogo: o quadro e deduzido (quadrado
pela altura, se a largura for multipla dela) e ela aparece como "sem catalogo" no relatorio.
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.contorno import CONTORNOS  # noqa: E402
from pixelkit.paleta import ENDESGA32  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")

PAL = set(ENDESGA32)
N = 16                  # quadros por bloco de animacao
MIN_DISTINTOS = 15      # desenhos distintos exigidos por bloco de 16
LIMITE_CONTORNO = 0.60  # fracao minima da beirada externa na cor da familia

# Excecoes da regra de quadros distintos (poses seguradas sem laco e a faisca de 2x2).
# Mantenha CURTA: cada entrada e uma decisao documentada, nao um jeito de passar no teste.
EXCECOES_QUADROS = {
    "pato_apice": "pose segurada no alto do pulo (sem laco)",
    "pato_pulando": "pose segurada na subida (sem laco)",
    "pato_olhando_cima": "pose segurada de olhar para cima",
    "pato_olhando_baixo": "pose segurada de olhar para baixo",
    "brilho": "faisca de 2x2, desenho minimo",
    "cerca_portao_alta": "porteira pesada: segura fechada nos 3 primeiros quadros antes de afundar",
}

# Familias: 'heroi' 262b44, 'bicho' 3e2731, 'folha' 193c3e, 'pedra' 181425; uma tupla aceita
# qualquer uma delas (peca mista); None = nao confere contorno (fundo, textura que emenda,
# efeito, fonte).
H, B, F, P = "heroi", "bicho", "folha", "pedra"

# nome: (largura do quadro, altura do quadro, familia, tipo[, quadros por linha])
# quadros por linha (opcional): largura da tira / largura do quadro tem de dar exatamente isso
# (o mesmo QUADROS do script do jogo; ex.: scripts/inimigos/jacare.gd, scripts/chefes/gaviao_chefe.gd).
# tipo: 'anim' = laco de 16 (confere distintos); 'estatico' = quadros soltos (estados, pecas);
#       'anim+1' = quadro 0 a parte (ex.: apagado) e o resto em blocos de 16.
CATALOGO = {
    # --- heroi
    "pato_parado": (16, 16, H, "anim"), "pato_correndo": (16, 16, H, "anim"),
    "pato_pulando": (16, 16, H, "anim"), "pato_apice": (16, 16, H, "anim"),
    "pato_caindo": (16, 16, H, "anim"), "pato_mergulhando": (16, 16, H, "anim"),
    "pato_coragem": (16, 16, H, "anim"), "pato_dano": (16, 16, H, "anim"),
    "pato_morte": (16, 16, H, "anim"), "pato_olhando_cima": (16, 16, H, "anim"),
    "pato_olhando_baixo": (16, 16, H, "anim"), "pata": (16, 16, H, "anim"),
    # --- bichos, inimigos e chefes
    "galinha": (16, 16, B, "anim"), "porco": (24, 16, B, "anim"), "ovelha": (24, 16, B, "anim"),
    "vaca": (32, 24, B, "anim"), "raposa": (23, 17, B, "anim", 32),
    # jacares: o verde-escuro 193c3e tambem vale (o plano nao manda regravar o contorno deles)
    "jacare": (32, 14, (B, F), "anim", 48),
    "gaviaozinho": (27, 29, B, "anim", 64), "aguia": (37, 37, B, "anim", 96),
    "chefe_jacare": (88, 36, (B, F), "anim", 112),  # revisao_32_jacare.py: boca longa, mordida presa no tronco
    "chefe_gaviao": (48, 48, B, "anim", 192),
    # --- itens
    "chave": (16, 16, B, "estatico"), "chave_dourada": (16, 16, B, "anim"),
    "coracao": (16, 16, B, "estatico"), "coracao_grande": (32, 32, B, "anim"),
    "estrela": (16, 16, B, "estatico"), "estrela_mini": (9, 9, B, "estatico"),
    "brilho": (16, 16, None, "anim"),
    "flor": (16, 16, F, "anim"), "flor_unica": (16, 16, (F, B), "anim"),
    "buque_pequeno": (16, 16, (F, B), "anim"), "buque_grande": (16, 16, (F, B), "anim"),
    # --- objetos
    "caixa": (16, 16, B, "estatico"), "feno": (16, 16, B, "estatico"),
    "placa": (16, 16, B, "estatico"), "dica": (16, 20, B, "estatico"),
    "seta": (20, 24, B, "anim"), "ninho": (20, 8, B, "estatico"),  # seta: revisao_16_placa.py
    "pedra_cai": (16, 16, (P, B), "anim"), "porta": (16, 16, None, "estatico"),
    "checkpoint": (14, 28, B, "anim+1"),
    "saida": (20, 48, None, "anim"),  # bandeira antiga: so no laboratorio e na fase de testes
    "cerca_portao": (16, 48, B, "anim"), "cerca_portao_alta": (16, 96, B, "anim"),
    "portao_fazenda": (16, 48, B, "anim"), "portao_torre": (16, 48, (P, B), "anim"),
    "vento": (12, 12, None, "anim"),
    # revisao_33_gaviaozinho.py: vento fino e suave, investida completa do gaviaozinho
    "vento_fino": (16, 16, None, "anim", 16),
    "gaviaozinho_ataque": (27, 29, B, "anim", 48),
    # --- vegetacao
    "cipo": (16, 16, F, "anim"), "junco": (16, 28, F, "anim"),
    # --- texturas que emendam (contorno nao se aplica do mesmo jeito)
    "agua": (16, 16, None, "anim"), "bloco": (16, 16, None, "estatico"),
    "tileset_grama": (16, 16, None, "estatico"), "tileset_pedra": (16, 16, None, "estatico"),
    "fonte": (528, 12, None, "estatico"),
    # --- cenario
    "cenario/arbusto": (48, 28, F, "anim"), "cenario/arvore_copa": (80, 112, F, "anim"),
    "cenario/arvore_jovem_copa": (48, 67, F, "estatico"),
    "cenario/arvore_tronco": (80, 112, B, "estatico"),
    "cenario/arvore_jovem_tronco": (48, 67, B, "estatico"),
    "cenario/celeiro": (152, 108, B, "estatico"), "cenario/celeiro_fundo": (104, 76, B, "estatico"),
    "cenario/cerca": (48, 24, None, "estatico"),
    "cenario/moinho_corpo": (80, 120, B, "estatico"), "cenario/moinho_pas": (96, 96, B, "anim"),
    "cenario/espantalho": (24, 32, B, "anim"),
    "cenario/plantacao_milho": (32, 32, F, "anim"), "cenario/plantacao_repolho": (32, 16, (F, B), "anim"),
    "cenario/plantacao_cenoura": (32, 16, (F, B), "anim"),  # leira de terra (3e2731) na beirada
    "cenario/estandarte": (16, 48, (B, P), "anim"), "cenario/tapete": (16, 8, B, "anim"),
    "cenario/trono": (48, 48, P, "anim"), "porta_trono_grande": (64, 96, (P, B), "anim"),
    # --- fundos (parallax: sem regra de contorno)
    "fundo/sol": (48, 48, None, "anim"), "fundo/tocha": (16, 32, None, "anim"), "cenario/tocha_parede": (8, 16, B, "anim", 16),  # revisao_15_tochas.py
    "cenario/estrada": (16, 16, None, "estatico"),  # revisao_16_estrada.py (topo de terra batida)
    "fundo/bandeira": (20, 44, None, "anim"), "fundo/coluna": (28, 64, None, "estatico"),
    "fundo/janela": (36, 56, None, "estatico"), "fundo/lua": (32, 32, None, "estatico"),
    "fundo/parede": (64, 64, None, "estatico"), "fundo/montanhas": (512, 130, None, "estatico"),
    "fundo/colinas_longe": (512, 90, None, "estatico"),
    "fundo/colinas_perto": (512, 75, None, "estatico"),
    "fundo/nuvem_grande": (96, 32, None, "estatico"), "fundo/nuvem_media": (64, 24, None, "estatico"),
    "fundo/nuvem_pequena": (40, 16, None, "estatico"),
    "fundo/torre_muito_longe": (12, 45, None, "estatico"),
    "fundo/torre_longe": (18, 67, None, "estatico"), "fundo/torre_media": (28, 105, None, "estatico"),
    "fundo/torre_perto": (36, 135, None, "estatico"),
}
# --- revisao de arte (tools/arte/revisao_*.py)
for _n in ("andando", "nadando", "boiando", "escalando", "carregando_parado", "carregando_correndo",
           "empurrando", "pousando", "pulo_duplo", "susto", "oferece_flor", "pega_flor", "entrega",
           "comemora", "tonto"):
    CATALOGO["pato_" + _n] = (16, 16, H, "anim")
for _b, _t in (("galinha", (16, 16)), ("porco", (24, 16)), ("ovelha", (24, 16)), ("vaca", (32, 24))):
    CATALOGO[_b + "_fala"] = (_t[0], _t[1], B, "anim")
    CATALOGO[_b + "_susto"] = (_t[0], _t[1], B, "anim")
CATALOGO.update({
    "galinha_corre": (16, 16, B, "anim"), "balao_fala": (16, 16, B, "anim"),
    "tontura": (12, 12, None, "anim"), "vida": (16, 16, B, "anim"),
    "coracao_hud": (16, 16, B, "anim"), "estrela_ganha": (16, 16, B, "anim"),
    "brilho_mini": (8, 8, None, "anim"), "fechadura_abrir": (16, 16, B, "anim"),
    "porta_abrir": (16, 48, None, "anim"), "agua_corpo": (16, 16, None, "anim"),
    "casal_final": (36, 16, H, "anim"), "exclamacao": (16, 16, None, "anim"),
    "sombra_gaviao": (48, 8, None, "anim"),
    "ui/logo": (128, 32, P, "anim"), "ui/kit_ui": (24, 24, None, "estatico"),
    "ui/bolha_ar": (8, 8, None, "anim"), "ui/botoes_toque": (16, 16, None, "estatico"),
    "fonte_grande": (792, 54, None, "estatico"),
    "fundo/passaro": (8, 8, None, "anim"), "fundo/janela_vista": (24, 46, None, "estatico"),
    "ambiente/borboleta": (8, 8, B, "anim"), "ambiente/libelula": (8, 8, B, "anim"),
    "ambiente/decalques_chao": (8, 8, None, "estatico"), "bolhas": (8, 8, None, "estatico"),
    "particulas": (8, 8, None, "estatico"),
    # revisao_17_caixa.py: caixa de texto (9-slice), seta de ler a placa, seta de passar a fala
    "ui/caixa_texto": (25, 25, None, "estatico"), "ui/fonte_pequena": (414, 10, None, "estatico"),
    "ui/icone_ler": (9, 10, P, "anim", 16), "ui/seta_avancar": (7, 8, P, "anim", 16),
    # revisao_30_portao.py: portao do topo (fim da fase 9 / comeco da fase 10)
    "portao_topo": (48, 64, (P, B), "anim", 16),
    # revisao_35_portao_frente.py: camada da frente do portao do topo (cobre o pato) e o muro
    "portao_topo_frente": (48, 64, None, "anim", 16),
    "portao_topo_frente_esq": (48, 64, None, "anim", 16),
    "portao_topo_muro": (16, 64, None, "estatico"),
})
# tamanho exato da imagem inteira (largura, altura): o jogo recorta estas pecas por posicao fixa
TAMANHO_EXATO = {
    # pedra: linhas 10 (degraus finos) e 11 (piso com tapete) do revisao_13_tiles.py
    "tileset_grama": (64, 160), "tileset_pedra": (64, 192),
}
SUFIXO_POENTE = "_poente"
for _p in ("caminho", "escadaria", "lago", "pantano", "poco", "topo", "torre", "trono", "vento"):
    CATALOGO["cenario/portal_" + _p] = (64, 64, (P, B, F), "anim")
# --- brejo (revisao_19..24_brejo_*.py)
CATALOGO.update({
    "tileset_brejo": (16, 16, None, "estatico"), "tileset_grama_umida": (16, 16, None, "estatico"),
    "agua_brejo": (16, 16, None, "anim"), "agua_brejo_corpo": (16, 16, None, "anim"),
    "tronco_boiando": (16, 16, (B, F), "anim", 16),
    "cenario/mangue_tronco": (48, 16, None, "estatico"), "cenario/mangue_base": (48, 32, None, "anim", 16),
    "cenario/mangue_raizes": (48, 16, None, "estatico"), "cenario/mangue_pontas": (48, 16, None, "anim", 16),
    "cenario/mangue_copa": (80, 44, (F, B), "anim", 16),
    "cenario/arvore_morta": (48, 64, (B, F), "anim", 16), "cenario/taboa": (16, 28, F, "anim", 16),
    "cenario/cogumelos": (16, 10, B, "estatico", 3), "cenario/toco": (24, 16, (B, F), "estatico", 2),
    "cenario/vitoria_regia": (32, 8, (F, B), "anim", 16), "folhas_agua": (16, 6, F, "anim", 16),
    "ambiente/decalques_brejo": (8, 8, None, "estatico"), "ambiente/vagalume": (8, 8, None, "anim", 16),
    "fundo/brejo_longe": (512, 90, None, "estatico"), "fundo/brejo_perto": (512, 75, None, "estatico"),
    "fundo/nevoa": (128, 16, None, "estatico"),
})
TAMANHO_EXATO.update({"tileset_brejo": (64, 160), "tileset_grama_umida": (64, 160)})
# --- torre (revisao_34_torre_decor.py)
CATALOGO.update({
    "cenario/estante": (32, 48, B, "estatico", 2), "cenario/barril": (16, 18, B, "estatico", 2),
    "cenario/barris_pilha": (40, 32, B, "estatico", 1), "cenario/armadura": (30, 46, P, "anim", 16),
    "cenario/correntes": (24, 48, P, "anim", 16), "cenario/corrente_elo": (24, 16, P, "estatico", 1),
    "cenario/tapecaria": (24, 56, B, "anim", 16), "cenario/caixotes": (32, 32, B, "estatico", 2),
    "cenario/retrato_rei": (24, 30, B, "estatico", 1), "cenario/janela_grade": (24, 32, P, "anim", 16),
    "cenario/teia": (32, 32, None, "anim", 16), "cenario/velas": (16, 16, B, "anim", 16),
    "cenario/candelabro": (18, 40, P, "anim", 16), "cenario/escudo": (28, 28, P, "estatico", 3),
})


def _hex(c):
    return "%02x%02x%02x" % c[:3]


def _deduz(w, h):
    if w % h == 0 and w > h:
        return (h, h, None, "anim" if w // h >= N else "estatico")
    return (w, h, None, "estatico")


def _spec(nome):
    """(spec do catalogo ou None, nome da peca base); <nome>_poente herda o de <nome>."""
    if nome in CATALOGO:
        return CATALOGO[nome], nome
    base = nome[:-len(SUFIXO_POENTE)]
    if nome.endswith(SUFIXO_POENTE) and base in CATALOGO:
        return CATALOGO[base], base
    return None, nome


def _confere_alfa_poente(img, path, res):
    """Cada faixa de <nome>_poente.png tem de ter o alfa de <nome>.png (mesma pasta)."""
    base_path = path[:-len(SUFIXO_POENTE + ".png")] + ".png"
    if not os.path.exists(base_path):
        return
    base = Image.open(base_path)
    if base.mode != "RGBA":
        base = base.convert("RGBA")
    W, Hh = base.size
    if img.size[0] != W or img.size[1] % Hh:
        res["problemas"].append("poente: %dx%d nao e a base %dx%d empilhada" % (
            img.size[0], img.size[1], W, Hh))
        return
    alfa = base.getchannel("A").tobytes()
    ruins = [k for k in range(img.size[1] // Hh)
             if img.crop((0, k * Hh, W, (k + 1) * Hh)).getchannel("A").tobytes() != alfa]
    if ruins:
        res["problemas"].append("poente: alfa das faixas %s difere de %s (rode de novo o script"
                                " que gera o _poente)" % (ruins, os.path.basename(base_path)))
    else:
        res["info"].append("poente: %d faixas com o alfa da base" % (img.size[1] // Hh))


def _quadros(img, fw, fh):
    """Lista de linhas; cada linha e uma lista de quadros (tuplas de pixels, alfa 0 vira None)."""
    W, Hh = img.size
    px = img.load()
    linhas = []
    for qy in range(0, Hh - fh + 1, fh):
        linha = []
        for qx in range(0, W - fw + 1, fw):
            q = []
            for y in range(qy, qy + fh):
                q.append(tuple(px[x, y] if px[x, y][3] else None for x in range(qx, qx + fw)))
            linha.append(tuple(q))
        linhas.append(linha)
    return linhas


def _forma(q):
    """Quadro recortado na caixa dos pixels opacos (para achar o mesmo desenho deslocado)."""
    ys = [y for y, r in enumerate(q) if any(p is not None for p in r)]
    if not ys:
        return ()
    xs = [x for x in range(len(q[0])) if any(r[x] is not None for r in q)]
    return tuple(tuple(q[y][min(xs):max(xs) + 1]) for y in range(min(ys), max(ys) + 1))


def _beirada(q):
    """Cores dos pixels opacos que encostam (4 vizinhos) no vazio ligado a borda do quadro."""
    fh, fw = len(q), len(q[0])
    fora, pilha = set(), []
    for x in range(fw):
        pilha += [(x, 0), (x, fh - 1)]
    for y in range(fh):
        pilha += [(0, y), (fw - 1, y)]
    while pilha:
        x, y = pilha.pop()
        if (x, y) in fora or not (0 <= x < fw and 0 <= y < fh) or q[y][x] is not None:
            continue
        fora.add((x, y))
        pilha += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    cores = []
    for y in range(fh):
        for x in range(fw):
            if q[y][x] is None:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x + dx, y + dy)
                if not (0 <= n[0] < fw and 0 <= n[1] < fh) or n in fora:
                    cores.append(_hex(q[y][x]))
                    break
    return cores


def verifica(rel, path):
    """Devolve dict com 'problemas' (reprovacoes), 'avisos' e 'info' da peca."""
    img = Image.open(path)
    res = {"rel": rel, "problemas": [], "avisos": [], "info": []}
    if img.mode != "RGBA":
        img = img.convert("RGBA")
    W, Hh = img.size
    nome = rel[:-4]
    spec, base = _spec(nome)
    if spec is None:
        spec = _deduz(W, Hh)
        res["avisos"].append("sem catalogo (quadro deduzido %dx%d)" % spec[:2])
    fw, fh, familia, tipo = spec[:4]
    por_linha = spec[4] if len(spec) > 4 else None
    res["info"].append("%dx%d, quadro %dx%d" % (W, Hh, fw, fh))
    if base != nome:
        res["info"].append("catalogo herdado de %s" % base)
    if nome.endswith(SUFIXO_POENTE):
        _confere_alfa_poente(img, path, res)
    if nome in TAMANHO_EXATO and (W, Hh) != TAMANHO_EXATO[nome]:
        res["problemas"].append("tamanho: %dx%d, esperado exatamente %dx%d" % (
            (W, Hh) + TAMANHO_EXATO[nome]))

    # 1) e 2) paleta e alfa
    fora_pal, meio_alfa = {}, 0
    dados = img.tobytes()
    for i in range(0, len(dados), 4):
        p = tuple(dados[i:i + 4])
        a = p[3]
        if a == 0:
            continue
        if a != 255:
            meio_alfa += 1
        if p[:3] not in PAL:
            fora_pal[_hex(p)] = fora_pal.get(_hex(p), 0) + 1
    if fora_pal:
        top = sorted(fora_pal.items(), key=lambda kv: -kv[1])[:6]
        res["problemas"].append("paleta: %d px fora da Endesga 32 (%s)" % (
            sum(fora_pal.values()), ", ".join("%s x%d" % kv for kv in top)))
    if meio_alfa:
        res["problemas"].append("alfa: %d px com alfa entre 1 e 254" % meio_alfa)

    if W % fw or Hh % fh:
        res["problemas"].append("estrutura: %dx%d nao divide em quadros de %dx%d" % (W, Hh, fw, fh))
        return res
    linhas = _quadros(img, fw, fh)
    nq = len(linhas[0])
    res["info"].append("%d quadros x %d linhas" % (nq, len(linhas)))
    if por_linha is not None and nq != por_linha:
        res["problemas"].append("tamanho: %d quadros por linha, o jogo espera %d" % (nq, por_linha))

    # 3) quadros distintos por bloco de 16
    if tipo.startswith("anim"):
        ini = 1 if tipo == "anim+1" else 0
        if (nq - ini) < N:
            res["problemas"].append("quadros: so %d quadros de animacao (minimo %d)" % (nq - ini, N))
        for li, linha in enumerate(linhas):
            for b0 in range(ini, nq - N + 1, N):
                bloco = linha[b0:b0 + N]
                ids, vistos = [], {}
                for q in bloco:
                    ids.append(vistos.setdefault(q, len(vistos)))
                dist = len(vistos)
                formas = len({_forma(q) for q in bloco})
                onde = "bloco %d-%d%s" % (b0, b0 + N - 1, (" linha %d" % li) if len(linhas) > 1 else "")
                if dist < MIN_DISTINTOS:
                    if base in EXCECOES_QUADROS:
                        res["info"].append("excecao (%s): %s com %d distintos" % (
                            EXCECOES_QUADROS[base], onde, dist))
                    else:
                        res["problemas"].append("quadros: %s com %d desenhos distintos (min %d) %s" % (
                            onde, dist, MIN_DISTINTOS, ids))
                elif formas < MIN_DISTINTOS and base not in EXCECOES_QUADROS:
                    res["avisos"].append("quadros: %s tem %d distintos mas so %d desenhos se"
                                         " descontar deslocamento" % (onde, dist, formas))
                if li == 0 and b0 == ini and dist >= MIN_DISTINTOS and formas >= MIN_DISTINTOS:
                    res["info"].append("%s: %d distintos" % (onde, dist))

    # 4) contorno da familia
    if familia is not None:
        aceitas = familia if isinstance(familia, tuple) else (familia,)
        alvo = {CONTORNOS[f] for f in aceitas}
        cont = {}
        for linha in linhas:
            for q in linha:
                for c in _beirada(q):
                    cont[c] = cont.get(c, 0) + 1
        total = sum(cont.values())
        if total:
            dom, ndom = max(cont.items(), key=lambda kv: kv[1])
            na_fam = sum(cont.get(c, 0) for c in alvo)
            frac = na_fam / total
            esperado = "/".join(CONTORNOS[f] for f in aceitas)
            top = ", ".join("%s %d%%" % (c, round(100 * n / total)) for c, n in
                            sorted(cont.items(), key=lambda kv: -kv[1])[:4])
            if dom not in alvo or frac < LIMITE_CONTORNO:
                res["problemas"].append("contorno: familia %s espera %s, beirada tem %d%% (%s)" % (
                    "/".join(aceitas), esperado, round(100 * frac), top))
            else:
                res["info"].append("contorno %s %d%% (%s)" % (esperado, round(100 * frac), top))
    return res


def main(argv):
    filtros = [a for a in argv if not a.startswith("--")]
    so_rep = "--so-reprovados" in argv
    detalhe = "--detalhe" in argv
    estrito = "--estrito" in argv
    pecas = []
    for d, _, fs in os.walk(ARTE):
        for f in fs:
            if f.lower().endswith(".png"):
                rel = os.path.relpath(os.path.join(d, f), ARTE).replace("\\", "/")
                if not filtros or any(t in rel for t in filtros):
                    pecas.append((rel, os.path.join(d, f)))
    pecas.sort()
    reprovados = {}
    n_av = 0
    print("Verificador da arte: %d PNGs em assets/sprites/arte" % len(pecas))
    print("regras: Endesga 32, alfa 0/255, >= %d distintos por bloco de %d, contorno da familia"
          " >= %d%% da beirada, alfa do _poente = base, tamanhos do catalogo" % (
              MIN_DISTINTOS, N, round(100 * LIMITE_CONTORNO)))
    print("-" * 78)
    for rel, path in pecas:
        r = verifica(rel, path)
        ok = not r["problemas"]
        n_av += len(r["avisos"])
        if not ok:
            reprovados[rel] = r["problemas"]
        if so_rep and ok:
            continue
        print("%s %s  [%s]" % ("OK  " if ok else "FALHA", rel, "; ".join(r["info"][:2])))
        for p in r["problemas"]:
            print("      x " + p)
        for a in r["avisos"]:
            print("      ! " + a)
        if detalhe:
            for i in r["info"][2:]:
                print("      . " + i)
    print("-" * 78)
    print("RESUMO: %d aprovados, %d reprovados, %d avisos" % (
        len(pecas) - len(reprovados), len(reprovados), n_av))
    por_item = {}
    for rel, probs in reprovados.items():
        for p in probs:
            lst = por_item.setdefault(p.split(":")[0], [])
            if rel not in lst:
                lst.append(rel)
    for item in ("paleta", "alfa", "estrutura", "tamanho", "poente", "quadros", "contorno"):
        if item in por_item:
            print("  %-9s (%d): %s" % (item, len(por_item[item]), ", ".join(por_item[item])))
    return 1 if (estrito and reprovados) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
