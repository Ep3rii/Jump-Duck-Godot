"""Troca de cores do kit de interface: o verde da fazenda vira madeira e o fundo verde-escuro
vira marrom escuro, para os menus combinarem com o MAPA DA AVENTURA (pergaminho e madeira).
O amarelo da selecao, o branco do brilho e o contorno 181425 ficam."""

TROCA = {
    "193c3e": "3e2731",  # fundo dos paineis
    "265c42": "733e39",  # sombra da borda
    "3e8948": "b86f50",  # borda / botao
    "63c74d": "e4a672",  # brilho do botao
}


def troca_pixel(rgba):
    """Cor do pixel depois da troca (alfa igual)."""
    if rgba[3] == 0:
        return rgba
    chave = "%02x%02x%02x" % rgba[:3]
    novo = TROCA.get(chave)
    if novo is None:
        return rgba
    return (int(novo[0:2], 16), int(novo[2:4], 16), int(novo[4:6], 16), rgba[3])
