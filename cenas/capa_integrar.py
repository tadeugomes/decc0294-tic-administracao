"""Capa: quatro colunas de cor, uma por parte do livro, sustentam um projeto conferido."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comum import *
from objetos import *

cena = cenario_capa(4)
cilindro(5.3, 0.5, (3.0, 0, -0.25), "piso", lados=64)
# quatro blocos, um por parte, cada qual com um objeto em cima
for x, y, h, cor, fazer in ((-0.6, -0.7, 0.8, "maquina", modelo), (1.5, 0.5, 1.5, "pessoa", cadeado),
                            (3.9, 0.5, 2.2, "ok", grafico), (6.0, -0.7, 1.1, "violeta", balanca)):
    caixa((1.75, 1.75, h), (x, y, h / 2), cor, raio=0.16)
    g = fazer((x, y, h))
    g.scale = (0.85, 0.85, 0.85) if fazer is not balanca else (0.7, 0.7, 0.7)
# a pasta aberta na frente e a lupa que confere
pa = pasta((2.6, -2.3, 0)); pa.scale = (1.25, 0.9, 1.0)
for i, x in enumerate((-0.7, 0.0, 0.7)):
    f = folha((2.6 + x, -2.35, 0.25 + i * 0.08))
    f.rotation_euler = (0, 0, math.radians(8 - 8 * i))
l = lupa((4.9, -2.6, 0.1)); l.scale = (1.15, 1.15, 1.15)
marca = vazio("marca", (2.7, 0.4, 4.3))
cilindro(0.65, 0.16, (0, 0, 0), "ok", marca).rotation_euler = (math.radians(66), 0, 0)
tubo([(-0.3, -0.28, 0.05), (-0.05, -0.33, -0.18), (0.35, -0.28, 0.28)], 0.09, "folha", marca)
for pos, cor in (((-0.8, 0.8, 3.0), "rosa"), ((5.7, 1.0, 4.0), "ciano"), ((0.6, 0.6, 4.1), "pessoa")):
    esfera(0.18, pos, cor, brilho=0.6)
deslocar(0.7)
renderizar_capa(os.environ["SAIDA"])
