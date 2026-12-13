"""Regras por peca da arte do jogo: quais sao ampliadas 4x, quais nao reduzem, o tamanho de
cada quadro na grade de 32 e quais emendam com a vizinha.

A arte do jogo e gravada em 16x16 por bloco (1 pixel do arquivo = 1 pixel do jogo; chefes
32x32). Os geradores continuam desenhando na grade de 32 (ou 4x dela) e o Canvas.save() reduz
pela metade com reduz2(), que refaz o contorno de 1 px, e depois troca cada cor pela mais
proxima da Endesga 32. load_png() devolve esses arquivos ampliados para a grade que os
geradores esperam (decisao de 26/11/2026)."""
from __future__ import annotations

import os

# Os geradores antigos trabalham ampliados 4x por dentro; para eles nao precisarem mudar,
# load_png() amplia 4x ao ler estes arquivos e Canvas.save() reduz 4x ao gravar.
AMPLIADOS_4X = {"pato_parado", "pato_mergulhando", "pato_olhando_cima", "pato_olhando_baixo", "pato_coragem", "pato_correndo", "pato_pulando", "pato_apice", "pato_caindo", "pato_dano",
                "pato_morte", "tileset_grama", "tileset_pedra", "flor", "estrela", "chave", "caixa", "feno",
                "raposa", "jacare", "gaviaozinho", "aguia"}
SEM_REDUCAO = {"fonte"}  # a fonte ja e desenhada em pixels do jogo
# largura e altura de cada quadro NA GRADE DE 32 (para reduzir quadro a quadro); sem entrada = 1 quadro
QUADRO_32 = {
    "tileset_grama": (32, 32), "tileset_pedra": (32, 32),
    "pato_parado": 32, "pato_mergulhando": 32, "pato_olhando_cima": 32, "pato_olhando_baixo": 32, "pato_coragem": 32, "pato_correndo": 32, "pato_pulando": 32, "pato_apice": 32, "pato_caindo": 32,
    "pato_dano": 32, "pato_morte": 32, "flor": 32, "estrela": 32, "chave": 32, "caixa": 32, "feno": 32,
    "coracao": 32, "agua": 32, "bloco": 32, "pata": 32, "porta": 32, "placa": 32, "cipo": 32,
    "pedra_cai": 32, "brilho": 32, "junco": 32,
    "raposa": 46, "jacare": 64, "gaviaozinho": 46, "aguia": 62,
    "chefe_jacare": 144, "chefe_gaviao": 96,
    "saida": 40, "checkpoint": 28, "vento": 24,
    "cenario/cerca": 32, "cenario/moinho_pas": 192, "fundo/sol": 96, "fundo/tocha": 32,
}
# pecas que emendam com a vizinha (blocos, texturas que repetem): a borda do quadro conta como
# continuacao; nas outras a borda do quadro conta como vazio (o contorno fecha ali)
EMENDA = {"tileset_grama", "tileset_pedra", "agua", "bloco", "cipo", "porta", "fundo/parede",
          "fundo/coluna", "fundo/montanhas", "fundo/colinas_longe", "fundo/colinas_perto", "cenario/cerca"}


def nome_da_peca(rel: str) -> str:
    """'cenario/celeiro.png' -> 'celeiro'."""
    return os.path.splitext(os.path.basename(rel))[0]


def emenda(rel: str) -> bool:
    chave = rel[:-4] if rel.endswith(".png") else rel
    return chave in EMENDA or nome_da_peca(rel) in EMENDA


def quadro_de(rel: str, w: int, h: int) -> tuple[int, int]:
    """(largura, altura) de cada quadro da peca na grade de 32; sem entrada = a imagem toda."""
    q = QUADRO_32.get(rel[:-4] if rel.endswith(".png") else rel, QUADRO_32.get(nome_da_peca(rel)))
    if q is None:
        return w, h
    if isinstance(q, int):
        return q, h
    return q
