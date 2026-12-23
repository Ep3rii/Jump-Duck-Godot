"""Trecho 3, o claustro a ceu aberto: tres tanques. O primeiro, vazio, enche pelo registro do fundo e
devolve o pato a borda; o da fonte so se cruza mergulhando sob o pedestal e, esvaziado, abre o tunel do
fundo; o terceiro enche como o primeiro. O nivel fica ate alguem girar de novo (decisao do dono)."""
from gerar_partes.tiles import meio, px
from gerar_partes.valores_godot import NPA, PSA, R2, V2
from trono_longo_partes.medidas import CLAUSTRO, NOBRE, Y

FUNDO = NOBRE + 9
PROFUNDIDADE = 8  # blocos de agua com o tanque cheio: a linha fica 1 abaixo da borda
TANQUES = {"TanqueEntrada": (206, 225, False), "TanqueFonte": (232, 261, True), "TanqueSaida": (270, 284, False)}
PEDESTAL = (246, 251)  # desce 3 blocos dentro da agua
MURO = (262, 266)  # alto demais para passar por cima: so pelo tunel
TUNEL = (262, 269)


def monta_claustro(f):
    m = f.mapa
    m.vazio(CLAUSTRO[0], 0, CLAUSTRO[1], 1)  # sem teto: o ceu (Fundo.ceu_aberto) e a garoa
    m.chao(CLAUSTRO[0], CLAUSTRO[1], NOBRE)
    for c0, c1, _ in TANQUES.values():
        m.vazio(c0, NOBRE, c1, FUNDO - 1)
    m.bloco(MURO[0], NOBRE - 6, MURO[1], NOBRE - 1)
    m.vazio(TUNEL[0], FUNDO - 3, TUNEL[1], FUNDO - 1)
    # o pedestal fica na frente da linha da agua (como as paredes do covil da fase 4)
    f.camada("Pedestal", "pedra_solida", z=-470).bloco(PEDESTAL[0], NOBRE - 6, PEDESTAL[1], NOBRE + 3)
    f.fundo.lance(214, FUNDO, 9, -1)
    f.fundo.lance(240, FUNDO, 9, -1)
    m.bloco(259, NOBRE, 261, NOBRE)  # a beira do registro da fonte
    f.fundo.patamar(253, 255, NOBRE + 5)  # quebra a queda de quem esvaziou o tanque


def objetos_do_claustro(f):
    tanques = {nome: "../../" + f.add("tanque_agua", px(c0), px(FUNDO), nome=nome, tiles_w=c1 - c0 + 1,
                                      tiles_h=PROFUNDIDADE, estilo="lago", comeca_cheio=cheio)
               for nome, (c0, c1, cheio) in TANQUES.items()}
    tunel = "../../" + f.add("porta", px(TUNEL[0]), px(FUNDO), nome="ComportaTunel", estilo_grade=True)
    saida = "../../" + f.add("porta", px(TUNEL[1]), px(FUNDO), nome="ComportaSaida", estilo_grade=True,
                             abre_com_sinal=False)
    # o registro da saida fecha o caminho de volta: o ponto de volta passa para dentro do tanque, longe do
    # registro (reaparecer em cima dele o giraria de novo)
    volta = "../../" + f.add("checkpoint", meio(279), px(FUNDO), nome="CheckpointTanque")
    f.add("acionador_toque", meio(222), px(FUNDO), nome="RegistroEntrada", alvos=NPA([tanques["TanqueEntrada"]]))
    f.add("acionador_toque", meio(260), Y, nome="RegistroFonte", alvos=NPA([tanques["TanqueFonte"], tunel]))
    f.add("acionador_toque", meio(281), px(FUNDO), nome="RegistroSaida",
          alvos=NPA([volta, tanques["TanqueSaida"], saida]))
    f.add("checkpoint", meio(229), Y)
    f.add("checkpoint", meio(287), Y)
    f.add("flor", meio(268), Y)
    x = px(294)
    f.add("rei_passagem", x, -40, nome="ReiPassagem", gatilho=R2((px(288), Y - 16, 96, 32)),
          zona_tensa=R2((0, 0, 0, 0)), entrada=V2((x, -40)), parada=V2((x, Y - 150)), saida=V2((x, -64)),
          ponto_camera=V2((x - 64, Y - 110)),
          falas=PSA(["REI GAVIÃO: UM PATO MOLHADO NO MEU CLAUSTRO? HA!",
                     "REI GAVIÃO: SIGA ATÉ A SALA DO TRONO... SE TIVER CORAGEM!"]))
