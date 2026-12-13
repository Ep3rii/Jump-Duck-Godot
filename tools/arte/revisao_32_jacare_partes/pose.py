"""Parametros de uma pose do jacare."""
from revisao_32_jacare_partes.medidas import HX, PX

INICIO_RAMPA_MAXILA = 55   # a maxila comeca a subir depois desta coluna (cranio)


class Pose:
    """Parametros de uma pose (tudo em px inteiros, salvo as inclinacoes)."""

    def __init__(self, **kw):
        self.dano = 0
        self.cauda = None          # funcao x -> deslocamento vertical (cauda, x < 30)
        self.cristas = None        # funcao n -> altura extra da crista n (0..)
        self.cristas_deitadas = False
        self.pt = (0, 0, 6)        # pata de tras (dx, dy, largura)
        self.pf = (0, 0, 6)        # pata da frente
        self.lift = 0              # maxila inteira sobe (px)
        self.ka = 0.0              # e ainda inclina para cima (px por coluna depois da dobradica)
        self.low = 0               # mandibula desce (px)
        self.kb = 0.0
        self.cab_dy = 0            # cabeca inteira (maxila + mandibula) desce/sobe
        self.corpo_dx = 0          # corpo e cauda puxando para tras (cabeca parada)
        self.corpo_dy = 0          # dorso sobe (-) / desce (+) 1 px (respira, se debate)
        self.achata = 0            # o topo do corpo e da cabeca desce (amassado)
        self.olho = "normal"
        self.giro = 0
        self.lingua = 0            # px de lingua pendurada (boca fechada)
        self.lingua_dx = 0
        self.vao_desde = None      # boca vazia desta coluna em diante (preso)
        self.inclina = 0.0         # salto: coluna x sobe round(inclina * (x - PX))
        self.dx = 0                # recuo do desenho inteiro
        self.dorso_plano = False   # desmaiado: dorso das colunas da plataforma em PLAT_Y
        self.dentes_cerrados = False
        self.__dict__.update(kw)

    # deslocamentos por coluna --------------------------------------------------------
    def sobe(self, x):
        """Quanto a maxila da coluna x sobe (rampa no cranio, inclinacao depois da dobradica)."""
        if x <= INICIO_RAMPA_MAXILA:
            return 0
        if x < HX:
            return int(round(self.lift * (x - INICIO_RAMPA_MAXILA) / (HX - INICIO_RAMPA_MAXILA)))
        return self.lift + int(round((x - HX) * self.ka))

    def desce(self, x):
        if x < HX:
            return 0
        return self.low + int(round((x - HX) * self.kb))

    def sh(self, x):
        return -int(round(self.inclina * (x - PX)))
