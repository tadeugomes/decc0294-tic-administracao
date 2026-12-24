"""Capa: o cargo como um painel de tarefas; parte vai para a máquina, parte fica com a pessoa."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comum import *
from objetos import *


def tarefa(pos, cor, giro=(0, 0, 0), escala=1.0):
    g = vazio("tarefa", pos)
    caixa((1.25, 0.3, 0.95), (0, 0, 0), cor, g, raio=0.14)
    for dz, w in ((0.17, 0.75), (-0.05, 0.75), (-0.27, 0.45)):
        caixa((w, 0.04, 0.09), (-(0.75 - w) / 2, -0.17, dz), "folha", g, raio=0)
    g.rotation_euler = tuple(math.radians(a) for a in giro)
    g.scale = (escala, escala, escala)
    return g


cena = cenario_capa(1)
cilindro(5.4, 0.5, (2.9, 0, -0.25), "piso", lados=64)

# o painel do cargo: 3 x 3 tarefas, com três vazios de onde saíram as da máquina
X, Z = (0.0, 1.42, 2.84), (0.62, 1.72, 2.82)
plano = {(0, 0): "pessoa", (1, 0): "violeta", (2, 0): "violeta",
         (0, 1): "violeta", (1, 1): "pessoa", (2, 1): "maquina",
         (0, 2): "pessoa", (1, 2): "maquina"}
caixa((4.5, 0.14, 3.55), (1.42, 0.25, 1.77), "escuro", raio=0.12)
for (i, j), cor in plano.items():
    tarefa((X[i], -0.05, Z[j]), cor)

# tarefas que saem do painel rumo à máquina
for pos, giro, e in (((3.55, -0.9, 3.45), (0, -14, 8), 0.95), ((4.75, -1.0, 3.75), (0, 6, -10), 0.82),
                     ((5.85, -1.1, 3.45), (0, 24, 6), 0.68)):
    tarefa(pos, "maquina", giro, e)

m = modelo((6.25, -0.9, 0))
m.scale = (1.75, 1.75, 1.75)
p = pessoa((-1.05, -2.5, 0))
p.scale = (1.45, 1.45, 1.45)
tarefa((0.05, -2.9, 1.55), "pessoa", (0, -10, 0), 0.95)
lupa((1.45, -3.5, 0)).scale = (0.85, 0.85, 0.85)
balanca((4.2, -2.8, 0), inclinacao=0.14).scale = (0.85, 0.85, 0.85)
for pos, c in (((-1.8, 0.0, 3.2), "ciano"), ((7.6, 0.4, 2.9), "rosa")):
    esfera(0.2, pos, c, brilho=0.6)
deslocar(0.35)
renderizar_capa(os.environ["SAIDA"])
