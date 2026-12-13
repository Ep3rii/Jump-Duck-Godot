"""Regras do aceite da arte: paleta, tamanho do bloco de animacao, minimo de quadros distintos,
fracao do contorno da familia e as excecoes documentadas."""
from pixelkit.paleta import ENDESGA32

PAL = set(ENDESGA32)
N = 16                  # quadros por bloco de animacao
MIN_DISTINTOS = 15      # desenhos distintos exigidos por bloco de 16
LIMITE_CONTORNO = 0.60  # fracao minima da beirada externa na cor da familia

# Excecoes da regra de quadros distintos (poses seguradas sem laco e a faisca de 2x2).
# Mantenha CURTA: cada entrada e uma decisao documentada, nao um jeito de passar no teste.
EXCECOES_QUADROS = {
    "pato_apice": "pose segurada no alto do pulo (sem laco)",
    "pato_pulando": "pose segurada na subida (sem laco)",
    "pato_olhando_cima": "pose segurada de olhar para cima",
    "pato_olhando_baixo": "pose segurada de olhar para baixo",
    "brilho": "faisca de 2x2, desenho minimo",
    "cerca_portao_alta": "porteira pesada: segura fechada nos 3 primeiros quadros antes de afundar",
}


def hex_da_cor(c):
    return "%02x%02x%02x" % c[:3]
