"""Gerador de cenas de fase (.tscn) a partir de um mapa montado em codigo.

As fases da torre feitas por codigo (Fase 8 = fase7, Fase 9 = fase8 e Fase 10 = fase_final) saem
daqui; as Fases 5, 6 e 7 (fase4 a fase6) tem gerador proprio, corredor_longo.py, trono_longo.py e
escadaria_longa.py, que usam estas mesmas pecas. O mapa de tiles e montado com funcoes (chao,
degraus, escadas, lances finos, tapete) e os objetos sao listados com posicao em px do mundo. Assim da
para mexer no desenho da fase e gerar de novo, sem editar o tile_map_data (base64) na mao.

Uso: python tools/fases/gerar.py <fase7|fase8|fase_final|todas>
Sem argumento so mostra o uso e a previa ascii (nao grava nada).
Grava scenes/<fase>.tscn (o Godot reimporta ao abrir; rode o --import nos testes).

Tiles (tileset de pedra 16x16, auto-tile em level.gd _retile_grass):
  bloco cheio = atlas (1, 3); escada solida que sobe para a direita = (0, 9), para a esquerda
  = (1, 9); laje fina (plataforma de pedra) = linha 8;
  degraus FINOS (linha 10, mao unica, BAIXO + PULO desce): (0, 10) sobe para a direita,
  (1, 10) sobe para a esquerda, (2, 10) patamar fino (laje de 4 px no topo da celula);
  piso com tapete (linha 11, bloco cheio na linha de topo do chao): (0, 11) ponta esquerda,
  (1, 11) meio, (2, 11) ponta direita, (3, 11) meio sem enfeite.
Camadas extras com outro tileset (Fase.camada, ex.: "TerrenoBrejo" com brejo_solida no comeco
da fase4): solidas, no z do Terreno; o auto-tile do level.gd emenda os vizinhos entre elas.
Decoracao da torre (decoracao.gd tipos 24..36): decor() (gerar_partes/colocacao_decor.py) confere a caixa de cada peca (fora
dos tiles, peca de chao em piso reto, de teto pendurada num bloco, sem cobrir item, inimigo,
placa, tocha, vento nem f.sem_enfeite); conferir_desenho repete a conferencia na gravacao. O
espalhamento por regras fica em enfeites_torre.py (chame depois de tochas_auto).
Camadas: "Terreno" (chao, paredes, escadas solidas, patamares finos e tapete) e, para os lances
finos que se cruzam, "EscadasFundo" (atras do pato) e "EscadasFrente" (na frente dele), ambas
filhas do Level no grupo solid_tiles (level.gd poe o z_index; o pato num lance ignora os lances
da outra camada).
Origens dos objetos (ver os scripts): porta, placa, block, plataforma, plataforma_cai,
perigo e vento no canto INFERIOR esquerdo; o resto no pe/centro (pato, caixa, flor,
chave, checkpoint...). A tocha de parede (decoracao tipo 16) fica no meio da placa de ferro.

Fim de fase (saida.gd / level.gd): a saida e a placa com seta (sem portal); a
fase comeca com o pato entrando andando pela borda (entrada_andando); o Fundo recebe o
tema da fase (scripts/cenario/fundo/temas_fundo.gd); o chao do fim
de pedra com pedra e o tapete da linha 11 ate a borda (Mapa.tapete com ponta_dir=False).

As pecas ficam em tools/fases/gerar_partes/ (Fase, Mapa, tochas, decoracao, conferencias, .tscn,
previa ascii, gravacao); o desenho de cada fase, em fases_torre.py. Aqui so a entrada."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fases_torre import FASES  # noqa: E402
from gerar_partes.gravacao import erros_da_fase, gravar  # noqa: E402
from gerar_partes.previa_ascii import ascii  # noqa: E402

USO = "Uso: python tools/fases/gerar.py <%s|todas>" % "|".join(FASES)


def previa_sem_gravar():
    """Sem argumento: so a previa, nada e gravado (evita regravar as cenas sem querer)."""
    for nome, fn in FASES.items():
        print("== %s (previa, nao gravada)" % nome)
        print(ascii(fn()))
    print(USO)


def main():
    if len(sys.argv) < 2:
        previa_sem_gravar()
        sys.exit(0)
    alvo = sys.argv[1]
    if alvo != "todas" and alvo not in FASES:
        sys.exit("fase desconhecida: %s\n%s" % (alvo, USO))
    fases = [fn() for nome, fn in FASES.items() if alvo in (nome, "todas")]
    erros = [e for f in fases for e in erros_da_fase(f)]
    if erros:
        sys.exit("ERRO, nada gravado:\n  " + "\n  ".join(erros))
    for f in fases:
        print(ascii(f))
        gravar(f)


if __name__ == "__main__":
    main()
