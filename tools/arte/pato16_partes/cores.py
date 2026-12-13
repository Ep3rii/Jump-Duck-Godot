"""Cores finais do pato em 16x16 (Endesga 32) e as letras dos desenhos feitos direto em 16."""
N = 16  # quadros por animacao (a exigencia e 15 ou mais)
VIZ4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def cor_hex(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


CONT_VELHO = cor_hex("5a6988")   # contorno que sai do pixelkit
CONT = cor_hex("262b44")         # contorno do pato (mais escuro que os tijolos e as colinas do fundo)
OLHO = cor_hex("181425")         # olho: 1 px, mais escuro que o contorno e sempre cercado de branco
BRANCO, SOMBRA = cor_hex("ffffff"), cor_hex("c0cbdc")
PE, PE_ESC = cor_hex("feae34"), cor_hex("f77622")          # pe da frente / perna de tras e sombra
BICO, BICO_ESC, BICO_CONT = cor_hex("feae34"), cor_hex("f77622"), cor_hex("be4a2f")
AMARELO_DA_REDUCAO = cor_hex("fee761")  # amarelo do pe que a reducao deixa (vira PE)

# letras dos desenhos direto em 16 (mergulho, cabeca olhando, asa da coragem)
MERGULHO_COR = {"A": CONT, "B": BRANCO, "G": SOMBRA, "C": OLHO, "D": BICO_CONT,
                "E": PE, "F": PE_ESC, "H": BICO, "I": BICO_ESC}
