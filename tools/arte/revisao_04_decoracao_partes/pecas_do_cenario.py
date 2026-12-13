"""As pecas do cenario.py (calculadas uma vez so: varias pecas do lote 4 partem delas)."""
from cenario_partes.catalogo import pecas

_CACHE = {}


def pecas_do_cenario():
    if not _CACHE:
        _CACHE.update(pecas())
    return _CACHE
