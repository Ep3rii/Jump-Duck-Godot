"""Revisao de arte, lote 5: chefes (jacare gigante e gaviao chefe) e portoes das arenas.

Tudo desenhado direto em pixels do jogo (1 px do arquivo = 1 px do jogo), so com cores da
Endesga 32, alfa 0 ou 255. Reaproveita o corpo e as marcas de dano do chefes.py
(tools/arte/chefes_partes/) e acrescenta os estados que faltavam, cada animacao com 16 desenhos diferentes:

chefe_jacare.png  -- quadros de 72x32, 96 por linha, 5 linhas (uma por golpe levado, JG_ESTAGIOS)
   0..15 nado      uma onda corre do pescoco ate a ponta da cauda: corcova + vale no dorso,
                   cristas subindo e descendo cada uma na sua fase, cauda em arco de ate 4 px
                   (a ponta faz uma elipse), patas remando em fase oposta (abrem empurrando,
                   fecham voltando), cabeca respirando 1 px; pisca 1x. Diferenca minima entre
                   quadros do bloco >= 85 px
  16..31 salto     uma pose por fase do arco: 16 = saindo da agua (focinho para cima) ... 31 =
                   caindo de volta (focinho para baixo); o jogo escolhe pela velocidade vertical
  32..47 mordida   abertura gradual em 16 passos (a maxila sobe 1 px a cada 2 quadros e, nos
                   impares, a ponta da mandibula cai 1 px)
  48..63 dor       dor de dente (bochecha inchada, curativo e estrelas), igual ao chefes.py
  64..79 pisao     tocado 1 vez ao levar o pisao: cabeca achatada, olhos em X, tontura, bolhas
                   e volta ao normal piscando
  80..95 derrota   achata, vira de barriga para cima (16 passos) e fica boiando com as patas
                   tremendo e bolhas saindo
chefe_gaviao.png  -- quadros de 48x48, 192 por linha, 5 linhas de dano (G_NIVEIS)
   0..15 voo           batida assimetrica (desce rapido com a asa aberta, sobe com ela dobrada)
  16..31 grito         asas no alto vibrando, bico aberto, corpo tremendo
  32..47 mergulho      32..39 entrada (a asa fecha e o corpo inclina; tocada 1 vez),
                       40..47 laco (asa colada tremendo, linhas de vento passando)
  48..63 investida     (chefes.py)
  64..79 atordoado     (chefes.py)
  80..95 raspar garras pairando baixo, batida curta com 16 angulos de asa, corpo subindo 1 px;
                       cada garra estica, risca para tras, recolhe e volta (a de tras meio ciclo
                       atrasada, em laranja mais fundo); faisca e risco de poeira so na que raspa
  96..111 furia        penas erissadas, asas no alto e a paleta be4a2f/e43b44/a22633 pulsando
 112..127 fuga c/ chave voo subindo com a chave dourada pendurada nas garras, rindo
 128..143 fala         pairando devagar, o bico mexendo como quem fala
 144..159 derrota      rodopio com olhos em X e penas soltando
 160..175 grito clarao  o grito com a paleta trocada por ffffff/fee761 (pisca do aviso)
 176..191 voo furia     o voo com a paleta vermelha (pulsos da etapa 2)
  Contorno externo 3e2731 (o mesmo das aves menores); 181425 so no miolo (pupila, sobrancelha).
  EXCECAO CONSCIENTE: o jacare gigante fica com contorno 193c3e (JV_ESC), igual ao jacare comum
  (jacare.png, lote 2), e nao 3e2731 como os outros chefes. Se um dia mudar, mudar os dois
  jacares juntos, nunca so o chefe.
portao_fazenda.png / portao_torre.png -- 16 quadros de 16x48, 0 = aberto ... 15 = fechado. As
  alturas sao as de objetos.py (PORTAO_ALTURAS); os quadros cheios do fim (10, 12, 14, 15) agora
  sao desenhos diferentes (juncos balancando / brilho descendo pelas barras e faiscas no chao).
  Contorno: barranco 3e2731 com a grama em 193c3e; grade de ferro em 181425.

Uso: python tools/arte/revisao_05_chefes.py [--salvar]
  previa: tools/arte/saida/revisao_05.png (+ revisao_05_*.gif); --salvar grava os PNG 1:1.
As partes ficam em tools/arte/revisao_05_chefes_partes/ (jacare, gaviao, portoes, conferencia,
imagens); aqui so a entrada e a ordem de gravacao."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_05_chefes_partes.conferencia import confere  # noqa: E402
from revisao_05_chefes_partes.gaviao_tira import G_BLOCOS, tira_gaviao  # noqa: E402
from revisao_05_chefes_partes.imagens import png  # noqa: E402
from revisao_05_chefes_partes.jacare_tira import JAC_BLOCOS, tira_jacare  # noqa: E402
from revisao_05_chefes_partes.portoes import portao_fazenda, portao_torre  # noqa: E402
from revisao_05_chefes_partes.previas import folhas, gifs  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)


def main():
    salvar = "--salvar" in sys.argv
    print("jacare gigante...")
    jac = tira_jacare()
    print("gaviao chefe...")
    gav = tira_gaviao()
    print("portoes...")
    pf = [[portao_fazenda(q) for q in range(16)]]
    pt = [[portao_torre(q) for q in range(16)]]
    probs = []
    probs += confere("chefe_jacare", jac, JAC_BLOCOS)
    probs += confere("chefe_gaviao", gav, G_BLOCOS)
    probs += confere("portao_fazenda", pf)
    probs += confere("portao_torre", pt)
    folhas(jac, gav, pf, pt, OUT)
    gifs(jac, gav, pf, pt, OUT)
    if probs:
        print("PROBLEMAS:")
        for p in probs:
            print("  -", p)
    else:
        print("conferencia: tudo com 16 desenhos distintos por bloco e na paleta")
    if salvar:
        png(jac, os.path.join(ARTE, "chefe_jacare.png"))
        png(gav, os.path.join(ARTE, "chefe_gaviao.png"))
        png(pf, os.path.join(ARTE, "portao_fazenda.png"))
        png(pt, os.path.join(ARTE, "portao_torre.png"))
        print("salvo: chefe_jacare, chefe_gaviao, portao_fazenda, portao_torre")
    print("ok")


if __name__ == "__main__":
    main()
