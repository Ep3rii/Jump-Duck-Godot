"""Efeitos sonoros do jogo (pedido 2026-12-13: sugestao do Claude, aceita pelo dono), gerados em
camadas (tom com curva, ruido filtrado, corpo grave e brilho) e gravados em
assets/audio/efeitos/<nome>.wav (22050 Hz, mono, 16 bits). Mesmos nomes de
scripts/nucleo/sfx.gd RECEITAS: o jogo usa o WAV quando existe e a sintese antiga como reserva.
As receitas ficam em tools/audio/efeitos_partes/: sons.py (os do jogo), sons_passos.py (passos
por tipo de chao) e sons_chefes.py (vozes e avisos dos chefes) e
sons_torre.py (o barril da adega).

Uso: python tools/audio/efeitos.py [nome ...] [--salvar]"""
import os
import struct
import sys
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from efeitos_partes.camadas import TAXA, mistura  # noqa: E402
from efeitos_partes.sons import SONS  # noqa: E402

DESTINO = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "audio", "efeitos")


def grava_wav(caminho, amostras):
    with wave.open(caminho, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(TAXA)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, a)) * 32767)) for a in amostras))


def main():
    nomes = [a for a in sys.argv[1:] if not a.startswith("--")] or list(SONS)
    desconhecidos = [n for n in nomes if n not in SONS]
    if desconhecidos:
        sys.exit("efeito desconhecido: %s (conhecidos: %s)" % (desconhecidos, ", ".join(SONS)))
    if "--salvar" in sys.argv:
        os.makedirs(DESTINO, exist_ok=True)
    for nome in nomes:
        nivel, camadas = SONS[nome]
        amostras = [a * nivel / 0.9 for a in mistura(camadas, semente=len(nome))]
        print("%-10s %.2f s  pico %.2f" % (nome, len(amostras) / TAXA, max(abs(a) for a in amostras)))
        if "--salvar" in sys.argv:
            grava_wav(os.path.join(DESTINO, nome + ".wav"), amostras)


if __name__ == "__main__":
    main()
