"""Gera as propostas fictícias do caso e do desafio do capítulo sobre agentes."""
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
# fornecedor: (itens, frete, total declarado na proposta)
CASO = {
    "Alfa Móveis": ([(12, "Cadeira giratória", 680), (6, "Mesa de trabalho", 1120), (3, "Armário", 1090)], 550, 18700),
    "Beta Comercial": ([(12, "Cadeira giratória", 700), (6, "Mesa de trabalho", 1150), (3, "Armário", 1000)], 650, 18450),
    "Gama Escritórios": ([(12, "Cadeira giratória", 690), (6, "Mesa de trabalho", 1180), (3, "Armário", 1290)], 0, 19230),
}
DESAFIO = {
    "Delta Informática": ([(20, "Monitor 24 polegadas", 890), (20, "Suporte articulado", 135)], 480, 20980),
    "Épsilon Tecnologia": ([(20, "Monitor 24 polegadas", 905), (20, "Suporte articulado", 120)], 350, 20850),
    "Zeta Suprimentos": ([(20, "Monitor 24 polegadas", 870), (20, "Suporte articulado", 160)], 900, 20600),
}


def real(v):
    return f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def gravar(pasta, propostas):
    for letra, (nome, (itens, frete, declarado)) in zip("abc", propostas.items()):
        linhas = [f"Fornecedor: {nome} (fictício)", "Proposta de preços", "",
                  "Quantidade | Item | Preço unitário (R$)"]
        linhas += [f"{q} | {item} | {real(preco)}" for q, item, preco in itens]
        linhas += ["", f"Frete (R$): {real(frete)}", f"Total declarado (R$): {real(declarado)}", ""]
        (pasta / f"proposta-{letra}.txt").write_text("\n".join(linhas), encoding="utf-8")


gravar(RAIZ / "dados" / "compras", CASO)
gravar(RAIZ / "desafios" / "compras", DESAFIO)
