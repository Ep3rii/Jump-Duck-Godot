"""Valores do Godot escritos no .tscn (Vector2, Rect2, NodePath, arrays) e a conversao gd()."""


class V2(tuple):
    def gd(self):
        return "Vector2(%s, %s)" % (_n(self[0]), _n(self[1]))


class R2(tuple):
    def gd(self):
        return "Rect2(%s)" % ", ".join(_n(v) for v in self)


class R2I(tuple):
    """Rect2i (x, y, w, h) em celulas."""

    def gd(self):
        return "Rect2i(%d, %d, %d, %d)" % self


class NP(str):
    def gd(self):
        return 'NodePath("%s")' % self


class NPA(list):
    def gd(self):
        return "Array[NodePath]([%s])" % ", ".join('NodePath("%s")' % p for p in self)


class PV2(list):
    def gd(self):
        return "PackedVector2Array(%s)" % ", ".join("%s, %s" % (_n(a), _n(b)) for a, b in self)


class PI(list):
    def gd(self):
        return "PackedInt32Array(%s)" % ", ".join("%d" % n for n in self)


class PSA(list):
    def gd(self):
        return "PackedStringArray(%s)" % ", ".join('"%s"' % s for s in self)


def _n(v):
    return str(int(v)) if float(v).is_integer() else str(v)


def gd(v):
    if hasattr(v, "gd"):
        return v.gd()
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return _n(v) if isinstance(v, int) else (str(v) if not float(v).is_integer() else "%s.0" % int(v))
    if isinstance(v, str):
        return '"%s"' % v.replace('"', '\\"').replace("\n", "\\n")
    raise TypeError(v)
