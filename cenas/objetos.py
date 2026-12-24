"""Vocabulário de objetos do livro. Cada função devolve um grupo posicionado em `pos`.

Os mesmos objetos aparecem em capas, animações e ícones. A base de cada um fica em z = 0.
"""
import math
import bpy
from comum import CORES, material, vazio, caixa, cilindro, esfera, folha, pasta, pessoa, modelo, texto


def _malha(nome, v, f, cor, pai, brilho=0.0, chanfro=0.0):
    malha = bpy.data.meshes.new(nome)
    malha.from_pydata(v, [], f)
    o = bpy.data.objects.new(nome, malha)
    o.data.materials.append(material(cor, brilho))
    bpy.context.scene.collection.objects.link(o)
    o.parent = pai
    if chanfro:
        m = o.modifiers.new("chanfro", "BEVEL")
        m.width, m.segments = chanfro, 2
    return o


def prisma(pontos, espessura, pos=(0, 0, 0), cor="maquina", pai=None, brilho=0.0):
    """Polígono no plano XZ (de frente), extrudado em Y."""
    n, e = len(pontos), espessura / 2
    v = [(x, -e, z) for x, z in pontos] + [(x, e, z) for x, z in pontos]
    f = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
    f += [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    o = _malha("prisma", v, f, cor, pai, brilho, chanfro=0.04)
    o.location = pos
    return o


def tubo(pontos, raio, cor="maquina", pai=None, brilho=0.0, fechado=False):
    """Linha grossa passando pelos pontos (x, y, z)."""
    c = bpy.data.curves.new("tubo", "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = "3D", raio, 6, True
    s = c.splines.new("POLY")
    s.points.add(len(pontos) - 1)
    for p, (x, y, z) in zip(s.points, pontos):
        p.co = (x, y, z, 1)
    s.use_cyclic_u = fechado
    o = bpy.data.objects.new("tubo", c)
    o.data.materials.append(material(cor, brilho))
    bpy.context.scene.collection.objects.link(o)
    o.parent = pai
    return o


def arco(cx, cz, r, a0, a1, y=0.0, n=40):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y,
             cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def engrenagem(pos, cor="ciano", raio=0.8, dentes=9):
    g = vazio("engrenagem", pos)
    pts = []
    for i in range(dentes * 4):
        a = 2 * math.pi * i / (dentes * 4)
        r = raio if i % 4 in (0, 1) else raio * 0.76
        pts.append((r * math.cos(a), raio + r * math.sin(a)))
    prisma(pts, 0.35, (0, 0, 0), cor, g)
    cilindro(raio * 0.26, 0.42, (0, 0, raio), "escuro", g).rotation_euler = (math.radians(90), 0, 0)
    return g


def banco(pos, cor="violeta"):
    g = vazio("banco", pos)
    for i in range(3):
        cilindro(0.75, 0.42, (0, 0, 0.21 + i * 0.52), cor, g)
        cilindro(0.77, 0.08, (0, 0, 0.21 + i * 0.52), "folha", g)
    return g


def cadeado(pos, cor="pessoa"):
    g = vazio("cadeado", pos)
    caixa((1.3, 0.55, 1.05), (0, 0, 0.55), cor, g, raio=0.18)
    tubo([(-0.42, 0, 1.0)] + arco(0, 1.4, 0.42, 180, 0) + [(0.42, 0, 1.0)], 0.12, "folha", g)
    esfera(0.14, (0, -0.3, 0.65), "escuro", g)
    caixa((0.1, 0.06, 0.28), (0, -0.3, 0.45), "escuro", g, raio=0)
    return g


def escudo(pos, cor="ok"):
    g = vazio("escudo", pos)
    pts = [(-0.8, 1.6), (0, 1.9), (0.8, 1.6), (0.72, 0.75), (0, 0), (-0.72, 0.75)]
    prisma(pts, 0.35, (0, 0, 0), cor, g)
    tubo([(-0.35, -0.24, 1.05), (-0.08, -0.24, 0.75), (0.4, -0.24, 1.35)], 0.1, "folha", g)
    return g


def lupa(pos, cor="ciano"):
    g = vazio("lupa", pos)
    tubo(arco(0, 1.25, 0.62, 0, 360), 0.13, cor, g)
    cilindro(0.55, 0.06, (0, 0, 1.25), "folha", g).rotation_euler = (math.radians(90), 0, 0)
    tubo([(0.45, 0, 0.8), (0.95, 0, 0.15)], 0.17, "pessoa", g)
    return g


def balanca(pos, cor="pessoa", inclinacao=0.18):
    g = vazio("balanca", pos)
    cilindro(0.6, 0.14, (0, 0, 0.07), cor, g)
    cilindro(0.09, 1.8, (0, 0, 0.95), cor, g)
    esfera(0.17, (0, 0, 1.9), cor, g)
    tubo([(-1.2, 0, 1.85 + inclinacao), (1.2, 0, 1.85 - inclinacao)], 0.07, cor, g)
    for lado, cor_prato in ((-1, "maquina"), (1, "risco")):
        x, z = lado * 1.2, 1.85 - lado * inclinacao
        for dx in (-0.4, 0.4):
            tubo([(x, 0, z), (x + dx, 0, z - 0.8)], 0.025, "folha", g)
        cilindro(0.48, 0.1, (x, 0, z - 0.85), cor_prato, g)
    return g


def grafico(pos, alturas=(0.7, 1.2, 0.95, 1.7), cores=("maquina", "ciano", "violeta", "pessoa")):
    g = vazio("grafico", pos)
    n = len(alturas)
    caixa((0.55 * n + 0.2, 0.8, 0.12), (0, 0, 0.06), "folha", g)
    for i, h in enumerate(alturas):
        caixa((0.38, 0.38, h), ((i - (n - 1) / 2) * 0.55, 0, 0.12 + h / 2), cores[i % len(cores)], g)
    return g


def chave(pos, cor="pessoa"):
    g = vazio("chave", pos)
    tubo(arco(-0.6, 0.6, 0.42, 0, 360), 0.14, cor, g)
    tubo([(-0.18, 0, 0.6), (1.1, 0, 0.6)], 0.12, cor, g)
    tubo([(0.75, 0, 0.6), (0.75, 0, 0.22)], 0.11, cor, g)
    tubo([(1.08, 0, 0.6), (1.08, 0, 0.3)], 0.11, cor, g)
    return g


def envelope(pos, cor="folha"):
    g = vazio("envelope", pos)
    caixa((1.7, 0.18, 1.15), (0, 0, 0.6), cor, g)
    tubo([(-0.8, -0.12, 1.1), (0, -0.12, 0.55), (0.8, -0.12, 1.1)], 0.055, "maquina", g)
    return g


def contrato(pos, cor="folha"):
    g = vazio("contrato", pos)
    caixa((1.25, 0.12, 1.65), (0, 0, 0.83), cor, g)
    for i, w in enumerate((0.85, 0.85, 0.65, 0.85)):
        caixa((w, 0.03, 0.08), (-(0.85 - w) / 2, -0.08, 1.4 - i * 0.23), "cinza", g, raio=0)
    cilindro(0.22, 0.08, (0.3, -0.1, 0.4), "risco", g).rotation_euler = (math.radians(90), 0, 0)
    return g


def computador(pos, cor="escuro", tela="ciano"):
    g = vazio("computador", pos)
    caixa((2.2, 0.18, 1.4), (0, 0.1, 1.15), cor, g)
    caixa((1.95, 0.04, 1.15), (0, 0.0, 1.15), tela, g, raio=0, brilho=0.25)
    caixa((0.3, 0.2, 0.4), (0, 0.1, 0.35), cor, g)
    caixa((1.0, 0.7, 0.1), (0, 0, 0.05), cor, g)
    return g


def nuvem(pos, cor="folha"):
    g = vazio("nuvem", pos)
    for x, z, r in ((-0.65, 0.55, 0.45), (-0.05, 0.85, 0.68), (0.65, 0.6, 0.5), (0.1, 0.45, 0.45)):
        esfera(r, (x, 0, z), cor, g)
    return g


def alvo(pos, cor="risco"):
    g = vazio("alvo", pos)
    for i, (r, c) in enumerate(((0.9, cor), (0.65, "folha"), (0.4, cor), (0.16, "folha"))):
        cilindro(r, 0.14, (0, -i * 0.05, 0.95), c, g).rotation_euler = (math.radians(90), 0, 0)
    tubo([(0, -0.25, 0.95), (0.85, -0.95, 1.75)], 0.07, "pessoa", g)
    return g


def alerta(pos, cor="risco"):
    g = vazio("alerta", pos)
    prisma([(-1.0, 0.05), (1.0, 0.05), (0, 1.75)], 0.35, (0, 0, 0), cor, g)
    tubo([(0, -0.24, 1.15), (0, -0.24, 0.68)], 0.1, "folha", g)
    esfera(0.12, (0, -0.24, 0.36), "folha", g)
    return g


def bolha(pos, cor="maquina"):
    g = vazio("bolha", pos)
    caixa((1.8, 0.4, 1.15), (0, 0, 1.0), cor, g, raio=0.18)
    prisma([(-0.55, 0.5), (-0.1, 0.5), (-0.65, 0.0)], 0.3, (0, 0, 0), cor, g)
    for x in (-0.45, 0, 0.45):
        esfera(0.14, (x, -0.24, 1.0), "folha", g)
    return g


def pecas(pos, cores=("maquina", "ciano", "violeta", "pessoa", "rosa")):
    """Peças de texto (tokens) em fila."""
    g = vazio("pecas", pos)
    larguras = (0.55, 0.85, 0.4, 0.7, 0.5)
    x = -sum(larguras) / 2 - 0.2
    for w, c in zip(larguras, cores):
        caixa((w, 0.6, 0.5), (x + w / 2, 0, 0.3), c, g, raio=0.1)
        x += w + 0.1
    return g


def rede(pos, cor="violeta"):
    g = vazio("rede", pos)
    nos = [(-0.9, 0, 0.35), (-0.3, 0, 1.55), (0.15, 0, 0.75), (0.95, 0, 1.45), (0.85, 0, 0.3)]
    for a, b in ((0, 1), (0, 2), (1, 2), (1, 3), (2, 3), (2, 4), (3, 4), (0, 4)):
        tubo([nos[a], nos[b]], 0.04, "folha", g)
    for i, p in enumerate(nos):
        esfera(0.24, p, (cor, "maquina", "pessoa", "ciano", "rosa")[i], g, brilho=0.15)
    return g


def moedas(pos, cor="pessoa"):
    g = vazio("moedas", pos)
    for x, n in ((-0.55, 3), (0.1, 6), (0.75, 4)):
        for i in range(n):
            cilindro(0.3, 0.14, (x, 0, 0.07 + i * 0.17), cor, g)
    return g


def produto(pos, cor="rosa"):
    """Um celular com a primeira versão de um produto."""
    g = vazio("produto", pos)
    caixa((1.0, 0.18, 1.9), (0, 0, 0.95), "escuro", g, raio=0.12)
    caixa((0.86, 0.04, 1.65), (0, -0.1, 0.95), "folha", g, raio=0)
    for z, c, h in ((1.55, cor, 0.25), (1.15, "maquina", 0.3), (0.75, "ciano", 0.3), (0.35, "ok", 0.22)):
        caixa((0.68, 0.04, h), (0, -0.13, z), c, g, raio=0.02)
    return g


def ferramenta(pos, cor="escuro"):
    g = vazio("ferramenta", pos)
    caixa((1.7, 0.9, 0.8), (0, 0, 0.4), "violeta", g, raio=0.18)
    tubo([(-0.5, 0, 0.8), (-0.5, 0, 1.08), (0.5, 0, 1.08), (0.5, 0, 0.8)], 0.08, "escuro", g)
    caixa((1.74, 0.94, 0.12), (0, 0, 0.55), "escuro", g, raio=0.03)
    for dx in (-0.45, 0.45):
        caixa((0.22, 0.08, 0.26), (dx, -0.49, 0.55), "pessoa", g)
    return g


# nome do ícone: função sem argumentos além da posição
ICONES = {
    "pessoa": pessoa, "modelo": modelo, "folha": lambda p: _em_pe(folha(p)), "pasta": pasta,
    "ferramenta": ferramenta, "engrenagem": engrenagem, "banco": banco, "cadeado": cadeado,
    "escudo": escudo, "lupa": lupa, "balanca": balanca, "grafico": grafico, "chave": chave,
    "envelope": envelope, "contrato": contrato, "computador": computador, "nuvem": nuvem,
    "alvo": alvo, "alerta": alerta, "bolha": bolha, "pecas": pecas, "rede": rede,
    "moedas": moedas, "produto": produto,
}


def _em_pe(g):
    g.rotation_euler = (math.radians(75), 0, 0)
    return g
