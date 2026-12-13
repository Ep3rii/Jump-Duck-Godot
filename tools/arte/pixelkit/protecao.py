"""Protecao da arte editada a mao em assets/sprites/arte/.

A arte do jogo e gravada em 1:1 (1 pixel do arquivo = 1 pixel do desenho; o jogo amplia
sozinho), para dar para editar a mao pixel por pixel. tools/arte/gerados.json guarda a
impressao (sha1) de cada PNG como o gerador o gravou. Se o arquivo foi editado a mao depois,
o gerador NAO sobrescreve (avisa e pula), a nao ser que se rode com --forcar (tudo) ou
--forcar=nome1,nome2 (so esses PNGs; vale o nome sem .png ou o caminho relativo a
assets/sprites/arte/, ex.: --forcar=raposa,cenario/celeiro)."""
from __future__ import annotations

import hashlib
import json
import os
import sys

from pixelkit.pecas_do_jogo import nome_da_peca

PASTA_TOOLS_ARTE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_RAIZ = os.path.dirname(os.path.dirname(PASTA_TOOLS_ARTE))
ARTE_DIR = os.path.normcase(os.path.join(_RAIZ, "assets", "sprites", "arte"))
MANIFESTO = os.path.join(PASTA_TOOLS_ARTE, "gerados.json")


def _nomes_forcados(argv: list[str]) -> set[str]:
    """--forcar=nome1,nome2: forca so os nomes listados (pode repetir o argumento)."""
    nomes: set[str] = set()
    for arg in argv:
        if arg.startswith("--forcar="):
            nomes.update(n.strip().replace("\\", "/").lower()
                         for n in arg[len("--forcar="):].split(",") if n.strip())
    return nomes


# Lidos ao importar (como sempre foi): o revisao_04 encurta o sys.argv durante os imports dele.
FORCAR = "--forcar" in sys.argv  # --forcar puro: forca todos os PNGs
FORCAR_NOMES = _nomes_forcados(sys.argv)


def forcado(rel: str) -> bool:
    """True se o PNG (caminho relativo a assets/sprites/arte/) deve ser regravado mesmo editado a mao."""
    if FORCAR:
        return True
    rel = rel.replace("\\", "/").lower()
    sem_ext = rel[:-4] if rel.lower().endswith(".png") else rel
    return bool(FORCAR_NOMES & {rel, sem_ext, nome_da_peca(rel)})


def caminho_relativo_arte(path: str) -> str | None:
    """Caminho relativo a assets/sprites/arte/ (com '/'), ou None se o arquivo esta fora dela."""
    p = os.path.normcase(os.path.abspath(path))
    if p.startswith(ARTE_DIR + os.sep):
        return os.path.relpath(p, ARTE_DIR).replace(os.sep, "/")
    return None


def _sha1(path: str) -> str:
    return hashlib.sha1(open(path, "rb").read()).hexdigest()


def _le_manifesto() -> dict:
    try:
        return json.load(open(MANIFESTO, encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _grava_manifesto(m: dict) -> None:
    with open(MANIFESTO, "w", encoding="utf-8", newline="\n") as f:
        json.dump(m, f, indent=1, sort_keys=True, ensure_ascii=False)
        f.write("\n")


def editado_a_mao(path: str) -> bool:
    """True se o PNG da arte existe e nao e mais o que o gerador gravou."""
    rel = caminho_relativo_arte(path)
    if rel is None or not os.path.exists(path):
        return False
    return _le_manifesto().get(rel) != _sha1(path)


def registra_no_manifesto(rel: str, path: str) -> None:
    """Guarda a impressao do PNG que o gerador acabou de gravar."""
    m = _le_manifesto()
    m[rel] = _sha1(path)
    _grava_manifesto(m)
