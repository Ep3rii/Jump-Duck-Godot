"""Fase 9 do jogo (O POCO ALTO, scenes/fase8.tscn): monta a fase inteira a partir deste script.

Proposta aprovada em 2026-12-22: o poco enche, e a agua leva o pato para cima. De baixo para cima:
  1. fundo seco         a chave nas galerias, a casa do registro; girado, a agua sobe;
  2. galerias alagadas  as mesmas salas, agora a nado, com bolsoes de ar; outro registro;
  3. baldes             a bica enche um balde e ergue o outro; a roda d'agua; o registro da cheia;
  4. cheia              a agua sobe sozinha atras do pato;
  5. sala do portao     o Rei provoca e a porta grande abre com a chave dourada (como antes).
Decisoes do dono: alcancado pela cheia, o pato boia (o perigo e o folego sob uma laje); a agua so sobe.

Idempotente. Uso: python tools/fases/poco_longo.py            grava scenes/fase8.tscn
                  python tools/fases/poco_longo.py --previa   so mostra o mapa ascii e confere
As partes ficam em tools/fases/poco_longo_partes/; a montagem da torre em gerar_partes/."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gerar_partes.fase import Fase  # noqa: E402
from gerar_partes.gravacao import erros_da_fase, gravar  # noqa: E402
from gerar_partes.previa_ascii import ascii  # noqa: E402
from gerar_partes.tiles import px  # noqa: E402
from gerar_partes.tochas import tochas_auto  # noqa: E402
from gerar_partes.valores_godot import PI, V2  # noqa: E402
from poco_longo_partes.baldes import monta_baldes  # noqa: E402
from poco_longo_partes.cheia import monta_cheia  # noqa: E402
from poco_longo_partes.enfeites import enfeita  # noqa: E402
from poco_longo_partes.fundo_seco import monta_fundo_seco  # noqa: E402
from poco_longo_partes.galerias_alagadas import monta_galerias_alagadas  # noqa: E402
from poco_longo_partes.medidas import (BASE, COLUNAS, LINHAS, NIVEL_BALDES, NIVEL_DA_BOCA, NIVEL_GALERIAS,  # noqa: E402
                                       POCO, SALA_DO_PORTAO)
from poco_longo_partes.sala_do_portao import monta_sala_do_portao  # noqa: E402

TEMA_POCO = 9  # TemasFundo.Tema
Z_NA_FRENTE_DA_AGUA = -470  # a agua vai de parede a parede por tras do terreno (como no claustro)


def _agua(f):
    largura = COLUNAS - 2
    f.add("agua_poco", px(1), px(BASE), nome="AguaDoPoco", tiles_w=largura, tiles_h=0, estilo="lago",
          niveis=PI([BASE - linha for linha in (NIVEL_GALERIAS, NIVEL_BALDES, NIVEL_DA_BOCA)]),
          volta_entre=V2((px(POCO[0]), px(POCO[1] + 1))))


def poco_longo():
    f = Fase("fase8", COLUNAS, LINHAS, tema=TEMA_POCO)
    f.fundo_extra = {"escuro_abaixo_de": float(px(NIVEL_GALERIAS))}
    f.z_camada["Terreno"] = Z_NA_FRENTE_DA_AGUA
    f.mapa.bloco(0, 0, COLUNAS - 1, LINHAS - 1)
    f.mapa.vazio(POCO[0], SALA_DO_PORTAO, POCO[1], BASE - 1)
    _agua(f)
    for monta in (monta_fundo_seco, monta_galerias_alagadas, monta_baldes, monta_cheia, monta_sala_do_portao):
        monta(f)
    tochas_auto(f, dist_min=160.0, evita=f.sem_enfeite)
    enfeita(f)
    return f


def principal(grava):
    f = poco_longo()
    print(ascii(f))
    erros = erros_da_fase(f)
    if erros:
        sys.exit("ERRO, nada gravado:\n  " + "\n  ".join(erros))
    if grava:
        gravar(f)


if __name__ == "__main__":
    principal("--previa" not in sys.argv)
