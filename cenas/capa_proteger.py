"""Capa: o escudo entre as pessoas e uma carta que traz uma linha escondida."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comum import *
from objetos import *

cena = cenario_capa(2)
cilindro(5.0, 0.5, (2.3, 0.2, -0.25), "piso", lados=64)

# o escudo, elemento principal
e = escudo((2.3, -0.3, 0.15)); e.scale = (2.35, 2.0, 2.35)

# protegidos, à esquerda
for p, s in (((-1.1, -0.6, 0), 1.25), ((-0.35, 0.9, 0), 1.1)):
    g = pessoa(p); g.scale = (s, s, s)
c = cadeado((-0.4, -2.2, 0)); c.scale = (0.85, 0.85, 0.85)

# a carta que chega de fora, com a linha escondida
carta = vazio("carta", (5.3, -1.3, 0.75))
caixa((2.0, 0.14, 2.6), (0, 0, 1.3), "folha", carta, raio=0.08)
for i, (larg, cor) in enumerate(((1.4, "cinza"), (1.4, "cinza"), (1.0, "cinza"), (1.4, "risco"), (1.2, "cinza"))):
    caixa((larg, 0.05, 0.13), (-(1.4 - larg) / 2, -0.1, 2.15 - i * 0.4), cor, carta, raio=0.02)
carta.rotation_euler = (0, math.radians(9), 0)
alerta((5.4, 0.2, 3.3)).scale = (0.8, 0.8, 0.8)
chave((-0.9, 0.2, 3.5), "pessoa").scale = (0.8, 0.8, 0.8)
for p, cor in (((0.3, 0.4, 4.3), "ok"), ((4.4, 0.4, 4.5), "ciano"), ((4.2, -1.8, 0.4), "risco")):
    esfera(0.2, p, cor, brilho=0.6)
deslocar(1.1)
renderizar_capa(os.environ["SAIDA"])
