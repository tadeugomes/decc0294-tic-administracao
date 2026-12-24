"""Capa: duas tabelas em pé, ligadas pela chave."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comum import *
from objetos import *

cena = cenario_capa(3)
tela = vazio("tela")
tela.rotation_euler = (math.radians(58), 0, 0)


def painel(x, y, larguras, linhas, cabecalho, coluna_chave):
    """Tabela desenhada no plano da imagem; (x, y) é o canto superior esquerdo."""
    total, alt = sum(larguras), 0.66
    caixa((total + 0.35, alt * (linhas + 1) + 0.3, 0.2), (x + total / 2, y - alt * linhas / 2, -0.25), "folha", tela, raio=0.2)
    for i in range(linhas + 1):
        e = x
        for j, w in enumerate(larguras):
            if j == coluna_chave:
                cor = "pessoa"
            else:
                cor = cabecalho if i == 0 else "escuro"
            caixa((w - 0.14, alt - 0.16, 0.14), (e + w / 2, y - i * alt, 0), cor, tela, raio=0.07)
            if i and j != coluna_chave:
                largura = w * (0.42 + 0.14 * ((i + j) % 3))
                caixa((largura, 0.1, 0.06), (e + 0.18 + largura / 2, y - i * alt, 0.1), "folha", tela, raio=0)
            e += w


painel(-1.5, 0.95, (0.95, 0.95, 1.55), 6, "maquina", 1)
painel(4.3, 0.95, (0.95, 1.75), 4, "violeta", 0)

# ligações entre chaves iguais
ya = [0.95 - 0.66 * i for i in range(1, 7)]
yb = [0.95 - 0.66 * i for i in range(1, 5)]
for i, j, cor in ((0, 1, "ciano"), (2, 0, "ok"), (3, 3, "ciano"), (5, 2, "ok")):
    a, b = (-0.07, ya[i]), (4.37, yb[j])
    pontos = []
    for k in range(21):
        t = k / 20
        s = t * t * (3 - 2 * t)
        pontos.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * s, 0.45 * math.sin(math.pi * t) + 0.1))
    tubo(pontos, 0.055, cor, tela, brilho=0.35)

g = chave((2.45, 2.45, 0.6), "pessoa")
g.parent = tela
g.rotation_euler = (math.radians(-90), 0, math.radians(0))
g.scale = (1.55, 1.55, 1.55)
for (x, y, c, r) in ((-0.6, 2.4, "rosa", 0.2), (7.2, 1.9, "ciano", 0.24), (3.0, -3.0, "violeta", 0.18)):
    esfera(r, (x, y, 0.3), c, tela, brilho=0.6)
renderizar_capa(os.environ["SAIDA"])
