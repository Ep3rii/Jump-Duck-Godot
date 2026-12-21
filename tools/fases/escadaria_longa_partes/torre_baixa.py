"""Trecho 1, o pe da torre: a escadaria de sempre (duas torres vai-e-volta ligadas por passarelas de
pedras que caem), agora na base da subida. Linhas da fase antiga + ANTIGA."""
from escadaria_longa_partes.andar import ANTIGA, LINHAS
from fases_torre_partes.escadas import passarela, pilar, vai_e_volta
from gerar_partes.tiles import meio, px
from gerar_partes.valores_godot import PSA


def _linha(antiga):
    return antiga + ANTIGA


def monta_torre_baixa(f):
    m = f.mapa
    m.chao(1, 38, _linha(76))
    f.abertura(0, _linha(76))
    passagens = [_linha(n) for n in (26, 46, 56)]
    pilar(f, 11, _linha(18), _linha(56), passagens=passagens)
    pilar(f, 28, _linha(18), _linha(72), passagens=passagens)
    vai_e_volta(f, 28, 39, _linha(76), 4, 1, pedras_em=(2,))
    passarela(f, 12, 27, _linha(56), vao=[(16, 2), (20, 2)])
    vai_e_volta(f, 0, 11, _linha(56), 2, -1, pedras_em=(0,), patamar_base=True)
    passarela(f, 12, 27, _linha(46), vao=[(15, 2), (19, 2)])
    vai_e_volta(f, 28, 39, _linha(46), 4, 1, pedras_em=(1,), patamar_base=True)
    passarela(f, 12, 27, _linha(26), vao=[(17, 2), (21, 2)])
    vai_e_volta(f, 0, 11, _linha(26), 2, -1, pedras_em=(0,), patamar_base=True)
    m.patamar(18, 20, _linha(43))  # ressalto da vida (pulo duplo)
    # a flor de quem desce: do patamar 56 para baixo, por degraus finos soltos
    m.patamar(1, 4, _linha(59))
    m.patamar(6, 9, _linha(62))
    m.bloco(11, _linha(16), 38, _linha(17))  # o piso inteiro que fecha o trecho
    m.tapete(0, 14, _linha(76), ponta_esq=False)  # emenda com a sala do trono


def objetos_da_torre_baixa(f):
    f.add("player", 56, px(_linha(76)))
    # a coruja so avisa: bicho nenhum ensina comando (regra do dono)
    f.add("animal", meio(38), px(_linha(71)), nome="Coruja", bicho="coruja",
          falas=PSA(["UH-UH! AS AVES DO REI VIGIAM|A ESCADARIA. CUIDADO!"]))
    f.add("flor", meio(20), px(_linha(76)))
    f.add("flor", meio(8), px(_linha(62)))
    f.add("vida", meio(19), px(_linha(43)))
    f.add("checkpoint", meio(26), px(_linha(56)))
    f.add("checkpoint", meio(26), px(_linha(26)))
    for coluna, linha, alcance in ((26, 76, 40.0), (10, 46, 32.0), (26, 46, 40.0)):
        f.add("gaviaozinho", meio(coluna), px(_linha(linha)) - 20, alcance=alcance)


assert _linha(81) == LINHAS, "a base antiga tem de encostar no fundo da sala"
