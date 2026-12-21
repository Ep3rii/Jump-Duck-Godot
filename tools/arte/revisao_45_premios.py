"""Revisao de arte, lote 45: chapeus de premio, icones mini e album de bichos.

Pecas paradas (gravadas com --salvar em assets/sprites/arte/, 1 px do arquivo = 1 px do jogo):
  chapeu_corredor.png    12x9  bone vermelho com asinha (todas as medalhas de tempo)
  chapeu_cavaleiro.png   12x9  elmo de aco com pluma (todas as fases sem se machucar)
  chapeu_flores.png      12x9  coroa de flores (todas as flores)
      os 3 no mesmo lugar: canto de cima a esquerda em (-4, -21) em relacao aos pes do pato,
      olhando para a direita
  ui/icones_mini.png    54x9   6 icones de 9x9: flor, pena dourada, pena apagada, relogio,
                               coracao, interrogacao
  ui/album_bichos.png  240x16  15 retratos de 16x16: galinha, porco, vaca, ovelha, sapo, coruja,
                               raposa, jacare, gaviaozinho, aguia, cobra, corvo, jacare_chefe,
                               gaviao_chefe, desconhecido

Os retratos sao recortados das tiras do jogo: rode de novo se a arte de um bicho mudar.

Uso: python tools/arte/revisao_45_premios.py [--salvar]
  previas em tools/arte/saida/revisao_45_{chapeus,icones,album}.png"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_45_premios_partes.album import LADO as LADO_RETRATO, RETRATOS, album  # noqa: E402
from revisao_45_premios_partes.chapeus import TAMANHO, chapeus  # noqa: E402
from revisao_45_premios_partes.conferencia import problemas_da_peca  # noqa: E402
from revisao_45_premios_partes.icones import ICONES, LADO as LADO_ICONE, icones_mini  # noqa: E402
from revisao_45_premios_partes.previa import previa_da_tira, previa_dos_chapeus  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")


def main():
    os.makedirs(OUT, exist_ok=True)
    pecas_chapeu, icones, retratos = chapeus(), icones_mini(), album(ARTE)
    pecas = {**pecas_chapeu, "ui/icones_mini": icones, "ui/album_bichos": retratos}
    tamanhos = {nome: TAMANHO for nome in pecas_chapeu}
    tamanhos["ui/icones_mini"] = (LADO_ICONE * len(ICONES), LADO_ICONE)
    tamanhos["ui/album_bichos"] = (LADO_RETRATO * len(RETRATOS), LADO_RETRATO)
    previa_dos_chapeus(pecas_chapeu, ARTE).save(os.path.join(OUT, "revisao_45_chapeus.png"))
    previa_da_tira(icones, 16).save(os.path.join(OUT, "revisao_45_icones.png"))
    previa_da_tira(retratos, 6).save(os.path.join(OUT, "revisao_45_album.png"))
    problemas = [p for nome, img in pecas.items() for p in problemas_da_peca(nome, img, tamanhos[nome])]
    for problema in problemas:
        print("PROBLEMA:", problema)
    if problemas:
        sys.exit(1)
    if "--salvar" in sys.argv:
        for nome, img in pecas.items():
            img.save(os.path.join(ARTE, nome + ".png"))
        print("salvo em assets/sprites/arte/: " + ", ".join(pecas))


if __name__ == "__main__":
    main()
