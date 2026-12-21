"""Guardas de caixa (scripts/objetos/guarda_caixas.gd) nas cenas montadas por texto: tutorial,
fase1 e fase2. A caixa arremessada no pulo duplo voa ~13 px acima do que o pato sobe de cima dela,
entao todo degrau que se sobe com caixa + pulo duplo tambem deixa a caixa parar la em cima (ou do
outro lado), onde o pato nao chega, e a fase travaria. A guarda devolve a caixa ao inicio quando
ela fica parada fora de 'alcance' e o pato esta em 'lado'.

Tabela de cada fase: (no, caixas, alcance (x, y, w, h), lado (x, y, w, h)). O alcance acaba onde a
caixa encosta na parede (parede - 8 + 1): 1 px a mais e ela ja esta apoiada em cima."""
from brejo_fases_partes.texto_cena import garante_ext, poe_no

GUARDA = "res://scripts/objetos/guarda_caixas.gd"


def poe_guardas(s, guardas):
    s, gid = garante_ext(s, "Script", GUARDA, "brejo_guarda")
    for nome, caixas, alcance, lado in guardas:
        caminhos = ", ".join('NodePath("../../Itens/%s")' % c for c in caixas)
        s = poe_no(s, nome, "Mecanicas", tipo="Node2D", props=[
            ("script", 'ExtResource("%s")' % gid),
            ("caixas", "Array[NodePath]([%s])" % caminhos),
            ("alcance", "Rect2(%d, %d, %d, %d)" % alcance),
            ("lado", "Rect2(%d, %d, %d, %d)" % lado)])
    return s
