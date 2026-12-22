"""A torre mais alta: a arena aberta do Rei, igual a de antes (576 px, tres ressaltos finos, tres caixas), e a
saida para a cena final."""
from gerar_partes.tiles import meio, px
from gerar_partes.valores_godot import NP, PSA, PV2, R2
from topo_longo_partes.medidas import ARENA, ARENA_LINHA, COLUNAS

COL0 = 503  # primeira coluna da arena (barreira da entrada)
LARGURA = 576
COL_FIM = COL0 + LARGURA // 16
ALTURA_TELA_FASE = 270  # camera.gd: BASE / ZOOM
CHAO_NA_TELA = 190  # px do alto da arena ate o piso
VOO_DO_REI = 94  # px acima do piso
RESSALTO = ARENA_LINHA - 3
SAIDA_DA_BORDA = 120


def _luta(f):
    x0, x_fim, y = px(COL0), px(COL_FIM) - 16, px(ARENA_LINHA)
    for coluna in (COL0 + 3, COL0 + 16, COL0 + 29):
        f.mapa.patamar(coluna, coluna + 2, RESSALTO)
    f.add("caixa", meio(COL0 + 4), px(RESSALTO))
    f.add("caixa", meio(COL0 + 30), px(RESSALTO))
    f.add("caixa", x_fim - 32, y)
    f.add("flor", meio(COL0 + 17), px(RESSALTO))
    f.add("gaviao_chefe", x0 + LARGURA // 2, y - VOO_DO_REI, nome="Gaviao", limite_esq=float(x0 + 16),
          limite_dir=float(x_fim), chao=float(y), altura_voo=float(y - VOO_DO_REI),
          falas_inicio=PSA(["REI GAVIÃO: VOCÊ CHEGOU ATÉ AQUI?!", "A PATA É MINHA! DESTA VEZ EU NÃO VOU FUGIR!"]))
    f.add("arena_chefe", 0, 0, nome="ArenaChefe", retangulo=R2((x0, y - CHAO_NA_TELA, LARGURA, ALTURA_TELA_FASE)),
          tipo_portao="torre", portoes_invisiveis=True, portoes_entrada=PV2([(x0, y)]),
          portoes_saida=PV2([(x_fim, y)]), chefe=NP("../../Entidades/Gaviao"), reabrir_entrada=True)


def monta_arena(f):
    f.mapa.chao(ARENA[0], ARENA[1], ARENA_LINHA)
    f.abertura(COLUNAS - 1, ARENA_LINHA)
    f.mapa.tapete(ARENA[0] + 4, COL0 - 1, ARENA_LINHA)
    f.mapa.tapete(COL_FIM, COLUNAS - 2, ARENA_LINHA)
    f.add("vida", meio(498), px(ARENA_LINHA))
    f.add("checkpoint", meio(500), px(ARENA_LINHA))
    _luta(f)
    f.add("saida", px(COLUNAS) - SAIDA_DA_BORDA, px(ARENA_LINHA), nome="Saida")
