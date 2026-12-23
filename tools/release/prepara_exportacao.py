"""Escreve o export_presets.cfg de uma release a partir de export_presets.modelo.cfg.

A versao vem da tag (v1.2.3 -> 1.2.3) e o codigo do Android sai dela: 1.2.3 -> 10203. Assim o codigo
sempre cresce junto com a versao, sem numero para subir a mao, e o celular aceita a atualizacao.

Uso: python prepara_exportacao.py 1.2.3 destino/export_presets.cfg"""
import re
import sys
from pathlib import Path

MODELO = Path(__file__).with_name("export_presets.modelo.cfg")
VERSAO = re.compile(r"(0|[1-9]\d*)\.(0|[1-9]\d?)\.(0|[1-9]\d?)")


def codigo_android(versao):
    """1.2.3 -> 10203 (dois digitos para cada parte menor)."""
    partes = VERSAO.fullmatch(versao)
    if partes is None:
        raise ValueError("versao invalida: %r (esperado numero.numero.numero, como 1.2.3, ate 99 nas duas ultimas)" % versao)
    maior, menor, correcao = (int(parte) for parte in partes.groups())
    return maior * 10000 + menor * 100 + correcao


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    versao, destino = sys.argv[1], Path(sys.argv[2])
    try:
        codigo = codigo_android(versao)
    except ValueError as erro:
        sys.exit(str(erro))
    texto = MODELO.read_text(encoding="utf-8").replace("@VERSAO@", versao).replace("@CODIGO@", str(codigo))
    destino.write_text(texto, encoding="utf-8", newline="\n")
    print("predefinicoes da versao %s (codigo Android %d)" % (versao, codigo))


if __name__ == "__main__":
    main()
