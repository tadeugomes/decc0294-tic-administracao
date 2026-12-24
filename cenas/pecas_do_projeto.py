"""Cena: as peças do projeto entram numa pasta, e outra pessoa abre e confere."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comum import *
from objetos import *

nova_cena(12)
caixa((16.0, 6.6, 0.3), (0, -0.4, -0.16), "piso", raio=0.1)
P = (0.0, -0.4, 0)
pasta_g = pasta(P); pasta_g.scale = (1.5, 1.4, 1.2)
texto("Pasta do projeto", (0, -2.5, 0.35), 0.56)

pecas_ = (("problema", alvo, (-6.2, 0.9, 0)), ("dados", banco, (-4.0, -1.5, 0)), ("agente", modelo, (-2.6, 1.8, 0)),
          ("conferência", lupa, (2.8, 2.1, 0)), ("decisão", balanca, (4.2, -1.7, 0)), ("produto", produto, (6.2, 0.9, 0)))
for i, (nome, fazer, origem) in enumerate(pecas_):
    g = fazer((0, 0, 0))
    ini = 1.2 + i * 0.75
    destino = (-1.25 + i * 0.5, -0.4 + (0.3 if i % 2 else -0.3), 0.15)
    mover(g, 0.1, origem); mover(g, ini, origem)
    trajeto(g, ini, ini + 0.9, origem, destino, 2.0)
    for t, e in ((ini, 0.65 if fazer is balanca else 0.85), (ini + 0.9, 0.42)):
        g.scale = (e, e, e)
        g.keyframe_insert("scale", frame=seg(t))
    r = texto(nome, (origem[0], origem[1] - 0.9, origem[2] + 0.32), 0.46)
    visivel(r, 0, ini + 0.2)

t1 = texto("Cada peça vem de uma parte do livro", (0, 1.6, 3.3), 0.75)
visivel(t1, 0, 6.6)
t2 = texto("Outra pessoa abre, refaz e confere", (0, 1.6, 3.3), 0.75)
visivel(t2, 6.6)
outra = pessoa((0, 0, 0)); visivel(outra, 6.6)
mover(outra, 6.6, (-7.0, -0.8, 0)); mover(outra, 8.2, (-4.0, -0.8, 0))
n = texto("outra pessoa", (-4.0, -2.5, 0.35), 0.48, "pessoa"); visivel(n, 8.2)
pulsar(pasta_g, 8.5, 1.1)
marca = vazio("marca", (2.9, -0.9, 2.0))
cilindro(0.75, 0.18, (0, 0, 0), "ok", marca).rotation_euler = (math.radians(58), 0, 0)
texto("OK", (0, -0.16, 0.12), 0.62, "folha", marca)
visivel(marca, 9.6); pulsar(marca, 9.6, 1.4)
n2 = texto("conferido", (2.9, -0.9, 0.9), 0.5, "ok"); visivel(n2, 9.6)

renderizar(os.environ["SAIDA"])
