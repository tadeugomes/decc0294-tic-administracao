"""Capa: a linha de corte separa os casos; alguns ficam do lado errado."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(__file__))
from comum import *
from objetos import *

cena = cenario_capa(3)
cilindro(5.6, 0.5, (2.9, 0, -0.55), "piso", lados=64)

# cerca dourada: o limiar, em diagonal para aparecer como superfície
X_CORTE, GIRO = 3.0, math.radians(-30)
cerca = vazio("cerca", (X_CORTE, 0, 0))
cerca.rotation_euler = (0, 0, GIRO)
for z in (0.25, 0.85, 1.45):
    caixa((0.18, 6.6, 0.2), (0, 0, z - 0.2), "pessoa", cerca, raio=0.06, brilho=0.3)
for i in range(9):
    caixa((0.2, 0.2, 1.75), (0, -3.3 + i * 0.825, 0.6), "pessoa", cerca, raio=0.05, brilho=0.22)

r = random.Random(4)
postos = []


def espalhar(n, d0, d1, cor, raio=0.34):
    """Esferas a uma distância d0..d1 da cerca (negativa: antes do corte)."""
    feitos = 0
    while feitos < n:
        d, y = r.uniform(d0, d1), r.uniform(-2.7, 2.7)
        x = X_CORTE + d - y * math.tan(GIRO)
        if not -1.7 < x < 7.6 or math.hypot(x - 2.9, y * 1.25) > 5.2:
            continue
        if all(math.hypot(x - a, y - b) > 0.84 for a, b in postos):
            postos.append((x, y))
            esfera(raio, (x, y, raio - 0.3), cor, brilho=0.08)
            feitos += 1


espalhar(14, -4.6, -0.8, "ciano")
espalhar(2, -3.0, -0.8, "risco")     # passaram sem alarme
espalhar(8, 0.9, 4.0, "risco")
espalhar(2, 0.9, 3.5, "ciano")       # alarme sem motivo
p = pessoa((X_CORTE - 2.1, -3.9, -0.3))
p.scale = (1.25, 1.25, 1.25)
renderizar_capa(os.environ["SAIDA"])
