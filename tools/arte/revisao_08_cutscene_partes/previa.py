"""Previas do lote 8: a folha das animacoes, o por do sol em cada degrau e a cena final."""
from PIL import Image

from revisao_08_cutscene_partes.casal import CASAL_W
from revisao_08_cutscene_partes.grade import N
from revisao_08_cutscene_partes.imagens import tira_img
from revisao_08_cutscene_partes.poente_cenario import ALTURA_TELA, TORRE_H
from revisao_08_cutscene_partes.repintura import DEGRAUS


def folha_previa(p):
    """Uma linha por animacao (16 quadros), fundo azul; a sombra sobre verde."""
    linhas = [p["pata"][k * N:(k + 1) * N] for k in range(6)]
    linhas += [p[n] for n in ("casal_final", "sombra_gaviao", "exclamacao", "coracao_grande",
                              "flor_unica", "buque_pequeno")]
    W = max(len(l[0][0]) for l in linhas) * N + 2 * (N + 1)
    H = sum(len(l[0]) + 2 for l in linhas) + 2
    folha = Image.new("RGBA", (W, H), (118, 194, 246, 255))
    y = 2
    for l in linhas:
        w, h = len(l[0][0]), len(l[0])
        if l is p["sombra_gaviao"]:
            folha.paste((62, 137, 72, 255), (0, y - 1, W, y + h + 1))
        t = tira_img(l)
        for i in range(N):
            folha.alpha_composite(t.crop((i * w, 0, i * w + w, h)), (2 + i * (w + 2), y))
        y += h + 2
    return folha


def previa_poente(pn):
    prev = Image.new("RGBA", (DEGRAUS * 64, ALTURA_TELA), (0, 0, 0, 255))
    for k in range(DEGRAUS):
        ceu = pn["fundo/ceu_poente"].crop((k, 0, k + 1, ALTURA_TELA)).resize((64, ALTURA_TELA), Image.NEAREST)
        prev.alpha_composite(ceu, (k * 64, 0))
        mont = pn["fundo/montanhas_poente"]
        mh = mont.size[1] // DEGRAUS
        prev.alpha_composite(mont.crop((96, k * mh, 160, k * mh + mh)), (k * 64, 60))
        nv = pn["fundo/nuvem_media_poente"]
        nh = nv.size[1] // DEGRAUS
        prev.alpha_composite(nv.crop((0, k * nh, 64, k * nh + nh)), (k * 64, 40))
        tt = pn["fundo/topo_torre_poente"]
        prev.alpha_composite(tt.crop((32, k * TORRE_H, 96, k * TORRE_H + TORRE_H)), (k * 64, 144))
        ni = pn["ninho_poente"]
        prev.alpha_composite(ni.crop((0, k * 8, 20, k * 8 + 8)), (k * 64 + 36, 168))
    return prev


def _quadro(tira, k, i, fw=16):
    """Quadro i do degrau k de uma tira _poente (6 degraus empilhados)."""
    h = tira.size[1] // DEGRAUS
    return tira.crop((i * fw, k * h, i * fw + fw, k * h + h))


def previa_cena(pn, pp):
    """A cena final em cada degrau (como cutscene.gd monta): ceu, torre, ninho, o pato com o
    buque grande e a Pata a 18 px, e embaixo o casal_final. 1 coluna por degrau."""
    LW, LH = 96, 100
    prev = Image.new("RGBA", (DEGRAUS * LW, LH), (0, 0, 0, 255))
    for k in range(DEGRAUS):
        cel = Image.new("RGBA", (LW, LH), (0, 0, 0, 255))
        ceu = pn["fundo/ceu_poente"].crop((k, 100, k + 1, 100 + LH)).resize((LW, LH), Image.NEAREST)
        cel.alpha_composite(ceu)
        cel.alpha_composite(pn["fundo/topo_torre_poente"].crop((160, k * TORRE_H, 160 + LW, k * TORRE_H + TORRE_H)), (0, 8))
        chao = 8 + 32  # FLOOR_Y no recorte
        cel.alpha_composite(_quadro(pp["pato_parado_poente"], k, 0), (20 - 8, chao - 15))
        cel.alpha_composite(_quadro(pp["buque_grande_poente"], k, 3), (20 + 7 - 8, chao - 2 - 15))
        pata = _quadro(pp["pata_poente"], k, 2).transpose(Image.FLIP_LEFT_RIGHT)
        cel.alpha_composite(pata, (38 - 7, chao - 15))  # espelhada: pes (coluna 7) em x = 38
        cel.alpha_composite(_quadro(pn["ninho_poente"], k, 0, 20), (64, chao - 8))
        cel.alpha_composite(_quadro(pp["casal_final_poente"], k, 4, CASAL_W), (12, chao + 24))
        cel.alpha_composite(_quadro(pp["flor_unica_poente"], k, 0), (56, chao + 24))
        cel.alpha_composite(_quadro(pp["buque_pequeno_poente"], k, 0), (72, chao + 24))
        prev.alpha_composite(cel, (k * LW, 0))
    return prev
