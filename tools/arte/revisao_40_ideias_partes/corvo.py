"""Corvo da torre, ave de caca a servico do Rei Gaviao: o mesmo boneco de poligonos do
gaviaozinho (revisao_02_inimigos_partes/ave.py), um pouco menor, preto-azulado com reflexo roxo,
bico e pernas cinza-chumbo e olho VERMELHO. Olha para a DIREITA (o jogo espelha).

Tira: voo 0-15 (a batida de asa do gaviaozinho), mergulho 16-31 (em diagonal,
ave_mergulho.py) e derrota 32-47 (rodopio com olhos em X, penas soltando, some em quadriculado).
Quadro: a janela comum das 48 poses com 1 px de margem (montagem.monta_ave); o pivo e o meio do
corpo, devolvido pela montagem."""
from revisao_02_inimigos_partes.ave import ESP_GAV
from revisao_02_inimigos_partes.ave_mergulho import ave_mergulho
from revisao_02_inimigos_partes.cores import AMARELO, LARANJA, OURO, PRETO
from revisao_02_inimigos_partes.gaviaozinho import ave_derrota, gav_voo
from revisao_02_inimigos_partes.grade import pixels
from revisao_02_inimigos_partes.montagem import esp_grande, monta_ave
from pixelkit.paleta import hexc

NOITE, AZUL_NOITE, ARDOSIA, LUZ_ARDOSIA = hexc("181425"), hexc("262b44"), hexc("3a4466"), hexc("5a6988")
ROXO, CHUMBO, CHUMBO_CLARO = hexc("68386c"), hexc("8b9bb4"), hexc("c0cbdc")
OLHO_VERMELHO = hexc("e43b44")

ESP_CORVO = dict(
    ESP_GAV, k=0.92, cauda_len=8.6,
    corpo=ARDOSIA, asa=AZUL_NOITE, asa_longe=NOITE, peito=None, cabeca=ARDOSIA, cauda=AZUL_NOITE,
    luz={ARDOSIA: LUZ_ARDOSIA, AZUL_NOITE: ROXO}, junta=NOITE, ponta=None, rosto=ARDOSIA,
    sobrancelha=AZUL_NOITE,  # NOITE e o PRETO do olho: a sobrancelha ficaria vermelha
)
# o bico e as pernas do boneco saem amarelo/laranja (gavioes); no corvo sao cinza-chumbo
TROCA_DO_BICO = {AMARELO: CHUMBO_CLARO, OURO: CHUMBO, LARANJA: LUZ_ARDOSIA}
TROCA_DA_PATA = {LARANJA: LUZ_ARDOSIA, AMARELO: CHUMBO}


def _tinge(cv):
    """Bico e pernas cinza, olho (e o X da derrota) vermelho."""
    for y, x in pixels(cv):
        parte, cor = cv.part[y][x], cv.px[y][x]
        if parte == "bico" and cor in TROCA_DO_BICO:
            cv.px[y][x] = TROCA_DO_BICO[cor]
        elif parte == "pata" and cor in TROCA_DA_PATA:
            cv.px[y][x] = TROCA_DA_PATA[cor]
        elif parte == "olho" and cor == PRETO:
            cv.px[y][x] = OLHO_VERMELHO
    return cv


def corvo_tira(especie=ESP_CORVO):
    """(48 quadros recortados, (largura, altura), pivo do corpo no quadro final)."""
    e = esp_grande(especie)
    qs = ([gav_voo(i, e) for i in range(16)] + [ave_mergulho(i, e) for i in range(16)]
          + [ave_derrota(i, e) for i in range(16)])
    qs = [_tinge(q) for q in qs]
    quadros, tamanho, pivos = monta_ave([("PIVO", qs, e["piv"])])
    return quadros, tamanho, pivos["PIVO"]
