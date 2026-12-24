"""Cena: duas tabelas se encaixam pela chave; o cliente repetido duplica o pedido."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comum import *

nova_cena(12)

# "tela": plano voltado para a câmera, em que x é a horizontal e y a vertical da imagem
tela = vazio("tela")
tela.rotation_euler = (math.radians(58), 0, 0)


def rotulo(frase, x, y, tamanho=0.45, cor="tinta", pai=None, z=0.14):
    o = texto(frase, (x, y, z), tamanho, cor, pai or tela)
    o.rotation_euler = (0, 0, 0)
    return o


def linha(x, y, celulas, cor="folha", cor_texto="escuro", chave=None, pai=None, tamanho=0.46):
    """Linha de tabela a partir da borda esquerda x. celulas: lista de (texto, largura)."""
    g = vazio("linha", (x, y, 0))
    g.parent = pai or tela
    e = 0.0
    for i, (frase, largura) in enumerate(celulas):
        fundo, tinta = ("pessoa", "escuro") if i == chave else (cor, cor_texto)
        caixa((largura - 0.08, 0.78, 0.16), (e + largura / 2, 0, 0), fundo, g, raio=0.07)
        rotulo(frase, e + largura / 2, 0, tamanho, tinta, g)
        e += largura
    return g


XP, XC = -7.6, 3.0
W = (1.5, 1.6, 1.4)
rotulo("pedidos", XP + 2.25, 2.55, 0.62, "maquina")
rotulo("clientes", XC + 1.9, 2.55, 0.62, "violeta")
linha(XP, 1.65, [("pedido", W[0]), ("cliente", W[1]), ("valor", W[2])], "maquina", "tinta")
linha(XC, 1.65, [("cliente", 1.6), ("região", 2.2)], "violeta", "tinta")

pedidos = [("P1", "C2", "900"), ("P2", "C1", "400"), ("P3", "C3", "650")]
clientes = [("C1", "Norte"), ("C2", "Sul"), ("C3", "Centro")]
Y = [0.65, -0.35, -1.35]
for (p, c, v), y in zip(pedidos, Y):
    # versão neutra até 1,6 s; depois a coluna-chave acende
    a = linha(XP, y, [(p, W[0]), (c, W[1]), (v, W[2])])
    visivel(a, 0, 1.6)
    b = linha(XP, y, [(p, W[0]), (c, W[1]), (v, W[2])], chave=1)
    visivel(b, 1.6)
for (c, r), y in zip(clientes, Y):
    a = linha(XC, y, [(c, 1.6), (r, 2.2)])
    visivel(a, 0, 1.6)
    b = linha(XC, y, [(c, 1.6), (r, 2.2)], chave=0)
    visivel(b, 1.6)

titulo = rotulo("Duas tabelas, uma chave", 0, 3.75, 0.72)


def legenda(frase, de, ate=None, cor="tinta"):
    o = rotulo(frase, 0, -3.65, 0.56, cor)
    visivel(o, de, ate)


legenda("o pedido guarda o código do cliente", 0.4, 3.0, "pessoa")
legenda("a junção leva a região até o pedido", 3.0, 7.0)

# cabeçalho da coluna que chega
novo_cab = linha(XP + sum(W), 1.65, [("região", 2.0)], "violeta", "tinta")
visivel(novo_cab, 3.0)

X_DESTINO = XP + sum(W)


def viajar(regiao, origem_y, destino_y, inicio, cor="folha", cor_texto="escuro"):
    g = linha(XC + 1.6, origem_y, [(regiao, 2.0)], cor, cor_texto)
    mover(g, inicio, (XC + 1.6, origem_y, 0))
    mover(g, inicio + 0.6, ((XC + 1.6 + X_DESTINO) / 2, (origem_y + destino_y) / 2 + 0.3, 1.4))
    mover(g, inicio + 1.2, (X_DESTINO, destino_y, 0))
    visivel(g, inicio)
    return g


# cada pedido busca a região do cliente de mesmo código
viajar("Sul", Y[1], Y[0], 3.2)
viajar("Norte", Y[0], Y[1], 4.3)
viajar("Centro", Y[2], Y[2], 5.4)

# cliente repetido no cadastro
legenda("o cadastro tem o cliente C2 duas vezes", 7.0, 9.2, "risco")
rep = linha(XC, -2.35, [("C2", 1.6), ("Sul", 2.2)], "risco", "tinta")
mover(rep, 7.2, (11.0, -2.35, 0))
mover(rep, 8.0, (XC, -2.35, 0))
visivel(rep, 7.2)

# o pedido P1 sai duas vezes
copia = linha(XP, -2.35, [("P1", W[0]), ("C2", W[1]), ("900", W[2])], "risco", "tinta")
mover(copia, 8.8, (XP, Y[0], 0.2))
mover(copia, 9.3, (XP - 0.2, (Y[0] - 2.35) / 2, 1.8))
mover(copia, 9.9, (XP, -2.35, 0))
visivel(copia, 8.8)
viajar("Sul", -2.35, -2.35, 9.2, "risco", "tinta")
legenda("o pedido sai duas vezes: 3 pedidos, 4 linhas, R$ 900 a mais", 9.2, None, "risco")

renderizar(os.environ["SAIDA"])
