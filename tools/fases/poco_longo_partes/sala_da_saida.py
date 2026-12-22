"""No alto, a boca do poco e a sala da saida: o Rei desce pela claraboia e provoca, tres pedras cruzam a
agua e o portao de ferro fecha a saida (pedido do dono de 2026-12-22, no lugar da porta grande). A chave
fica nesta mesma sala: a agua so sobe, e uma chave deixada la embaixo prenderia o pato aqui."""
from gerar_partes.tiles import meio, px
from gerar_partes.valores_godot import R2, V2
from poco_longo_partes.medidas import COLUNAS, POCO, SALA_DA_SAIDA, cava, laje, pedra_solta, reserva

TAPETE = 50  # daqui ate a saida a musica volta ao normal
CLARABOIA = (50, 53)
X_DO_REI = px(52)
PORTAO = 54  # primeira das 3 colunas
VAO_DO_PORTAO = 4  # linhas livres embaixo da torre
PRATELEIRAS = ((9, 10, 12), (6, 5, 7))  # os dois pulos ate a chave: linha e colunas
MARGEM = 39  # o piso da direita entra um pouco por cima da boca


def _rei(f):
    f.add("rei_passagem", X_DO_REI, -40, nome="ReiPassagem",
          gatilho=R2((72, px(SALA_DA_SAIDA) - 24, 232, 32)), zona_tensa=R2((0, 32, px(TAPETE), 168)),
          entrada=V2((X_DO_REI, -40)), parada=V2((X_DO_REI, 84)), saida=V2((X_DO_REI, -64)),
          ponto_camera=V2((X_DO_REI - 64, 108)))


def _portao_e_chave(f, piso):
    f.mapa.bloco(PORTAO, 2, PORTAO + 2, piso - VAO_DO_PORTAO - 1)  # a torre que guarda a grade
    f.add("portao_de_ferro", px(PORTAO), px(piso), nome="PortaoDeFerro")
    f.add("saida", px(COLUNAS) - 16, px(piso), nome="Saida", direcao=1, invisivel=True)
    for linha, c0, c1 in PRATELEIRAS:
        laje(f, linha, c0, c1)
        reserva(f, c0, linha - 3, c1, linha)  # nada tampa a subida
    linha, c0, _ = PRATELEIRAS[-1]
    f.add("chave", meio(c0 + 1), px(linha), nome="ChaveDoPortao")


def monta_sala_da_saida(f):
    m, piso = f.mapa, SALA_DA_SAIDA
    cava(f, 1, piso, COLUNAS - 2, piso - 2)
    m.bloco(MARGEM, piso, POCO[1], piso)
    m.vazio(CLARABOIA[0], 0, CLARABOIA[1], 1)
    f.abertura(COLUNAS - 1, piso)
    m.tapete(TAPETE, COLUNAS - 1, piso, ponta_dir=False)
    f.add("checkpoint", meio(15), px(piso))
    for coluna in (21, 27, 33):
        pedra_solta(f, piso, coluna, 3)
    f.add("flor", meio(28), px(piso))
    f.add("gaviaozinho", meio(45), px(piso) - 20, alcance=32.0)
    _portao_e_chave(f, piso)
    _rei(f)
    for x in (X_DO_REI - 56, X_DO_REI + 8):
        f.tocha(x, 152)
