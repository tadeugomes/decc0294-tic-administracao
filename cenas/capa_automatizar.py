"""Capa: a esteira do fluxo. Documentos entram, a máquina trabalha e a pessoa aprova antes da saída."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comum import *
from objetos import *

cena = cenario_capa(2)
cilindro(5.0, 0.5, (2.3, 0.2, -0.25), "piso", lados=64)

# a esteira
caixa((9.0, 1.7, 0.5), (2.2, -0.9, 0.55), "escuro", raio=0.22)
for i in range(10):
    c = cilindro(0.2, 1.75, (-1.85 + i * 0.9, -0.9, 0.55), "cinza")
    c.rotation_euler = (math.radians(90), 0, 0)
for x in (-1.6, 6.0):
    caixa((0.4, 1.2, 0.45), (x, -0.9, 0.18), "cinza")

# documentos: chegam brancos, saem verdes
for i, x in enumerate((-1.7, -0.45)):
    folha((x, -0.9, 0.9)).rotation_euler = (0, 0, math.radians(6 - i * 12))
for x in (5.7,):
    f = folha((x, -0.9, 0.9), "ok", "folha")

# a máquina sobre a esteira
for x in (0.75, 2.45):
    caixa((0.3, 0.3, 2.4), (x, 0.15, 1.2), "maquina", raio=0.08)
m = modelo((1.6, 0.15, 2.0)); m.scale = (1.55, 1.55, 1.55)
caixa((0.3, 0.3, 0.55), (1.6, -0.7, 2.15), "cinza")
engrenagem((0.1, 1.5, 1.9), "ciano", raio=0.85)
engrenagem((-0.9, 1.5, 0.95), "violeta", raio=0.6)

# antes da saída, a pessoa aprova
g = pessoa((4.2, -2.55, 0)); g.scale = (1.5, 1.5, 1.5)
marca = vazio("marca", (4.2, -2.2, 3.55))
cilindro(0.62, 0.18, (0, 0, 0), "ok", marca).rotation_euler = (math.radians(58), 0, 0)
tubo([(-0.3, -0.18, 0.07), (-0.08, -0.18, -0.15), (0.32, -0.18, 0.27)], 0.085, "folha", marca)
for p, c in (((-1.1, 0.0, 3.6), "pessoa"), ((3.1, 0.6, 4.1), "rosa"), ((6.0, 0.2, 2.9), "ciano")):
    esfera(0.2, p, c, brilho=0.6)
deslocar(1.4)
renderizar_capa(os.environ["SAIDA"])
