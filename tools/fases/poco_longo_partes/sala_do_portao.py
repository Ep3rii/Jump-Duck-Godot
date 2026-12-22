"""No alto, a boca do poco e a sala do portao: o Rei desce pela claraboia e provoca, tres pedras cruzam a
agua e a porta grande abre com a chave dourada (pedido 2026-12-13, mantido)."""
from gerar_partes.tiles import meio, px
from gerar_partes.valores_godot import NP, R2, V2
from poco_longo_partes.medidas import COLUNAS, POCO, SALA_DO_PORTAO, cava, pedra_solta

PORTA_COL = 55  # primeira coluna da porta grande (64x96)
CLARABOIA = (50, 53)
X_DO_REI = px(52)
MARGEM = 39  # o piso da direita entra um pouco por cima da boca


def _rei(f):
    f.add("rei_passagem", X_DO_REI, -40, nome="ReiPassagem", porta_da_saida=NP("../../Mecanicas/PortaTopo"),
          gatilho=R2((72, px(SALA_DO_PORTAO) - 24, 232, 32)), zona_tensa=R2((0, 32, px(COLUNAS), 168)),
          entrada=V2((X_DO_REI, -40)), parada=V2((X_DO_REI, 84)), saida=V2((X_DO_REI, -64)),
          ponto_camera=V2((X_DO_REI - 64, 108)))


def monta_sala_do_portao(f):
    m, piso = f.mapa, SALA_DO_PORTAO
    cava(f, 1, piso, COLUNAS - 2, piso - 2)
    m.bloco(MARGEM, piso, POCO[1], piso)
    m.vazio(CLARABOIA[0], 0, CLARABOIA[1], 1)
    m.bloco(PORTA_COL, 2, PORTA_COL + 3, 5)  # parede em cima da porta, ate o teto
    f.abertura(COLUNAS - 1, piso)
    m.tapete(PORTA_COL - 5, COLUNAS - 1, piso, ponta_dir=False)
    f.add("checkpoint", meio(15), px(piso))
    for coluna in (21, 27, 33):
        pedra_solta(f, piso, coluna, 3)
    f.add("flor", meio(28), px(piso))
    f.add("gaviaozinho", meio(45), px(piso) - 20, alcance=32.0)
    f.add("porta_trono", px(PORTA_COL) + 32, px(piso), nome="PortaTopo", entrar_ate=32.0, esconde_o_outro_lado=False)
    f.add("saida", px(COLUNAS) - 16, px(piso), nome="Saida", direcao=1, invisivel=True)
    _rei(f)
    for x in (X_DO_REI - 56, X_DO_REI + 8):
        f.tocha(x, 152)
