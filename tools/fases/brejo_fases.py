"""Fases 2, 3 e 4 do jogo (scenes/fase1.tscn, fase2.tscn e fase3.tscn): da fazenda ao brejo.

Pedido de 28/11/2026 (itens 4, 5 e 6), na numeracao do jogo:
  fase 2 (fase1.tscn)  TRANSICAO GRADUAL fazenda -> brejo. Comeca na estrada de terra em que a
                       fase 1 (tutorial.tscn) termina (camada ChaoAnterior) e o chao vai ficando
                       umido: grama -> grama umida -> lama do brejo (camadas TerrenoUmido e
                       TerrenoSeguinte, tools/fases/mescla_fim.py tipo "brejo"); o parallax vai do
                       Caminho para o Brejo ao longo de quase toda a fase (transicao 1600). A placa
                       de pressao e a porta sairam (isso e so da torre): no lugar, um muro de 4
                       blocos no planalto (era 5 com o pulo antigo) que so se sobe com a caixa +
                       pulo duplo (o mesmo desafio do paredao do feno da fase 1), com um degrau do
                       outro lado para descer sem dano. Sem placa (pedido 2026-11-28d).
                       Decoracao: da fazenda (cerca, milho, espantalho) para juncos, taboas,
                       tocos, cogumelos, arvores mortas e um mangue na beira do brejo.
  fase 3 (fase2.tscn)  BREJO inteiro: tileset do brejo, agua turva (Agua estilo "brejo"), parallax
                       Brejo -> Brejo fundo, decoracao do brejo, vitorias-regias, dois troncos
                       boiando. A coluna de pedra de nadar por baixo virou RAIZES DE MANGUE
                       (raizes_mangue.tscn: mesmo desafio, mergulhar por baixo; o tronco vai ate o
                       teto da sala para ninguem pular por cima).
  fase 4 (fase3.tscn)  arena do jacare no brejo: tileset do brejo, agua turva, parallax Brejo
                       fundo -> Base da torre. A arena nao e mais fechada por barrancos de terra
                       (sem as colunas 50-51 e 72-73 do teto): barreira INVISIVEL
                       (ArenaChefe.portoes_invisiveis). As plataformas flutuantes (linha 16, 48 px
                       acima d'agua) viraram TRONCOS BOIANDO na superficie (tronco_boiando.tscn).
                       A coluna de pedra do lago B tambem virou raizes de mangue.

Pulo de 30 px (spd_pulo -3.75, pedido 2026-11-28d): os pulos obrigatorios das tres fases sao
revalidados por tools/fases/revalida_fases.py (simulacao da fisica do player.gd).

Idempotente: pode rodar de novo (tira e refaz os nos que cria; as celulas mexidas sao fixas).
Chama mescla_fim.mescla() de cada fase no fim (chao do fim, paisagem, hora).
Uso: python tools/fases/brejo_fases.py            grava as 3 cenas, mostra os mapas e confere
     python tools/fases/brejo_fases.py --previa   so mostra e confere (nao grava)
As partes ficam em tools/fases/brejo_fases_partes/ (tabelas, cena, terreno, montagem, mapa,
fisica da caixa e conferencias).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cena_util as cu  # noqa: E402
from brejo_fases_partes.conferencia import confere  # noqa: E402
from brejo_fases_partes.dados import T  # noqa: E402
from brejo_fases_partes.mapa import mapa  # noqa: E402
from brejo_fases_partes.montagem import FASES  # noqa: E402
from brejo_fases_partes.texto_cena import filhos, limpa_ext  # noqa: E402
from mescla_fim_partes.mescla import mescla  # noqa: E402


def _grava_e_mescla(fase, s):
    """Grava a cena, refaz o fim (mescla_fim) e tira os ext_resource que sobraram."""
    cu.gravar(fase, s)
    mescla(fase)
    s = limpa_ext(cu.ler(fase))
    cu.gravar(fase, s)
    return s


def _mostra_mapa(fase, s):
    w, _ = cu.vec(cu.prop(s, "Level", "room_size"))
    cols = int(w // T)
    print("== %s  (%d colunas)" % (fase, cols))
    for c0 in range(0, cols, 100):
        print("colunas %d..%d" % (c0, min(cols, c0 + 100) - 1))
        print(mapa(s, c0, min(cols, c0 + 100) - 1))


def principal(gravar):
    total = []
    for fase, func in FASES.items():
        s = func(cu.ler(fase))
        if gravar:
            s = _grava_e_mescla(fase, s)
        _mostra_mapa(fase, s)
        erros = confere(fase, s)
        flores = len([n for n in filhos(s, "Itens") if n.startswith("Flor")])
        print("flores: %d" % flores)
        for e in erros:
            print("ERRO:", e)
        total += erros
    if total:
        sys.exit(1)


if __name__ == "__main__":
    principal("--previa" not in sys.argv)
