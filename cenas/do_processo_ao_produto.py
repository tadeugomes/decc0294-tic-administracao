"""Cena: hoje uma pessoa carrega o processo; no produto, outra pessoa o usa sozinha."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comum import *
from objetos import *

nova_cena(12)
caixa((16.0, 6.4, 0.3), (0, -0.4, -0.16), "piso", raio=0.1)

# Parte 1, de 0 a 6 s: o processo depende de quem faz
t1 = texto("Hoje: o processo mora em uma pessoa", (0, 1.6, 2.9), 0.8)
visivel(t1, 0, 6)
XS = (-5.4, -2.7, 0.0, 2.7, 5.4)
passos = ("abrir", "digitar", "conferir", "montar", "enviar")
estacoes = []
for x, nome in zip(XS, passos):
    base = cilindro(0.95, 0.2, (x, 0.2, 0.1), "escuro")
    rotulo = texto(nome, (x, -2.2, 0.3), 0.52)
    visivel(base, 0, 6); visivel(rotulo, 0, 6)
p = pessoa((0, 0, 0)); f = folha((0, 0, 0))
for i, x in enumerate(XS):
    t = 0.4 + i * 0.75
    mover(p, t, (x - 0.45, -0.5, 0)); mover(p, t + 0.3, (x - 0.45, -0.5, 0))
    mover(f, t, (x + 0.45, -0.6, 0.45)); mover(f, t + 0.3, (x + 0.45, -0.6, 0.45))
visivel(p, 0.0, 4.4); visivel(f, 0.0, 6)
a = alerta((3.6, -0.5, 0.2)); visivel(a, 4.4, 6); pulsar(a, 4.5, 1.3)
n1 = texto("saiu de férias: o trabalho para", (0, -0.4, 2.9), 0.6, "risco"); visivel(n1, 4.4, 6)

# Parte 2, de 6 a 12 s: o produto
t2 = texto("Produto: outra pessoa usa sozinha", (0, 1.6, 2.9), 0.8)
visivel(t2, 6)
cel = produto((1.0, 0.0, 0), "rosa"); cel.scale = (1.35, 1.35, 1.35)
visivel(cel, 6)
outra = pessoa((-5.2, -0.5, 0)); visivel(outra, 6)
n2 = texto("outra pessoa", (-5.2, -2.3, 0.3), 0.52, "pessoa"); visivel(n2, 6)
n3 = texto("produto", (1.0, -2.3, 0.3), 0.52); visivel(n3, 6)
for i, preco in enumerate(("12,50", "11,90", "13,00")):
    ini = 6.6 + i * 0.6
    item = vazio("preco", (0, 0, 0))
    caixa((1.2, 0.3, 0.55), (0, 0, 0), "pessoa", item)
    texto(preco, (0, -0.2, 0.12), 0.34, "escuro", item)
    trajeto(item, ini, ini + 0.8, (-4.4, -0.5, 1.6), (0.6, -0.6, 1.3), 1.5)
    visivel(item, ini, ini + 0.85)
pulsar(cel, 8.8, 1.5)
mapa = folha((0, 0, 0))
trajeto(mapa, 9.2, 10.4, (1.4, -0.6, 1.6), (5.0, -0.6, 0.5), 1.6)
mapa.scale = (1.3, 1.3, 1.3)
visivel(mapa, 9.2)
n4 = texto("mapa pronto: vence B", (5.0, -0.4, 2.0), 0.54, "maquina"); visivel(n4, 10.4)
marca = vazio("marca", (5.8, -1.3, 0.9))
cilindro(0.42, 0.12, (0, 0, 0), "ok", marca).rotation_euler = (math.radians(58), 0, 0)
texto("OK", (0, -0.12, 0.08), 0.38, "folha", marca)
visivel(marca, 10.9); pulsar(marca, 10.9, 1.4)

renderizar(os.environ["SAIDA"])
