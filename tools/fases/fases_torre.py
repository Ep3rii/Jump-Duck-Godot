"""Desenho das fases da torre feitas por codigo (gerar.py monta as cenas).
  fase4      -> Fase 5  O CORREDOR DO REI: comeca do lado de fora, na beira do brejo (lama com
                lajes de pedra, juncos, nevoa; Parallax com o tema anterior Base da torre a esquerda
                da fachada); o pato entra pelo arco da base da torre e segue um corredor real
                (piso com tapete, estandartes, tochas, escadas) ate a porta da sala do trono.
  fase5      -> Fase 6  A SALA DO TRONO: poucos inimigos; no fim, a arena do trono: fala curta do
                Rei Gaviao, duelo de 5 golpes so com mergulhos; ele desafia o pato, deixa cair a
                chave dourada e voa para o topo. Depois da arena, uma escada curta (3 degraus)
                sobe ate a placa de saida, que so deixa passar com a chave.
  fase6      -> Fase 7  A ESCADARIA: torre vertical (~6 telas) subida por duas torres de escada
                VAI-E-VOLTA lado a lado, ligadas por passarelas com pedras que caem. Cheia de
                enfeites da torre (enfeites_torre.py: estantes, armaduras, barris, quadros,
                tapecarias, escudos, janelas, correntes, teias).
  fase7      -> Fase 8  VENTO FORTE: torre vertical (~7 telas), duas torres vai-e-volta com
                rajadas de vento (forca 0,5) nos lances e correntes de ar na chamine entre elas;
                enfeites nos pisos e paredes fora do vento.
  fase_final -> Fase 10 O TOPO DA TORRE, o TERRACO a ceu aberto (2026-12-13: sem teto, ameias
                ao longo do caminho e da arena): o pato sai andando de dentro da PORTA DO
                TERRACO (a mesma que ele abriu com a chave no fim da fase 9, portao_topo.tscn,
                arte de revisao_37_porta_terraco.py), que fecha atras dele; caminho longo ate a
                porta grande (so abre com a chave dourada; a camera
                nao mostra o outro lado) e uma antessala de 3 blocos ate a grade da arena; o pato
                entra, o Rei fala e a luta final comeca (ressaltos de meio-bloco fino, 3 caixas
                que atordoam o Rei). Depois da vitoria, a placa leva ao final.

Gavioezinhos (voam baixo e devagar, gaviaozinho.gd altura_voo): so patrulham sobre piso reto,
nunca entre plataformas na diagonal (no meio de um lance ou no vao de um pulo entre lances).
Placas (pedido 2026-11-28d): so as de historia/aviso e a da mecanica nova (degraus finos).

Todas: saida = placa com seta perto da borda direita (o pato sai andando por uma abertura na
parede), entrada andando pela abertura da parede esquerda, Parallax com tema e tema_seguinte
(temas de parallax.gd: 6 Corredor, 7 Trono, 8 Escadaria, 9 Vento, 10 Poco, 11 Topo), chao do fim
com o piso de tapete ate a borda (pedra com pedra) e tochas de parede espalhadas (tochas_auto).

ESCADAS VAI-E-VOLTA (vai_e_volta): escada de servico entre duas paredes (colunas lw e rw), uma
camada so (EscadasFundo, degraus finos de mao unica). Um lance sobe para a direita ate o patamar
junto a parede da direita; o seguinte comeca nesse patamar e sobe para a esquerda POR CIMA do
anterior ate o patamar junto a parede da esquerda, e assim por diante. Os lances nunca se cruzam:
a folga entre um lance e o de cima e de 52 px (o pulo simples nao alcanca, a cabeca nao bate).
No patamar o pato anda ate a parede, vira e sobe; BAIXO + PULO desce para o lance de baixo.
As torres tem passagens nos pilares (pilar) nas linhas das passarelas/correntes.

O desenho de cada fase fica em tools/fases/fases_torre_partes/ (um modulo por fase, mais as
escadas e as pecas comuns); aqui so o catalogo que o gerar.py usa."""
from fases_torre_partes.corredor_do_rei import corredor_do_rei
from fases_torre_partes.escadaria import escadaria
from fases_torre_partes.poco_alto import poco_alto
from fases_torre_partes.sala_do_trono import sala_do_trono
from fases_torre_partes.topo_da_torre import topo_da_torre
from fases_torre_partes.vento_forte import vento_forte

FASES = {"fase4": corredor_do_rei, "fase5": sala_do_trono, "fase6": escadaria,
         "fase7": vento_forte, "fase8": poco_alto, "fase_final": topo_da_torre}
