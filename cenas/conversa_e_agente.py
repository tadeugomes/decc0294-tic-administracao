"""Cena 1: na conversa a pessoa leva e traz; o agente age dentro da pasta."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comum import *

nova_cena(12)
P_PESSOA, P_MODELO, P_PASTA = (-5.2, -0.4, 0), (4.8, -0.4, 0), (0.0, -0.6, 0)
caixa((16.0, 7.0, 0.3), (0, -0.4, -0.16), "piso", raio=0.1)
pessoa(P_PESSOA)
m = modelo(P_MODELO)
pasta(P_PASTA)
texto("Pessoa", (-5.2, -2.4, 0.4), 0.55, "pessoa")
texto("Modelo", (4.8, -2.4, 0.4), 0.55, "maquina")
texto("Pasta do projeto", (0.0, -2.4, 0.4), 0.55)
for i, x in enumerate((-0.55, 0.0, 0.55)):
    folha((x, -0.5, 0.2 + i * 0.09))

# Parte 1, de 0 a 7 s: conversa
t1 = texto("Conversa: a pessoa leva e traz", (0, 1.6, 2.9), 0.85)
visivel(t1, 0, 7)
ida = folha((0, 0, 0))
alto_p, alto_m = (-4.2, -0.4, 1.7), (3.6, -0.4, 1.9)
trajeto(ida, 0.4, 1.4, (0.0, -0.5, 0.5), (-4.2, -0.4, 1.7), 1.6)
trajeto(ida, 1.8, 2.8, alto_p, alto_m, 1.8)
pulsar(m, 2.8)
visivel(ida, 0.4, 3.3)
volta = folha((0, 0, 0), "folha", "maquina")
trajeto(volta, 3.4, 4.6, alto_m, alto_p, 1.8)
trajeto(volta, 5.1, 6.4, alto_p, (0.0, -0.5, 0.65), 1.6)
visivel(volta, 3.4, 7)
n1 = texto("copia e anexa", (-2.0, -0.4, 3.0), 0.56, "pessoa"); visivel(n1, 0.4, 3.0)
n2 = texto("copia a resposta e salva", (-1.8, -0.4, 3.0), 0.56, "pessoa"); visivel(n2, 4.6, 6.8)

# Parte 2, de 7 a 14 s: agente
t2 = texto("Agente: a máquina age, a pessoa confere", (0, 1.6, 2.9), 0.85)
visivel(t2, 7)
pedido = esfera(0.28, (0, 0, 0), "pessoa", brilho=0.3)
trajeto(pedido, 7.3, 8.3, (-4.6, -0.4, 1.9), (4.0, -0.4, 1.7), 1.6)
visivel(pedido, 7.3, 8.4)
pulsar(m, 8.3)
n3 = texto("um pedido", (-2.6, -0.4, 2.0), 0.56, "pessoa"); visivel(n3, 7.3, 8.6)
for i, x in enumerate((-0.55, 0.0, 0.55)):
    lida = folha((0, 0, 0), "folha", "maquina")
    ini = 8.6 + i * 0.6
    trajeto(lida, ini, ini + 0.7, (x, -0.5, 0.45), (3.7, -0.4, 1.4), 1.6)
    visivel(lida, ini, ini + 0.75)
n4 = texto("lê os arquivos", (2.2, -0.4, 3.0), 0.56, "maquina"); visivel(n4, 8.6, 10.6)
novo = folha((0, 0, 0), "folha", "maquina")
trajeto(novo, 11.0, 12.0, (3.6, -0.4, 1.6), (0.0, -0.5, 0.65), 1.8)
visivel(novo, 11.0)
n5 = texto("grava o resultado", (4.6, -0.4, 3.0), 0.56, "maquina"); visivel(n5, 11.0, 12.3)
marca = vazio("marca", (-3.9, -0.4, 2.2))
cilindro(0.5, 0.15, (0, 0, 0), "ok", marca).rotation_euler = (math.radians(58), 0, 0)
texto("OK", (0, -0.12, 0.08), 0.45, "folha", marca)
visivel(marca, 12.4)
pulsar(marca, 12.4, 1.4)
n6 = texto("a pessoa confere", (-2.6, -0.4, 3.0), 0.56, "pessoa"); visivel(n6, 12.4)

renderizar(os.environ["SAIDA"])
