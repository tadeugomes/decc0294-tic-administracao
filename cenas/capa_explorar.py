"""Capa: uma lupa sobre os pontos dos dados, com um valor que foge dos demais."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comum import *
from objetos import *

cena = cenario_capa(3)
tela = vazio("tela")
tela.rotation_euler = (math.radians(58), 0, 0)

# eixo e pontos empilhados
caixa((9.0, 0.09, 0.09), (2.9, -2.35, 0), "cinza", tela, raio=0.02)
pilhas = [1, 4, 9, 6, 3, 1, 0, 0, 1, 0, 0, 0, 1]
for i, n in enumerate(pilhas):
    for k in range(n):
        cor = "risco" if i > 6 else ("ciano" if i in (2, 3) else "maquina")
        esfera(0.23, (-1.1 + i * 0.66, -2.02 + k * 0.49, 0.1), cor, tela, brilho=0.12)

# mediana marcada
x_med = -1.1 + 2 * 0.66 + 0.33
caixa((0.09, 5.1, 0.09), (x_med, 0.15, -0.3), "pessoa", tela, raio=0.02, brilho=0.4)

# lupa sobre o atraso isolado
aro = tubo([(1.28 * math.cos(a), 1.28 * math.sin(a), 0) for a in [2 * math.pi * i / 48 for i in range(52)]], 0.17, "folha", tela)
aro.location = (6.82, -1.55, 0.55)
cabo = tubo([(5.9, -2.45, 0.55), (4.95, -3.45, 0.55)], 0.3, "pessoa", tela)

# barras ao fundo
for i, (h, c) in enumerate(((1.3, "violeta"), (2.1, "ciano"), (1.7, "maquina"), (3.2, "pessoa"))):
    caixa((0.62, h, 0.4), (3.9 + i * 0.82, 0.1 + h / 2, -0.4), c, tela, raio=0.1)
renderizar_capa(os.environ["SAIDA"])
