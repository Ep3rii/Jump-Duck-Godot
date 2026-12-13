"""Conferencias antes de gravar: NodePaths que apontam para nos da cena, itens e pato no chao,
tochas e decoracao fora dos tiles, lances finos sem tile por cima e gavioezinhos so sobre piso
reto. Cada funcao devolve a lista de erros."""
import itertools

from gerar_partes.catalogo_objetos import EM_PE, GAVIAOZINHO_MASK, GRUPO, TOCHA
from gerar_partes.colocacao_decor import decor_erro
from gerar_partes.decor_torre import DECOR_TORRE
from gerar_partes.tiles import FINO_PATAMAR, SOBE_DIR, SOBE_ESQ, T
from gerar_partes.valores_godot import NP, NPA


def nos_emitidos(fase):
    """Caminhos (relativos ao Level) de todos os nos que tscn() escreve."""
    nos = {"", "Parallax", "Moldura", "Moldura/ParedeEsq", "Moldura/ParedeDir", "Moldura/Teto",
           "Terreno", "Camera"}
    nos |= {nome for nome, m, z in fase.camadas_finas()}
    nos |= {nome for nome, m, ts in fase.extras}
    for tipo, nome, pos, props in fase.objs:
        nos.add(GRUPO[tipo])
        nos.add("%s/%s" % (GRUPO[tipo], nome))
    return nos


def _resolve_caminho(origem, caminho):
    """Caminho do no apontado (relativo ao Level), ou None se sobe alem da raiz."""
    atual = list(origem)
    for parte in caminho.split("/"):
        if parte in ("", "."):
            continue
        if parte != "..":
            atual.append(parte)
            continue
        if not atual:
            return None
        atual.pop()
    return "/".join(atual)


def _erros_de_caminho(nos, grupo, nome, chave, caminho):
    if caminho.startswith("/"):
        return ["%s/%s.%s: caminho absoluto '%s'" % (grupo, nome, chave, caminho)]
    alvo = _resolve_caminho([grupo, nome], caminho)
    if alvo is None or alvo not in nos:
        return ["%s/%s.%s: '%s' nao aponta para um no da cena" % (grupo, nome, chave, caminho)]
    return []


def _caminhos_das_props(props):
    """[(propriedade, NodePath)] de todas as props NP e NPA, na ordem."""
    pares = []
    for k, v in props.items():
        caminhos = [v] if isinstance(v, NP) else list(v) if isinstance(v, NPA) else []
        pares += [(k, c) for c in caminhos]
    return pares


def conferir_caminhos(fase):
    """Lista de erros: NodePath (NP/NPA) que nao aponta para um no emitido na mesma cena."""
    nos = nos_emitidos(fase)
    erros = []
    for tipo, nome, pos, props in fase.objs:
        for k, c in _caminhos_das_props(props):
            erros += _erros_de_caminho(nos, GRUPO[tipo], nome, k, c)
    return erros


def _erros_do_objeto(fase, tipo, nome, x, y, props):
    erros = []
    if tipo in EM_PE and not fase.apoio(x, y):
        erros.append("%s %s em (%s, %s) nao esta em cima de chao/degrau" % (tipo, nome, x, y))
    # (a pena dourada fica num nicho da ParedeFalsa: as celulas dela so saem no jogo)
    if tipo in EM_PE and tipo != "pena_dourada" and not fase.livre(x - 4, y - 12, x + 4, y, ignora_degraus=True):
        erros.append("%s %s em (%s, %s) esta dentro de um tile" % (tipo, nome, x, y))
    if tipo == "decoracao" and props.get("tipo") == TOCHA and not fase.livre(x - 4, y - 13, x + 4, y + 3):
        erros.append("tocha %s em (%s, %s) encosta num tile" % (nome, x, y))
    return erros


def conferir_desenho(fase):
    """Erros de desenho: item/pato/placa flutuando ou enterrado, chao do Terreno em cima de
    um lance fino, tochas encostando em tile, decoracao da torre fora do lugar."""
    erros = []
    for o in fase.objs:
        tipo, nome, (x, y), props = o
        e = decor_erro(fase, x, y, props["tipo"], props, sem=o) \
            if tipo == "decoracao" and props.get("tipo") in DECOR_TORRE else None
        if e:
            erros.append("decoracao %s em (%s, %s) %s" % (nome, x, y, e))
    erros += ["camada %s em %s por cima de um tile do Terreno" % (nome, c)
              for nome, m, ts in fase.extras for c in m.cells if c in fase.mapa.cells]
    for tipo, nome, (x, y), props in fase.objs:
        erros += _erros_do_objeto(fase, tipo, nome, x, y, props)
    erros += ["lance fino em %s por cima de um tile do Terreno" % (c,)
              for cam in (fase.fundo, fase.frente) for c in cam.cells if c in fase.mapa.cells]
    erros += conferir_gavioezinhos(fase)
    return erros


def _altura_da_patrulha(fase, x, y, x0, x1):
    """Como o _assenta: procura o chao ate 112 px abaixo; se o piso e reto na faixa toda, ele
    desce para 20 px acima dele, e a faixa e conferida ali."""
    for yy in range(int(y), int(y) + 113):
        if yy % T or fase.tile((int(x // T), yy // T)) is None:
            continue
        return yy - 20 if fase.piso_reto(x0, x1, yy) else y
    return y


def _degrau_na_faixa(fase, x0, x1, y, chao):
    """Primeira celula de degrau (solido ou fino) na faixa [x0, x1) da altura do corpo ate o chao."""
    colunas = list(range(int(x0), int(x1), 4)) + [int(x1) - 1]  # corpo em [x0, x1)
    linhas = range(int((y - 16) // T), int(chao // T) + 1)
    for xx, cy in itertools.product(colunas, linhas):
        t = fase.tile((int(xx // T), cy))
        if t is not None and (t in (SOBE_DIR, SOBE_ESQ) or t[1] in (9, 10) and t != FINO_PATAMAR):
            return (int(xx // T), cy)
    return None


def _erros_do_gaviaozinho(fase, nome, x, y, props):
    erros = []
    al = props.get("alcance", 64.0)
    x0, x1 = x - al - GAVIAOZINHO_MASK, x + al + GAVIAOZINHO_MASK
    if props.get("altura_voo", 20.0) > 0:
        y = _altura_da_patrulha(fase, x, y, x0, x1)
    chao = y + 20
    degrau = _degrau_na_faixa(fase, x0, x1, y, chao)
    if degrau is not None:
        erros.append("gaviaozinho %s em (%s, %s) alc %s: degrau %s na faixa %d..%d"
                     % (nome, x, y, al, degrau, x0, x1))
    if fase.tile((int(x // T), int(chao // T))) is not None and chao % T == 0 \
            and not fase.piso_reto(x0, x1, chao):
        erros.append("gaviaozinho %s em (%s, %s) alc %s: piso nao e reto em %d..%d"
                     % (nome, x, y, al, x0, x1))
    return erros


def conferir_gavioezinhos(fase):
    """Gaviaozinho nunca entre plataformas na diagonal: na faixa start_x +- alcance, com a
    mascara de +-8 px incluida, nao pode haver degrau (solido ou fino) da altura do corpo
    ate o chao. Se ha chao 20 px abaixo da origem (patrulha baixa, altura_voo), o piso tem
    de ser reto em toda a faixa (amostras a cada 4 px, degrau fino conta como lance)."""
    erros = []
    for tipo, nome, (x, y), props in fase.objs:
        if tipo == "gaviaozinho":
            erros += _erros_do_gaviaozinho(fase, nome, x, y, props)
    return erros
