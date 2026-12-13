"""Escreve na cena a ParedeFalsa (scenes/parede_falsa.tscn: no jogo ela tira as celulas da camada
solida e as desenha na frente do pato, sem colisao) e a pena dourada."""
from brejo_fases_partes.texto_cena import garante_ext, poe_no, pos

PAREDE = "res://scenes/parede_falsa.tscn"
PENA = "res://scenes/pena_dourada.tscn"


def poe_esconderijo(s, cels, pena):
    """Celulas da parede falsa e a posicao da pena (idempotente)."""
    s, pid = garante_ext(s, "PackedScene", PAREDE, "pena_parede_falsa_cena")
    s, eid = garante_ext(s, "PackedScene", PENA, "pena_dourada")
    c0, r0 = min(c for c, _ in cels), min(r for _, r in cels)
    c1, r1 = max(c for c, _ in cels), max(r for _, r in cels)
    s = poe_no(s, "ParedeFalsa", "Mecanicas", inst=pid, props=[
        ("celulas", "Rect2i(%d, %d, %d, %d)" % (c0, r0, c1 - c0 + 1, r1 - r0 + 1))])
    return poe_no(s, "PenaDourada", "Itens", inst=eid, props=[("position", pos(*pena))])
