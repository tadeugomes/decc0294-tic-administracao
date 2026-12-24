"""Capa: ferramentas, preços e normas de hoje, sob a lupa."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comum import *
from objetos import *

cena = cenario_capa(4)
cilindro(5.3, 0.5, (3.0, 0, -0.25), "piso", lados=64)
pc = computador((2.4, 0.4, 0), tela="folha"); pc.scale = (2.0, 2.0, 2.0)
# linhas de uma tabela na tela
for i, (w, cor) in enumerate(((2.4, "maquina"), (1.7, "violeta"), (2.9, "ok"), (1.2, "pessoa"))):
    caixa((w, 0.06, 0.26), (0.8 + w / 2, 0.24, 3.05 - i * 0.5), cor, raio=0.04)
c = contrato((5.5, -0.7, 0)); c.scale = (1.3, 1.3, 1.3)
m = moedas((-0.5, -1.5, 0)); m.scale = (1.25, 1.25, 1.25)
n = nuvem((-0.3, 1.5, 2.2)); n.scale = (1.1, 1.1, 1.1)
l = lupa((3.9, -2.2, 0.1)); l.scale = (1.3, 1.3, 1.3)
for pos, cor in (((5.6, 1.0, 3.4), "rosa"), ((3.9, 0.8, 4.3), "ciano"), ((-1.8, 0.0, 1.8), "pessoa")):
    esfera(0.2, pos, cor, brilho=0.6)
deslocar(0.8)
renderizar_capa(os.environ["SAIDA"])
