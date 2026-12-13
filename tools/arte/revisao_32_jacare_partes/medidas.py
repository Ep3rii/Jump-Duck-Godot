"""Medidas do quadro do jacare gigante (as mesmas de scripts/chefes/jacare_chefe.gd)."""

W, H = 88, 36          # quadro (QUADRO_W / LINHA_H em scripts/chefes/jacare_chefe.gd)
B = 30                 # linha da barriga (PIVO.y); o contorno de baixo do corpo fica em B - 1
PX = W // 2            # pivo em x (centro do quadro)
HX = 60                # dobradica da boca (atras do olho)
PONTA = 85             # coluna da ponta do focinho
VAO_PRESO = 71         # do preso: daqui ate a ponta o miolo da boca e vazio (o tronco aparece)
LIFT_PRESO = 8         # quanto a maxila sobe no preso (o tronco tem 9 linhas de madeira)
ESTAGIOS = 5
BLOCOS = ("nado", "salto", "mordida", "preso", "dano", "desmaio", "desmaiado")
QUADROS_POR_ESTADO = 16
QUADROS = QUADROS_POR_ESTADO * len(BLOCOS)  # 112
PLAT_X0, PLAT_X1 = PX - 16, PX + 15   # dorso plano do desmaiado (colunas 28..59, inclusive)
PLAT_Y = B - 12
