"""Musicas do jogo (pedido 2026-12-13: uma por situacao e ambiente), sintetizadas como chiptune
original em laco, no mesmo espirito de scripts/nucleo/musica_tensa.gd.

Trilhas (assets/audio/musica/<nome>.wav, 22050 Hz, mono, 16 bits; laco do comeco ao fim):
  menu      menu principal, opcoes e creditos comuns
  fazenda   tutorial (A Fazenda)
  caminho   fase1 (O Caminho)
  brejo     fase2 e fase3 ate a arena
  torre     fase5 (sala do trono antes do Rei)
  torre_calma  fase4 (corredor do rei)
  torre_tensa  fase6 e fase7 (escadaria, vento forte)
  poco      fase8 e fase_final ate a arena
  chefe     lutas: jacare gigante, Rei na sala do trono e no topo
  chefe_2, chefe_3  camadas que entram por cima da chefe nas outras fases de vida
  inicial   cutscene inicial
  final     cutscene final e os creditos depois dela
As partituras ficam em tools/audio/musica_partes/trilhas_*.py.

Uso: python tools/audio/musica.py [nome ...] [--salvar]
     sem --salvar so confere a duracao e o pico; com --salvar grava os WAV."""
import os
import struct
import sys
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from musica_partes.notacao import sequencia  # noqa: E402
from musica_partes.render import BATIDAS_POR_COMPASSO, renderiza  # noqa: E402
from musica_partes.sintese import TAXA  # noqa: E402
from musica_partes.trilhas_campo import BREJO, CAMINHO, FAZENDA, MENU  # noqa: E402
from musica_partes.trilhas_cenas import FINAL, INICIAL  # noqa: E402
from musica_partes.trilhas_torre import (CHEFE, CHEFE_2, CHEFE_3, POCO, TORRE, TORRE_CALMA,  # noqa: E402
                                         TORRE_TENSA)

TRILHAS = {"menu": MENU, "fazenda": FAZENDA, "caminho": CAMINHO, "brejo": BREJO, "torre": TORRE,
           "torre_calma": TORRE_CALMA, "torre_tensa": TORRE_TENSA, "poco": POCO, "chefe": CHEFE,
           "chefe_2": CHEFE_2, "chefe_3": CHEFE_3, "inicial": INICIAL, "final": FINAL}
DESTINO = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "audio", "musica")


def grava_wav(caminho, amostras):
    with wave.open(caminho, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(TAXA)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, a)) * 32767)) for a in amostras))


def confere_compassos(nome, trilha):
    """Cada voz fecha em compassos inteiros e cabe um numero inteiro de vezes no laco (senao
    a melodia escorrega contra os acordes a cada volta)."""
    laco = trilha["compassos"] * BATIDAS_POR_COMPASSO
    for instrumento, texto in trilha["vozes"]:
        batidas = sum(d for _, _, d in sequencia(texto))
        if batidas % BATIDAS_POR_COMPASSO or laco % batidas:
            raise ValueError("trilha %s, voz %s: %.2f batidas (esperado multiplo de %d que divide %d)"
                             % (nome, instrumento, batidas, BATIDAS_POR_COMPASSO, laco))


def main():
    nomes = [a for a in sys.argv[1:] if not a.startswith("--")] or list(TRILHAS)
    desconhecidas = [n for n in nomes if n not in TRILHAS]
    if desconhecidas:
        sys.exit("trilha desconhecida: %s (conhecidas: %s)" % (desconhecidas, ", ".join(TRILHAS)))
    salvar = "--salvar" in sys.argv
    if salvar:
        os.makedirs(DESTINO, exist_ok=True)
    for nome in nomes:
        confere_compassos(nome, TRILHAS[nome])
        amostras = renderiza(TRILHAS[nome])
        print("%-12s %5.1f s  pico %.2f" % (nome, len(amostras) / TAXA, max(abs(a) for a in amostras)))
        if salvar:
            grava_wav(os.path.join(DESTINO, nome + ".wav"), amostras)


if __name__ == "__main__":
    main()
