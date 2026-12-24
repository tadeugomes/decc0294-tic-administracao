"""Capa: o modelo no centro da oficina, com arquivos e ferramentas ao redor."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comum import *
from objetos import *

cena = cenario_capa(1)
cilindro(5.2, 0.5, (3.2, 0, -0.25), "piso", lados=64)
m = modelo((2.9, -0.3, 0)); m.scale = (2.1, 2.1, 2.1)
pasta((-0.4, -0.6, 0))
for i, x in enumerate((-0.6, 0.0, 0.6)):
    folha((-0.4 + x, -0.7, 0.2 + i * 0.1))
ferramenta((6.3, 1.2, 0)).scale = (1.2, 1.2, 1.2)
engrenagem((5.0, 2.8, 1.0), raio=0.9)
pessoa((6.4, -2.0, 0))
for i, (p, c) in enumerate((((0.2, 0.6, 2.2), "folha"), ((0.9, 1.0, 3.0), "folha"), ((2.2, 1.0, 3.3), "maquina"))):
    f = folha(p, c, "maquina" if c == "folha" else "folha")
    f.rotation_euler = (math.radians(50), math.radians(-25 + i * 20), math.radians(i * 12))
for p, c in (((0.6, -0.4, 1.7), "ciano"), ((4.9, -1.4, 2.6), "pessoa"), ((4.3, 1.6, 3.6), "rosa")):
    esfera(0.22, p, c, brilho=0.6)
deslocar(1.5)
renderizar_capa(os.environ["SAIDA"])
