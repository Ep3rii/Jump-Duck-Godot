"""Som ambiente das fases (pedido 2026-12-13: sugestao do Claude, aceita pelo dono): lacos de
24 s que emendam, tocados baixinho por baixo da musica (AudioJogo.tocar_ambiente):
  fazenda  brisa e passarinhos (tutorial, fase1)
  brejo    sapos, grilos, gotas e um vento baixo (fase2, fase3)
  torre    vento oco nos corredores e goteiras com eco (fase4 a fase6)
  vento    vento forte do alto da torre (fase7, fase8, fase_final)
Grava assets/audio/ambiente/<nome>.wav (22050 Hz, mono, 16 bits).

Uso: python tools/audio/ambiente.py [nome ...] [--salvar]"""
import os
import struct
import sys
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ambiente_partes.fontes import TAXA  # noqa: E402
from ambiente_partes.paisagens import PAISAGENS  # noqa: E402

DESTINO = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "audio", "ambiente")
PICO = 0.7


def grava_wav(caminho, amostras):
    with wave.open(caminho, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(TAXA)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, a)) * 32767)) for a in amostras))


def main():
    nomes = [a for a in sys.argv[1:] if not a.startswith("--")] or list(PAISAGENS)
    desconhecidas = [n for n in nomes if n not in PAISAGENS]
    if desconhecidas:
        sys.exit("ambiente desconhecido: %s (conhecidos: %s)" % (desconhecidas, ", ".join(PAISAGENS)))
    if "--salvar" in sys.argv:
        os.makedirs(DESTINO, exist_ok=True)
    for nome in nomes:
        buf = PAISAGENS[nome]()
        escala = PICO / max(1e-6, max(abs(a) for a in buf))
        amostras = [a * escala for a in buf]
        print("%-8s %.1f s" % (nome, len(amostras) / TAXA))
        if "--salvar" in sys.argv:
            grava_wav(os.path.join(DESTINO, nome + ".wav"), amostras)


if __name__ == "__main__":
    main()
