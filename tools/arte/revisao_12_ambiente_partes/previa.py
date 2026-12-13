"""Previas em tools/arte/saida/: folha geral, uma ampliada por arquivo, libelula sobre o ceu e
GIFs de cada arquivo (todas as linhas animadas lado a lado)."""
import os
from itertools import product

from PIL import Image
from revisao_12_ambiente_partes.grade import N
from revisao_12_ambiente_partes.montagem import tira

XADREZ_ESCURO, XADREZ_CLARO = (139, 155, 180, 255), (192, 203, 220, 255)
FUNDO_GERAL = (90, 105, 136, 255)
FUNDO_GRAMA, FUNDO_BOLHA, FUNDO_CEU = (99, 199, 77, 255), (0, 153, 219, 255), (44, 232, 245, 255)
FAIXAS_DO_CEU = ((192, 203, 220, 255), (255, 255, 255, 255), (0, 153, 219, 255))


def previa(out, pasta, z=8):
    _previa_geral(out, pasta, z)
    _previa_por_arquivo(out, pasta)
    _previa_libelula_no_ceu(out, pasta)
    for arq, (_, linhas) in out.items():
        _gif_do_arquivo(arq, linhas, pasta)


def _cor_de_fundo(arq):
    if "decalques" in arq:
        return FUNDO_GRAMA
    return FUNDO_BOLHA if "bolha" in arq else FUNDO_CEU


def _xadrez(big, z):
    """Xadrez para ver o transparente."""
    xad = Image.new("RGBA", big.size, (0, 0, 0, 0))
    for yy, xx in product(range(0, big.size[1], z), range(0, big.size[0], z)):
        cor = XADREZ_ESCURO if ((xx // z) + (yy // z)) % 2 else XADREZ_CLARO
        xad.paste(cor, (xx, yy, xx + z, yy + z))
    return xad


def _previa_geral(out, pasta, z):
    blocos = [im for im, _ in out.values()]
    larg = max(b.size[0] for b in blocos) * z + 16
    alt = sum(b.size[1] * z + 12 for b in blocos)
    fundo = Image.new("RGBA", (larg, alt), FUNDO_GERAL)
    y = 4
    for b in blocos:
        big = b.resize((b.size[0] * z, b.size[1] * z), Image.NEAREST)
        xad = _xadrez(big, z)
        xad.alpha_composite(big)
        fundo.alpha_composite(xad, (8, y))
        y += big.size[1] + 12
    fundo.save(os.path.join(pasta, "revisao_12.png"))


def _previa_por_arquivo(out, pasta):
    """Uma previa grande por arquivo (para conferir pixel a pixel)."""
    zz = 14
    for arq, (im, _) in out.items():
        nome = os.path.splitext(os.path.basename(arq))[0]
        big = im.resize((im.size[0] * zz, im.size[1] * zz), Image.NEAREST)
        bg = Image.new("RGBA", big.size, _cor_de_fundo(arq))
        bg.alpha_composite(big)
        bg.save(os.path.join(pasta, "revisao_12_%s.png" % nome))


def _previa_libelula_no_ceu(out, pasta):
    """Libelula sobre as duas faixas de baixo do ceu de dia (c0cbdc e ffffff) e sobre o lago."""
    im = out["ambiente/libelula.png"][0]
    zz = 10
    big = im.resize((im.size[0] * zz, im.size[1] * zz), Image.NEAREST)
    ceu = Image.new("RGBA", (big.size[0], big.size[1] * 3), (0, 0, 0, 0))
    for k, cor in enumerate(FAIXAS_DO_CEU):
        faixa = Image.new("RGBA", big.size, cor)
        faixa.alpha_composite(big)
        ceu.alpha_composite(faixa, (0, k * big.size[1]))
    ceu.save(os.path.join(pasta, "revisao_12_libelula_ceu.png"))


def _gif_do_arquivo(arq, linhas, pasta):
    """Cada linha animada lado a lado, ampliada."""
    nome = os.path.splitext(os.path.basename(arq))[0]
    qs_lin = list(linhas.values())
    fw = max(len(q[0][0]) for q in qs_lin)
    fh = max(len(q[0]) for q in qs_lin)
    zz = 10
    frames = []
    for f in range(N):
        fr = Image.new("RGBA", ((fw + 2) * len(qs_lin) * zz, (fh + 2) * zz), _cor_de_fundo(arq))
        for i, qs in enumerate(qs_lin):
            q = qs[f]
            t = tira([q]).resize((len(q[0]) * zz, len(q) * zz), Image.NEAREST)
            fr.alpha_composite(t, ((i * (fw + 2) + 1) * zz, zz))
        frames.append(fr.convert("RGB").convert("P", palette=Image.ADAPTIVE))
    frames[0].save(os.path.join(pasta, "revisao_12_%s.gif" % nome), save_all=True,
                   append_images=frames[1:], duration=70, loop=0)
