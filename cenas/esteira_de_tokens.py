"""Esteira de tokens: o modelo lê os pedaços, mostra candidatos com probabilidades e escolhe o próximo."""
import math, os, sys
import bpy
sys.path.insert(0, os.path.dirname(__file__))
from comum import *

nova_cena(12, escala=15.2)
bpy.context.scene.camera.location.z += 1.0  # enquadra esteira e candidatos
Y_ESTEIRA, Z_PECA = -1.3, 0.88
P_BOCA = (4.7, -1.2, 1.7)


def peca(pos, largura, cor, palavra, brilho=0.0, fundura=0.85, altura=0.66):
    g = vazio("peca", pos)
    caixa((largura, fundura, altura), (0, 0, 0), cor, g, raio=0.14, brilho=brilho)
    # o texto vai à frente da peça e sobe o bastante para a câmera inclinada o ver no centro
    texto(palavra, (0, -fundura / 2 - 0.2, 0.62 * (fundura / 2 + 0.2)), 0.5, "fundo" if cor in ("folha", "pessoa") else "folha", g)
    return g


# cenário: piso, esteira e modelo
caixa((15.0, 8.4, 0.3), (0, -0.9, -0.16), "piso", raio=0.1)
caixa((10.0, 1.3, 0.3), (-2.45, Y_ESTEIRA, 0.36), "escuro", raio=0.14)
for i in range(13):
    r = cilindro(0.17, 1.45, (-7.15 + i * 0.78, Y_ESTEIRA, 0.36), "cinza")
    r.rotation_euler = (math.radians(90), 0, 0)
m = modelo((4.9, -1.1, 0))
m.scale = (1.85, 1.85, 1.85)
texto("Modelo", (4.9, -2.75, 0.2), 0.6, "maquina")

# legendas
for de, ate, frase, cor in ((0.0, 2.6, "O texto entra em pedaços: os tokens", "tinta"),
                            (2.6, 4.4, "O modelo lê todos os pedaços", "maquina"),
                            (4.4, 6.4, "e calcula a chance de cada continuação", "tinta"),
                            (6.4, 8.4, "Um pedaço é escolhido e entra na fila", "ok"),
                            (8.4, 10.6, "O sorteio nem sempre leva o mais provável", "pessoa"),
                            (10.6, None, "O ciclo se repete, pedaço por pedaço", "tinta")):
    visivel(texto(frase, (-0.6, -4.35, 0.3), 0.66, cor), de, ate)
visivel(texto("Próximo token", (-3.9, 0.3, 4.72), 0.6, "cinza"), 4.4, 8.2)
visivel(texto("Próximo token", (-3.9, 0.3, 4.72), 0.6, "cinza"), 8.6, 10.6)

# os três primeiros tokens chegam pela esteira
ENTRADA = (("O", 0.8, "violeta", -6.55, 0.2), ("pedido", 1.75, "maquina", -5.12, 0.6),
           ("foi", 1.0, "ciano", -3.59, 1.0))
for palavra, largura, cor, x, t in ENTRADA:
    g = peca((x, Y_ESTEIRA, Z_PECA), largura, cor, palavra)
    mover(g, t, (x - 4.5, Y_ESTEIRA, Z_PECA))
    mover(g, t + 1.2, (x, Y_ESTEIRA, Z_PECA))
    visivel(g, t + 0.15)


def leitura(inicio, xs):
    for i, x in enumerate(xs):
        s = esfera(0.17, (0, 0, 0), "folha", brilho=0.6)
        t = inicio + i * 0.18
        trajeto(s, t, t + 0.8, (x, Y_ESTEIRA, 1.35), P_BOCA, 1.7)
        visivel(s, t, t + 0.82)


leitura(2.7, (-6.55, -5.12, -3.59))
for quando in (3.7, 8.9):
    for t, e in ((quando, 1.85), (quando + 0.3, 2.1), (quando + 0.6, 1.85)):
        m.scale = (e, e, e)
        m.keyframe_insert("scale", frame=seg(t))


def rodada(inicio, fim, candidatos, escolhido, sai_em, destino_x, largura_destino):
    """Três candidatos com barra de probabilidade; o escolhido desce para a esteira."""
    for i, (palavra, p, cor) in enumerate(candidatos):
        z = 3.6 - i * 0.95
        rotulo = peca((-3.9, 0.5, z), 2.5, cor, palavra, fundura=0.25, altura=0.62)
        visivel(rotulo, inicio + i * 0.12, fim)
        barra = vazio("barra", (-2.4, 0.5, z))
        comprimento = 7.0 * p / 100
        caixa((comprimento, 0.5, 0.42), (comprimento / 2, 0, 0), cor, barra, raio=0.08)
        barra.scale = (0.02, 1, 1)
        barra.keyframe_insert("scale", frame=seg(inicio + i * 0.12))
        barra.scale = (1, 1, 1)
        barra.keyframe_insert("scale", frame=seg(inicio + 0.8 + i * 0.12))
        visivel(barra, inicio + i * 0.12, fim)
        numero = texto(f"{p}%", (-2.4 + comprimento + 0.65, 0.2, z), 0.52, "tinta")
        visivel(numero, inicio + 0.8 + i * 0.12, fim)
        if i == escolhido:
            aro = caixa((2.78, 0.1, 0.82), (-3.9, 0.7, z - 0.12), "folha", raio=0.04, brilho=0.6)
            visivel(aro, sai_em - 0.5, fim)
            novo = peca((-3.9, 0.3, z), largura_destino, cor, palavra, 0.15)
            trajeto(novo, sai_em, sai_em + 0.9, (-3.9, 0.3, z), (destino_x, Y_ESTEIRA, Z_PECA), 0.7)
            visivel(novo, sai_em)


rodada(4.5, 8.2, (("aprovado", 62, "ok"), ("enviado", 23, "violeta"), ("cancelado", 9, "rosa")),
       0, 6.9, -1.67, 2.5)
leitura(8.0, (-5.12, -3.59, -1.67))
rodada(8.7, 11.9, (("hoje", 48, "maquina"), ("ontem", 34, "violeta"), ("pelo", 12, "rosa")),
       1, 10.1, 0.35, 1.3)

renderizar(os.environ["SAIDA"])
