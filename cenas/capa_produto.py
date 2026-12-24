"""Capa: o processo em passos vira um produto na mão de outra pessoa."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comum import *
from objetos import *

cena = cenario_capa(4)
cilindro(5.3, 0.5, (3.0, 0, -0.25), "piso", lados=64)
# o processo: passos ligados, da esquerda para o produto
caminho = [(-1.2, -1.6, 0.12), (-0.2, 0.6, 0.12), (1.3, 1.6, 0.12), (3.0, 0.6, 0.12)]
tubo(caminho, 0.09, "cinza")
folha((-1.2, -1.7, 0.2)).scale = (1.5, 1.5, 1.5)
engrenagem((-0.3, 0.6, 0.1), raio=0.75)
lupa((1.2, 1.7, 0.1)).scale = (1.1, 1.1, 1.1)
# o produto, grande, e quem usa
cel = produto((3.5, -0.4, 0)); cel.scale = (2.1, 2.1, 2.1)
p = pessoa((6.2, -1.0, 0)); p.scale = (1.35, 1.35, 1.35)
marca = vazio("marca", (5.4, -1.6, 3.6))
cilindro(0.55, 0.16, (0, 0, 0), "ok", marca).rotation_euler = (math.radians(66), 0, 0)
tubo([(-0.25, -0.25, 0.05), (-0.05, -0.3, -0.15), (0.3, -0.25, 0.25)], 0.08, "folha", marca)
for pos, cor in (((-1.6, 0.4, 2.9), "pessoa"), ((0.3, 0.8, 4.2), "ciano"), ((6.4, 0.8, 3.3), "rosa")):
    esfera(0.2, pos, cor, brilho=0.6)
deslocar(0.9)
renderizar_capa(os.environ["SAIDA"])
