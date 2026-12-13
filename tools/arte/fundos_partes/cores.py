"""Cores das camadas de fundo, ja da Endesga 32."""
from pixelkit.paleta import hexc

# Cores ja da Endesga 32 (a troca de paleta devolve a mesma cor; nada de dist() que o arredondamento
# leva para tons errados)
E = {n: hexc(n) for n in (
    "be4a2f e43b44 a22633 f6757a 3e2731 733e39 b86f50 e4a672 e8b796 c28569 f77622 feae34 fee761 "
    "63c74d 3e8948 265c42 193c3e ffffff c0cbdc 8b9bb4 5a6988 3a4466 262b44 181425 68386c b55088").split()}
