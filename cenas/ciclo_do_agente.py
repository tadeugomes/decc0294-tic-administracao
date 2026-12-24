"""Cena 2: o ciclo ler, agir, observar, com pedido de permissão antes de gravar."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comum import *

nova_cena(15)
caixa((16.0, 8.2, 0.3), (0, -0.2, -0.16), "piso", raio=0.1)
m = modelo((0, -0.6, 0))
texto("Modelo decide", (0, -2.1, 0.35), 0.55, "maquina")

LER, AGIR, VER = (-5.4, 0.2, 0), (0.0, 3.0, 0), (5.4, 0.2, 0)
pasta(LER)
for i, x in enumerate((-0.5, 0.05, 0.6)):
    folha((LER[0] + x, LER[1] - 0.1, 0.2 + i * 0.09))
rot_ler = texto("1. Ler", (LER[0], LER[1] - 1.8, 0.4), 0.6)

ferramenta = vazio("ferramenta", AGIR)
caixa((1.9, 1.0, 0.8), (0, 0, 0.4), "violeta", ferramenta, raio=0.2)
caixa((0.5, 0.5, 0.35), (-0.45, 0, 0.95), "cinza", ferramenta)
caixa((0.5, 0.5, 0.35), (0.45, 0, 0.95), "cinza", ferramenta)
rot_agir = texto("2. Agir", (AGIR[0] + 2.2, AGIR[1], 0.8), 0.6)

tela = vazio("tela", VER)
caixa((2.6, 0.2, 1.7), (0, 0.4, 1.0), "escuro", tela)
caixa((2.3, 0.05, 1.4), (0, 0.28, 1.0), "folha", tela, raio=0)
caixa((0.6, 0.6, 0.12), (0, 0.4, 0.06), "escuro", tela)
rot_ver = texto("3. Observar", (VER[0], VER[1] - 1.8, 0.4), 0.6)
resultado = texto("soma: 18.950\ndeclarado: 18.450", (VER[0], VER[1] - 0.05, 1.35), 0.3, "risco")
visivel(resultado, 6.2)

ficha = esfera(0.3, (0, 0, 0), "maquina", brilho=0.5)
CENTRO = (0, -0.7, 1.9)
legendas = []


def legenda(frase, de, ate=None, cor="tinta"):
    t = texto(frase, (0, -3.7, 0.4), 0.62, cor)
    visivel(t, de, ate)


def visita(ini, destino, alvo):
    trajeto(ficha, ini, ini + 0.9, CENTRO, destino, 1.0)
    pulsar(alvo, ini + 0.9)
    trajeto(ficha, ini + 1.5, ini + 2.4, destino, CENTRO, 1.0)


visita(0.4, (LER[0], LER[1], 1.6), rot_ler)
legenda("Abre os três arquivos de proposta", 0.4, 3.0)
visita(3.1, (AGIR[0], AGIR[1], 1.9), ferramenta)
legenda("Roda uma soma dos itens", 3.1, 5.8)
visita(5.9, (VER[0], VER[1], 2.4), rot_ver)
legenda("O total declarado não bate com os itens", 5.9, 8.6, "risco")

# Permissão antes de gravar
barreira = vazio("barreira", (-2.8, -0.2, 0))
caixa((0.3, 2.6, 0.9), (0, 0, 0.45), "pessoa", barreira)
visivel(barreira, 8.7)
p = pessoa((-2.8, 2.0, 0))
visivel(p, 8.7)
legenda("Antes de gravar, pede permissão", 8.7, 11.2, "pessoa")
pulsar(m, 8.9)
mover(barreira, 10.4, (-2.8, -0.2, 0))
mover(barreira, 11.2, (-2.8, -0.2, -1.1))
nova = folha((0, 0, 0), "folha", "maquina")
trajeto(nova, 11.3, 12.6, (-0.6, -0.2, 1.8), (LER[0] + 0.1, LER[1] - 0.2, 0.75), 1.6)
visivel(nova, 11.3)
trajeto(ficha, 11.3, 12.6, CENTRO, (LER[0], LER[1], 1.8), 1.4)
legenda("Autorizado: grava o comparativo com os dois valores", 11.3, None, "ok")

renderizar(os.environ["SAIDA"])
