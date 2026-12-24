"""A mesa de contexto: o modelo só vê o que cabe na mesa. A pessoa escolhe o que entra."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comum import *

nova_cena(12)
TOPO = 1.0            # altura do tampo
ESQ, MIL = -4.1, 0.13  # borda esquerda da mesa e largura de mil tokens
CAPACIDADE = 60
DIR = ESQ + CAPACIDADE * MIL

caixa((16.0, 8.0, 0.3), (0, -0.4, -0.16), "piso", raio=0.1)
caixa((DIR - ESQ + 0.3, 2.9, 0.26), ((ESQ + DIR) / 2, -0.5, TOPO - 0.13), "violeta", raio=0.08)
for x in (ESQ + 0.2, DIR - 0.2):
    for y in (-1.7, 0.7):
        caixa((0.24, 0.24, TOPO - 0.26), (x, y, (TOPO - 0.26) / 2), "escuro", raio=0.05)
texto("a mesa: janela de 60 mil tokens", ((ESQ + DIR) / 2, -2.45, 0.35), 0.5, "tinta")

m = modelo((5.85, -0.2, 0)); m.scale = (1.55, 1.55, 1.55)
texto("Modelo", (5.85, -2.45, 0.35), 0.55, "maquina")
p = pessoa((-6.2, -0.4, 0)); p.scale = (1.25, 1.25, 1.25)
texto("Pessoa", (-6.2, -2.45, 0.35), 0.55, "pessoa")


def bloco(nome, mil, cor, tinta, detalhe=None):
    """Um documento deitado na mesa, com largura proporcional ao tamanho."""
    g = vazio(nome)
    largura = mil * MIL - 0.1
    caixa((largura, 2.3, 0.2), (0, 0, 0.1), cor, g, raio=0.06)
    texto(nome, (0, -0.05, 0.62), 0.42 if largura > 1.2 else 0.34, tinta, g)
    texto(detalhe or f"{mil} mil", (0, -0.75, 0.5), 0.36, tinta, g)
    return g


def centro(inicio_mil, mil, y=-0.5, z=TOPO):
    return (ESQ + (inicio_mil + mil / 2) * MIL, y, z)


def chegar(obj, de, ate, destino):
    trajeto(obj, de, ate, (-5.4, -0.4, 2.6), destino, 1.4)
    visivel(obj, de)


regras = bloco("regras", 10, "pessoa", "fundo")
chegar(regras, 0.5, 1.3, centro(0, 10))
conversa = bloco("conversa antiga", 20, "cinza", "fundo")
chegar(conversa, 1.4, 2.3, centro(10, 20))
edital = bloco("edital", 15, "folha", "fundo")
chegar(edital, 2.4, 3.3, centro(30, 15))

# as propostas não cabem: chegam, batem na borda e caem
fora = bloco("3 propostas", 25, "risco", "folha")
trajeto(fora, 3.8, 4.8, (-5.4, -0.4, 2.6), centro(45, 25, z=TOPO + 0.3), 1.6)
mover(fora, 5.2, centro(45, 25, z=TOPO + 0.3))
mover(fora, 6.0, (4.3, -3.9, 0.05))
visivel(fora, 3.8, 9.4)
aviso = texto("não coube: o modelo não vê", (-0.8, -3.7, 0.3), 0.55, "risco")
visivel(aviso, 5.6, 8.6)

# a pessoa resume a conversa e abre espaço
visivel(conversa, 1.4, 7.4)
resumo = bloco("resumo", 10, "cinza", "fundo")
mover(resumo, 7.4, centro(10, 10))
visivel(resumo, 7.4)
pulsar(resumo, 7.5, 1.25)
mover(edital, 7.8, centro(30, 15))
mover(edital, 8.7, centro(20, 15))

entrou = bloco("3 propostas", 25, "folha", "fundo")
trajeto(entrou, 9.4, 10.4, (4.3, -3.9, 0.05), centro(35, 25), 2.2)
visivel(entrou, 9.4)

marca = vazio("marca", (5.85, -0.6, 2.9))
cilindro(0.45, 0.15, (0, 0, 0), "ok", marca).rotation_euler = (math.radians(58), 0, 0)
texto("OK", (0, -0.12, 0.08), 0.4, "folha", marca)
visivel(marca, 10.8)
pulsar(marca, 10.8, 1.35)
pulsar(m, 10.8, 1.1)

TITULO = (0, 1.7, 2.95)
for frase, de, ate in (("O modelo só vê o que está sobre a mesa", 0, 3.8),
                       ("A mesa encheu: algo fica de fora", 3.8, 7.0),
                       ("A pessoa escolhe o que entra", 7.0, None)):
    t = texto(frase, TITULO, 0.7)
    visivel(t, de, ate)
total = lambda frase, de, ate: visivel(texto(frase, (0.6, 1.05, 1.9), 0.5, "pessoa"), de, ate)
total("ocupado: 10 mil", 1.3, 2.3)
total("ocupado: 30 mil", 2.3, 3.3)
total("ocupado: 45 de 60 mil", 3.3, 7.4)
total("ocupado: 35 de 60 mil", 7.4, 10.4)
total("ocupado: 60 de 60 mil", 10.4, None)

renderizar(os.environ["SAIDA"])
