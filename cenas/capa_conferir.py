"""Capa: a lupa sobre o relatório. As linhas conferidas em verde e o erro achado em coral."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comum import *
from objetos import *

cena = cenario_capa(2)
cilindro(4.9, 0.5, (2.5, 0.2, -0.25), "piso", lados=64)

# o relatório em pé, ligeiramente deitado para trás
rel = vazio("relatorio", (1.5, 0.3, 0.1))
caixa((4.2, 0.22, 5.0), (0, 0, 2.5), "folha", rel, raio=0.12)
caixa((2.4, 0.06, 0.3), (-0.55, -0.14, 4.45), "escuro", rel, raio=0.03)
for i, (larg, cor) in enumerate(((2.6, "cinza"), (2.3, "cinza"), (2.6, "risco"), (2.0, "cinza"), (2.5, "cinza"))):
    z = 3.65 - i * 0.72
    caixa((larg, 0.06, 0.2), (-0.6 - (2.6 - larg) / 2, -0.14, z), cor, rel, raio=0.03)
    marca = vazio("marca", (1.4, -0.16, z))
    marca.parent = rel
    ok = cor != "risco"
    cilindro(0.26, 0.08, (0, 0, 0), "ok" if ok else "risco", marca).rotation_euler = (math.radians(90), 0, 0)
    if ok:
        tubo([(-0.13, -0.08, 0.0), (-0.03, -0.08, -0.1), (0.14, -0.08, 0.11)], 0.04, "folha", marca)
    else:
        tubo([(-0.11, -0.08, -0.11), (0.11, -0.08, 0.11)], 0.045, "folha", marca)
        tubo([(-0.11, -0.08, 0.11), (0.11, -0.08, -0.11)], 0.045, "folha", marca)

# a lupa sobre a linha errada: aro aberto, para a linha continuar visível
z0 = 2.97
tubo(arco(2.55, z0, 1.25, 0, 360, y=-0.9), 0.17, "ciano")
tubo([(3.45, -0.9, z0 - 0.9), (4.65, -0.9, z0 - 2.0)], 0.25, "pessoa")

g = pessoa((6.0, -1.6, 0)); g.scale = (1.35, 1.35, 1.35)
for p, c in (((-1.3, -0.6, 4.3), "pessoa"), ((5.3, 0.4, 4.6), "ciano"), ((-0.9, -1.4, 1.2), "ok")):
    esfera(0.2, p, c, brilho=0.6)
for i, (p, giro) in enumerate((((-1.4, -1.9, 0.08), 20), ((-0.8, -2.3, 0.18), -12))):
    folha(p).rotation_euler = (0, 0, math.radians(giro))
deslocar(1.7)
renderizar_capa(os.environ["SAIDA"])
