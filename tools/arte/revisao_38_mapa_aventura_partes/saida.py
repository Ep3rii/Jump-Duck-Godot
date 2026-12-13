"""Gravacao das pecas (PNG 1:1, JSON dos pontos) e a previa ampliada com os marcos por cima."""
import json
import os

from pixelkit.canvas import Canvas
from pixelkit.png import escreve_png
from pixelkit.protecao import caminho_relativo_arte, editado_a_mao, forcado, registra_no_manifesto
from revisao_38_mapa_aventura_partes.medidas import COR, LADO_MARCO, PONTOS_FASES

ESCALA_PREVIA = 4
# estado de exemplo de cada ponto na previa (indice do quadro em mapa_marcos.png):
# tres fases concluidas, a quarta liberada e selecionada, o resto trancado
ESTADOS_NA_PREVIA = [3, 3, 3, 0, 1, 1, 1, 1, 1, 1]
QUADRO_SELECAO = 2
PONTO_SELECIONADO = 3


def grava_png_da_arte(canvas: Canvas, caminho: str) -> bool:
    """Grava 1:1 (sem a reducao do Canvas.save: o mapa ja e desenhado em pixels do jogo) e
    respeita a protecao de arte editada a mao (tools/arte/gerados.json)."""
    rel = caminho_relativo_arte(caminho)
    if rel is None:
        raise ValueError("caminho fora de assets/sprites/arte: %s" % caminho)
    if editado_a_mao(caminho) and not forcado(rel):
        print("PROTEGIDO: assets/sprites/arte/%s foi editado a mao; nao sobrescrevi "
              "(rode com --forcar=%s para trocar)" % (rel, rel))
        return False
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    escreve_png(caminho, canvas.px, canvas.w, canvas.h)
    registra_no_manifesto(rel, caminho)
    return True


def grava_json_dos_pontos(caminho: str, pontinhos: list[tuple[int, int]]) -> None:
    """{"pontos": centro de cada fase, "trilha": canto de cima a esquerda de cada pontinho 2x2}."""
    conteudo = {"pontos": [list(p) for p in PONTOS_FASES], "trilha": [list(p) for p in pontinhos],
                "lado_marco": LADO_MARCO}
    with open(caminho, "w", encoding="utf-8", newline="\n") as arquivo:
        json.dump(conteudo, arquivo, separators=(", ", ": "))
        arquivo.write("\n")


def _marco(tira: Canvas, indice: int) -> Canvas:
    marco = Canvas(LADO_MARCO, LADO_MARCO)
    for y in range(LADO_MARCO):
        for x in range(LADO_MARCO):
            marco.px[y][x] = tira.px[y][indice * LADO_MARCO + x]
    return marco


def previa(mapa: Canvas, tira: Canvas, caminho: str) -> None:
    """Mapa com marcos de exemplo e, embaixo, a tira dos 4 marcos; tudo ampliado."""
    com_marcos = Canvas(mapa.w, mapa.h + LADO_MARCO + 4)
    com_marcos.fill(com_marcos.mask_rect(0, 0, com_marcos.w, com_marcos.h), COR["pedra_escura"])
    com_marcos.blit(mapa, 0, 0)
    for i, (cx, cy) in enumerate(PONTOS_FASES):
        canto = (cx - LADO_MARCO // 2, cy - LADO_MARCO // 2)
        com_marcos.blit(_marco(tira, ESTADOS_NA_PREVIA[i]), *canto)
        if i == PONTO_SELECIONADO:
            com_marcos.blit(_marco(tira, QUADRO_SELECAO), *canto)
    com_marcos.blit(tira, 2, mapa.h + 2)
    ampliada = Canvas(com_marcos.w * ESCALA_PREVIA, com_marcos.h * ESCALA_PREVIA)
    ampliada.blit(com_marcos, 0, 0, ESCALA_PREVIA)
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    escreve_png(caminho, ampliada.px, ampliada.w, ampliada.h)
