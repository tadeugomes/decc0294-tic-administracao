"""Capa: a mesa de trabalho do modelo. A pessoa entrega o pedido; o que não cabe fica no chão."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comum import *
from objetos import *

cena = cenario_capa(2)
cilindro(4.9, 0.5, (2.3, 0.2, -0.25), "piso", lados=64)

# a mesa: tampo e quatro pés
caixa((5.6, 3.0, 0.28), (2.2, -0.2, 1.3), "violeta", raio=0.12)
for dx in (-2.5, 2.5):
    for dy in (-1.2, 1.2):
        caixa((0.28, 0.28, 1.2), (2.2 + dx, -0.2 + dy, 0.6), "escuro", raio=0.06)

# sobre a mesa: o que o modelo está lendo
m = modelo((3.9, 0.2, 1.44)); m.scale = (1.55, 1.55, 1.55)
for i, (x, y, giro) in enumerate(((0.35, -0.7, 8), (1.5, -0.85, -6), (0.9, 0.45, 14), (2.35, -0.95, 3))):
    f = folha((x, y, 1.52 + i * 0.025))
    f.rotation_euler = (0, 0, math.radians(giro))
    f.scale = (1.15, 1.15, 1.15)

# o que não coube
for p, giro in (((-1.4, -2.3, 0.08), 28), ((-0.6, -2.9, 0.1), -16), ((0.4, -2.6, 0.06), 40)):
    f = folha(p, "cinza", "escuro")
    f.rotation_euler = (0, 0, math.radians(giro))

# a pessoa entrega o pedido
g = pessoa((-1.5, -0.2, 0)); g.scale = (1.5, 1.5, 1.5)
pedido = folha((-0.45, -0.6, 2.75), "pessoa", "folha")
pedido.rotation_euler = (math.radians(58), 0, math.radians(8))
pedido.scale = (1.25, 1.25, 1.25)
for p, c in (((0.7, -0.4, 3.2), "pessoa"), ((1.55, -0.3, 3.4), "pessoa"), ((2.4, -0.2, 3.35), "pessoa")):
    esfera(0.13, p, c, brilho=0.7)
deslocar(1.6)
renderizar_capa(os.environ["SAIDA"])
