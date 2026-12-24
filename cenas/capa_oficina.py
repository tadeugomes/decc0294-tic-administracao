"""Capa: a bancada da oficina, com computador, pasta, ferramentas e a linha de versões salvas."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comum import *
from objetos import *

cena = cenario_capa(1)
cilindro(5.6, 0.5, (2.9, 0, -0.25), "piso", lados=64)

c = computador((2.7, -0.4, 0))
c.scale = (2.0, 2.0, 2.0)
# na tela: um pedido (âmbar), os passos da máquina (azul) e o item conferido (verde)
caixa((2.1, 0.06, 0.38), (3.35, -0.55, 3.05), "pessoa", raio=0.1)
for z, w in ((2.48, 2.7), (2.02, 2.2)):
    caixa((w, 0.06, 0.28), (1.2 + w / 2, -0.55, z), "maquina", raio=0.08)
caixa((1.3, 0.06, 0.34), (1.85, -0.55, 1.5), "ok", raio=0.1)
# o agente e a pasta aparecem na tela e na frente dela
pasta((-0.35, -2.4, 0)).scale = (0.95, 0.95, 0.95)
for i, x in enumerate((-0.55, 0.05, 0.65)):
    folha((-0.35 + x, -2.45, 0.22 + i * 0.1))
ferramenta((6.0, -2.0, 0)).scale = (1.35, 1.35, 1.35)
chave((3.0, -3.3, 0)).scale = (1.1, 1.1, 1.1)
m = modelo((6.6, 0.4, 0))
m.scale = (1.35, 1.35, 1.35)

# linha de versões salvas
pontos = [(-1.4, 0.4, 2.3), (0.0, 0.6, 3.55), (1.9, 0.8, 4.0), (3.9, 0.8, 4.0), (5.9, 0.6, 3.75)]
tubo(pontos, 0.09, "folha")
for p, cor in zip(pontos, ("cinza", "maquina", "violeta", "pessoa", "ok")):
    esfera(0.34, p, cor, brilho=0.25)
x, y, z = pontos[-1]
tubo([(x - 0.18, y - 0.45, z), (x - 0.02, y - 0.45, z - 0.16), (x + 0.22, y - 0.45, z + 0.18)], 0.07, "folha")
deslocar(0.45)
renderizar_capa(os.environ["SAIDA"])
