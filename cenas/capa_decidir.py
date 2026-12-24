"""Capa: a balança da decisão, as três propostas e a pessoa que assina."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comum import *
from objetos import *

cena = cenario_capa(4)
cilindro(5.3, 0.5, (3.0, 0, -0.25), "piso", lados=64)
b = balanca((2.0, 0.6, 0), inclinacao=0.3); b.scale = (2.0, 2.0, 2.0)
# propostas sobre os pratos (prato em z = 2.7 à esquerda e 1.5 à direita)
for x, z, n, cor in ((-0.4, 2.85, 3, "folha"), (4.4, 1.65, 2, "folha")):
    for i in range(n):
        f = folha((x, 0.6, z + i * 0.2), cor)
        f.scale = (0.9, 0.9, 0.9)
        f.rotation_euler = (0, 0, math.radians(i * 16 - 12))
# a devolutiva assinada e quem assina
c = contrato((4.6, -2.0, 0)); c.scale = (1.35, 1.35, 1.35); c.rotation_euler = (0, 0, math.radians(-14))
p = pessoa((6.0, -1.2, 0)); p.scale = (1.3, 1.3, 1.3)
tubo([(3.5, -2.8, 0.12), (4.5, -3.1, 0.12)], 0.11, "pessoa")
esfera(0.11, (3.4, -2.77, 0.12), "escuro")
moedas((-0.5, -1.9, 0)).scale = (1.15, 1.15, 1.15)
for pos, cor in (((-1.5, 0.5, 4.0), "violeta"), ((5.8, 0.8, 3.9), "ciano"), ((6.5, -0.4, 3.4), "rosa")):
    esfera(0.2, pos, cor, brilho=0.6)
deslocar(0.7)
renderizar_capa(os.environ["SAIDA"])
