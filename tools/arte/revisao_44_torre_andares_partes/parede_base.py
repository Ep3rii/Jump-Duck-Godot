"""Base das paredes de fundo: a grade de 64x64 que da a volta nas bordas e os tons permitidos."""
from revisao_34_torre_decor_partes.cores import FER_ESC, FER_PRETO, NOITE, c
from revisao_34_torre_decor_partes.grade import G

LADO = 64
# os mesmos tres tons da fundo/parede.png: a parede nao pode competir com o que esta na frente
PEDRA, PEDRA_LUZ, REJUNTE = FER_PRETO, FER_ESC, NOITE
# toques de matiz, com a luminancia entre a da PEDRA e a da PEDRA_LUZ
MATIZ_VINHO, MATIZ_MUSGO = c("3e2731"), c("193c3e")


class GradeQueEmenda(G):
    """Quem passa de uma borda volta pela oposta: o desenho emenda nos quatro lados."""

    def __init__(self, fundo=PEDRA):
        super().__init__(LADO, LADO)
        self.rect(0, 0, LADO - 1, LADO - 1, fundo)

    def put(self, x, y, cor):
        self.p[int(round(y)) % LADO][int(round(x)) % LADO] = cor

    def get(self, x, y):
        return self.p[int(round(y)) % LADO][int(round(x)) % LADO]
