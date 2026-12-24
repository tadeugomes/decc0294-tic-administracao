"""Capa: esteira de pedaços de texto entrando no modelo, que escolhe o próximo entre candidatos."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comum import *
from objetos import *


def peca(pos, largura, cor, palavra="", brilho=0.0, tam=0.42):
    g = vazio("peca", pos)
    caixa((largura, 0.8, 0.62), (0, 0, 0), cor, g, raio=0.14, brilho=brilho)
    if palavra:
        texto(palavra, (0, -0.58, 0.02), tam, "folha" if cor not in ("folha", "pessoa") else "fundo", g)
    return g


cena = cenario_capa(1)
cilindro(5.6, 0.5, (3.0, 0, -0.45), "piso", lados=64)

# esteira
Y = -2.0
caixa((8.2, 1.35, 0.3), (1.7, Y, 0.35), "escuro", raio=0.14)
for i in range(11):
    r = cilindro(0.17, 1.5, (-2.2 + i * 0.78, Y, 0.35), "cinza")
    r.rotation_euler = (math.radians(90), 0, 0)
for x in (-1.9, 1.7, 5.3):
    caixa((0.25, 1.0, 0.5), (x, Y, 0.0), "cinza")
for x, w, c, t in ((-1.4, 1.0, "violeta", "O"), (0.15, 1.8, "maquina", "pedido"), (1.85, 1.25, "ciano", "foi"),
                   (3.55, 1.7, "ok", "aprov")):
    peca((x, Y, 0.86), w, c, t)

# o modelo, no fim da esteira
m = modelo((6.55, -1.5, 0))
m.scale = (1.75, 1.75, 1.75)

# candidatos ao próximo pedaço, com barras de probabilidade
for x, h, cor, palavra, br in ((0.3, 2.0, "ok", "ado", 0.35), (2.15, 1.05, "violeta", "eitado", 0.0),
                               (4.0, 0.55, "rosa", "amos", 0.0)):
    caixa((1.0, 0.6, h), (x, 0.9, 1.3 + h / 2), cor, raio=0.12, brilho=br)
    peca((x, 0.55, 1.05), 1.6, cor, palavra, br)

for pos, c in (((-1.7, 0.2, 2.4), "ciano"), ((7.9, 0.3, 3.6), "pessoa"), ((-0.3, 0.9, 3.7), "rosa")):
    esfera(0.2, pos, c, brilho=0.6)
deslocar(0.3)
renderizar_capa(os.environ["SAIDA"])
