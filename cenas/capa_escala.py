"""Capa: muitos textos entram pela esquerda e saem separados em quatro pilhas; a lupa confere alguns."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(__file__))
from comum import *
from objetos import *

cena = cenario_capa(3)
tela = vazio("tela")
tela.rotation_euler = (math.radians(58), 0, 0)
r = random.Random(9)


def ficha(x, y, z, cor, tinta, escala=1.0, giro=0.0):
    g = vazio("ficha", (x, y, z))
    g.parent = tela
    g.rotation_euler = (0, 0, giro)
    g.scale = (escala, escala, 1)
    caixa((0.82, 1.02, 0.07), (0, 0, 0), cor, g, raio=0.03)
    for i, w in enumerate((0.58, 0.58, 0.42, 0.55)):
        caixa((w, 0.07, 0.03), (-(0.58 - w) / 2, 0.29 - i * 0.19, 0.05), tinta, g, raio=0)
    return g


# nuvem de textos ainda sem classe
for i in range(34):
    ficha(r.uniform(-1.9, 1.7), r.uniform(-2.9, 3.0), i * 0.035, "folha", "cinza", r.uniform(0.62, 0.95), r.uniform(-0.6, 0.6))

# modelo no meio do caminho
m = modelo((0, 0, 0))
m.parent = tela
m.location = (2.95, -0.55, 0.4)
m.rotation_euler = (math.radians(-90), 0, 0)
m.scale = (1.15, 1.15, 1.15)

# quatro pilhas, uma por categoria
for j, cor in enumerate(("maquina", "pessoa", "violeta", "ok")):
    y = 2.55 - j * 1.68
    caixa((2.15, 1.42, 0.25), (6.35, y, -0.3), cor, tela, raio=0.2)
    for k in range((5, 6, 3, 2)[j]):
        ficha(5.75 + k * 0.24, y, 0.05 + k * 0.08, "folha", cor, 1.05)
    tubo([(3.9, 0.15, 0.2), (4.55, y * 0.75, 0.2), (5.15, y, 0.2)], 0.05, cor, tela, brilho=0.3)

# lupa sobre uma amostra
aro = tubo([(0.95 * math.cos(a), 0.95 * math.sin(a), 0) for a in [2 * math.pi * i / 48 for i in range(52)]], 0.15, "pessoa", tela)
aro.location = (-0.45, -1.35, 1.7)
tubo([(0.22, -2.05, 1.7), (1.25, -3.1, 1.7)], 0.24, "pessoa", tela)
ficha(-0.45, -1.35, 1.45, "folha", "maquina", 1.15, 0.12)
renderizar_capa(os.environ["SAIDA"])
