"""Um bicho: cores, contorno, tracos sem contorno, linha das pernas, poses e a sequencia de 16."""
from animais_partes.mapa import render, respira, troca

N = 16  # quadros por animacao


class Bicho:
    def __init__(self, nome, cores, contorno, linhas, y_pernas, poses, seq):
        self.nome, self.cores, self.contorno, self.linhas = nome, cores, contorno, linhas
        self.y_pernas, self.poses, self.seq = y_pernas, poses, seq
        for k, g in poses.items():
            assert len(set(len(r) for r in g)) == 1, (nome, k)

    def quadros(self):
        """seq: 16 itens 'pose' ou 'pose+r' (respira) e/ou '+p' (pisca)."""
        out = []
        assert len(self.seq) == N, self.nome
        for item in self.seq:
            partes = item.split("+")
            g = self.poses[partes[0]]
            if "p" in partes[1:]:
                g = troca(g, "e", "z")  # olho fechado: palpebra
            if "r" in partes[1:]:
                g = respira(g, self.y_pernas)
            out.append(render(g, self.cores, self.contorno, self.linhas))
        return out
