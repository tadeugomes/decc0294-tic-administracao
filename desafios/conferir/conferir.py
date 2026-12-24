"""Confere os casos de teste do desafio: resultados esperados e capacidade de pegar defeitos."""
import csv
import re
import sys
from pathlib import Path

PASTA = Path(__file__).resolve().parent
COLUNAS = ["valor", "tem_nota", "dias", "categoria", "esperado"]


def regra(c, limite_dias=30, limite=200, limite_refeicao=80, estrito=True, ordem_nota=True, outra=True):
    acima = (lambda a, b: a > b) if estrito else (lambda a, b: a >= b)
    if ordem_nota and not c["nota"]:
        return "recusar"
    if acima(c["dias"], limite_dias):
        return "recusar"
    if outra and c["categoria"] == "outra":
        return "gerente"
    if c["categoria"] == "refeicao" and acima(c["valor"], limite_refeicao):
        return "gerente"
    if acima(c["valor"], limite):
        return "gerente"
    return "aprovar"


DEFEITOS = {
    "trata o número do limite como se já fosse 'acima'": {"estrito": False},
    "esquece de exigir a nota fiscal": {"ordem_nota": False},
    "esquece a categoria 'outra'": {"outra": False},
    "esquece o limite da refeição": {"limite_refeicao": 10 ** 9},
    "usa prazo de 60 dias": {"limite_dias": 60},
}


def numero(texto):
    t = re.sub(r"[^\d,.]", "", str(texto))
    if "," in t:
        t = t.replace(".", "").replace(",", ".")
    return float(t)


def ler_casos():
    caminho = PASTA / "casos.csv"
    if not caminho.exists():
        return None, ["Falta o arquivo casos.csv nesta pasta."]
    texto = caminho.read_text(encoding="utf-8-sig").strip().splitlines()
    if not texto:
        return None, ["O casos.csv está vazio."]
    separador = ";" if ";" in texto[0] else ","
    linhas = list(csv.DictReader(texto, delimiter=separador))
    faltam = [c for c in COLUNAS if not linhas or c not in linhas[0]]
    if faltam:
        return None, [f"Faltam colunas: {', '.join(faltam)}."]
    casos, falhas = [], []
    for n, l in enumerate(linhas, 2):
        try:
            categoria = l["categoria"].strip().lower().replace("ç", "c").replace("ã", "a")
            c = {"linha": n, "valor": numero(l["valor"]), "nota": l["tem_nota"].strip().lower().startswith("s"),
                 "dias": int(l["dias"]), "categoria": categoria, "esperado": l["esperado"].strip().lower()}
        except (ValueError, AttributeError):
            falhas.append(f"Linha {n}: valor e dias precisam ser números.")
            continue
        if categoria not in ("transporte", "refeicao", "outra"):
            falhas.append(f"Linha {n}: categoria deve ser transporte, refeicao ou outra.")
        casos.append(c)
    return casos, falhas


def main():
    casos, falhas = ler_casos()
    if casos is None:
        return falhas
    if len(casos) < 8:
        falhas.append(f"Há {len(casos)} casos; são necessários ao menos 8.")
    for c in casos:
        certo = regra(c)
        if c["esperado"] != certo:
            falhas.append(f"Linha {c['linha']}: o resultado esperado não segue a regra. Releia a ordem das condições.")
    if falhas:
        return falhas
    for nome, ajuste in DEFEITOS.items():
        if all(regra(c, **ajuste) == c["esperado"] for c in casos):
            falhas.append(f"Nenhum caso pega o programa que {nome}.")
    return falhas


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    falhas = main()
    print("\n".join(falhas) if falhas else "Confere: os casos seguem a regra e pegam os cinco defeitos.")
    sys.exit(1 if falhas else 0)
