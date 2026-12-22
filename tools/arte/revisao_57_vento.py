"""Revisao de arte, lote 57: VENTO FORTE refeita (fase 8, fase7.tscn).

  veneziana.png    16 quadros de 32x40: de fechada a aberta (scripts/objetos/veneziana.gd)
  respiro.png      16 quadros de 64x8: a grade do piso por onde o vento sobe (veneziana.gd)
  cesto_vento.png  16 quadros de 40x20: o cesto do cabo, com a borda na linha 2 (cesto_vento.gd)
  arcada.png       3 pecas de 16x16: pilar e arcos da muralha (arcada_muralha.gd)
  telhado.png      3 desenhos de 16x16 (telhado_torre.gd)

Uso: python tools/arte/revisao_57_vento.py [--salvar]   (sem argumento: so a previa em saida/)"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_47_palafitas_partes.tinta import cor, folha  # noqa: E402
from revisao_57_vento_partes import janelas, muralha  # noqa: E402

ARTE = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "sprites", "arte")
PECAS = {
    "veneziana": janelas.veneziana, "respiro": janelas.respiro, "cesto_vento": muralha.cesto_vento,
    "arcada": muralha.arcada, "telhado": muralha.telhado,
}


def _grava_previa(imagens):
    previa = folha(400, sum(img.height + 4 for img in imagens.values()))
    previa.paste(cor("0099db"), (0, 0, previa.width, previa.height))
    y = 2
    for img in imagens.values():
        previa.alpha_composite(img.crop((0, 0, min(img.width, 400), img.height)), (0, y))
        y += img.height + 4
    previa.resize((previa.width * 4, previa.height * 4), 0).save(os.path.join(HERE, "saida", "revisao_57_vento.png"))


def main():
    imagens = {nome: desenha() for nome, desenha in PECAS.items()}
    _grava_previa(imagens)
    if "--salvar" not in sys.argv:
        return
    for nome, imagem in imagens.items():
        imagem.save(os.path.join(ARTE, nome + ".png"))
        print("gravado", nome)


if __name__ == "__main__":
    main()
