"""Programa entregue para aplicar a regra de desconto. Confira com os seus casos antes de usar."""


def desconto(valor, inadimplente, a_vista):
    if a_vista and valor <= 1000:
        return 2
    if inadimplente:
        return 0
    if valor > 5000:
        return 8
    if valor > 1000:
        return 4
    return 0
