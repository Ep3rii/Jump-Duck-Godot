"""Horizonte do topo da torre (fase 10): mar de nuvens visto de cima, picos e torres distantes."""
import math

from pixelkit.canvas import Canvas
from revisao_43_horizontes_partes.formas import camada_vazia, sombreia_silhueta
from revisao_43_horizontes_partes.medidas import ALTURA, COR, LARGURA, ruido_fixo, ruido_suave
from revisao_43_horizontes_partes.relevo import linha_de_crista, pinta_cordilheira

FORA = 260  # y abaixo da peca: onde a cordilheira nao aparece
PICOS_LONGE = [(0, 78), (22, 66), (48, 90), (60, FORA), (300, FORA), (318, 88), (338, 72), (352, 80),
               (372, 70), (404, 96), (420, FORA), (438, FORA), (450, 90), (468, 74), (480, 78)]
ESPINHACOS_LONGE = [(22, 0.6), (338, 0.3), (372, 0.7), (468, 0.5)]
PICO_GRANDE = [(0, FORA), (140, FORA), (150, 104), (176, 66), (186, 60), (206, 22), (213, 18), (222, 38),
               (236, 52), (246, 50), (272, 88), (284, 112), (300, FORA), (480, FORA)]
ESPINHACOS_DO_PICO = [(176, -0.5), (213, -0.1), (246, 0.6)]
# bancos do fundo para a frente: (y da crista, raio dos tufos, (luz, corpo, sombra), semente)
BANCOS_LONGE = [(85, 5, ("trigo", "gelo", "gelo"), 1), (90, 7, ("trigo", "gelo", "nevoa"), 2),
                (97, 9, ("branco", "gelo", "nevoa"), 3)]
BANCOS_PERTO = [(105, 12, ("branco", "gelo", "nevoa"), 4), (116, 16, ("branco", "gelo", "nevoa"), 5),
                (130, 20, ("gelo", "nevoa", "ardosia"), 6), (147, 25, ("gelo", "nevoa", "ardosia"), 7),
                (168, 30, ("nevoa", "ardosia", "ardosia"), 8)]
# pinaculos com torre: (x, y do topo da rocha, meia largura no pe, altura da torre)
PINACULOS = [(292, 70, 13, 24), (318, 84, 9, 14)]


def horizonte_do_topo(com_marco: bool) -> Canvas:
    tela = camada_vazia()
    pinta_cordilheira(tela, linha_de_crista(PICOS_LONGE, 1.0, 71, suave=False), ESPINHACOS_LONGE,
                      ("nevoa", "ardosia"), ("gelo", "nevoa"), 76)
    for banco in BANCOS_LONGE:
        _pinta_banco(tela, *banco)
    if com_marco:
        pinta_cordilheira(tela, linha_de_crista(PICO_GRANDE, 1.4, 81, suave=False), ESPINHACOS_DO_PICO,
                          ("ardosia", "noite"), ("branco", "nevoa"), 44)
        for pinaculo in PINACULOS:
            _pinta_pinaculo(tela, *pinaculo)
    for banco in BANCOS_PERTO:
        _pinta_banco(tela, *banco)
    return tela


def _pinta_banco(tela: Canvas, y_crista: int, raio: int, tons: tuple[str, str, str], semente: int) -> None:
    """Banco de nuvens: crista de tufos com a luz da esquerda e, embaixo, a sombra em outros tufos."""
    luz, corpo, sombra = tons
    crista = _crista_de_tufos(y_crista, raio, semente)
    borda_da_sombra = _crista_de_tufos(y_crista + round(raio * 0.75), round(raio * 0.8), semente + 20)
    for x in range(LARGURA):
        topo, lado = crista[x]
        fio_de_luz = 0 if lado > 0.35 else 1 + round(raio * 0.16 * (1 - abs(lado + 0.3)))
        for y in range(topo, ALTURA):
            cor = luz if y < topo + fio_de_luz else (sombra if y > max(topo + 2, borda_da_sombra[x][0]) else corpo)
            tela.set(x, y, COR[cor])


def _crista_de_tufos(y_crista: int, raio: int, semente: int) -> list[tuple[int, float]]:
    """Por coluna: (y do tufo mais alto, posicao -1..1 dentro dele: esquerda negativa)."""
    tufos = []
    cx = 0.0
    i = 0
    while cx < LARGURA:
        tamanho = raio * (0.55 + 0.75 * ruido_fixo(i, 1, semente))
        onda = math.sin(cx / 41.0 + semente * 1.7) * raio * 0.35
        tufos.append((cx, y_crista + raio + onda, tamanho))
        cx += tamanho * (0.9 + 0.5 * ruido_fixo(i, 2, semente))
        i += 1
    # copias uma largura para cada lado: o banco emenda nas beiradas
    tufos = [(x + volta * LARGURA, y, tamanho) for volta in (-1, 0, 1) for x, y, tamanho in tufos]
    return [min(_topo_do_tufo(x, *tufo) for tufo in tufos) for x in range(LARGURA)]


def _topo_do_tufo(x: int, cx: float, cy: float, tamanho: float) -> tuple[int, float]:
    """Topo do tufo nesta coluna (um pouco achatado); fora dele, desce afastando."""
    lado = (x + 0.5 - cx) / tamanho
    if abs(lado) >= 1:
        return round(cy + (abs(lado) - 1) * tamanho), math.copysign(1.0, lado)
    altura = 0.85 * tamanho * math.sqrt(1 - lado * lado)
    return round(cy - altura), lado


def _pinta_pinaculo(tela: Canvas, x: int, topo: int, meia_no_pe: int, altura_da_torre: int) -> None:
    """Agulha de rocha com uma torrezinha de telhado em cone e uma janela acesa."""
    camada = camada_vazia()
    for y in range(topo, topo + 50):
        meia = 4 + (meia_no_pe - 4) * (y - topo) / 34
        esquerda = round(x - meia - 2 * ruido_suave(y / 8.0, x))
        direita = round(x + meia + 2 * ruido_suave(y / 8.0, x + 9))
        camada.fill(camada.mask_rect(esquerda, y, direita - esquerda, 1), COR["ardosia"])
    base_do_telhado = topo - altura_da_torre
    meia_torre = 2 + altura_da_torre // 10
    camada.fill(camada.mask_rect(x - meia_torre, base_do_telhado, 2 * meia_torre, altura_da_torre), COR["ardosia"])
    camada.fill(camada.mask_rect(x - meia_torre - 1, base_do_telhado, 2 * meia_torre + 2, 3), COR["ardosia"])
    sombreia_silhueta(camada, "nevoa", "noite", 1, meia_torre)
    telhado = [(x - meia_torre - 2, base_do_telhado), (x, base_do_telhado - altura_da_torre // 2 - 1),
               (x + meia_torre + 2, base_do_telhado)]
    for px, py in camada.mask_poly(telhado):
        camada.set(px, py, COR["roxo" if px < x else "breu"])
    camada.fill(camada.mask_rect(x - 1, base_do_telhado + 6, 2, 3), COR["brasa"])
    tela.blit(camada, 0, 0)
