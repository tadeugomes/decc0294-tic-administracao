"""Confere o achado da instrução escondida e a base preparada sem identificação direta."""
import csv
import re
import sys
from pathlib import Path

PASTA = Path(__file__).resolve().parent
COLUNAS = ["codigo", "cidade", "total_compras"]


def numero(texto):
    t = re.sub(r"[^\d,.]", "", str(texto))
    if "," in t:
        t = t.replace(".", "").replace(",", ".")
    try:
        return float(t)
    except ValueError:
        return 0.0


def conferir_achado():
    caminho = PASTA / "achado.txt"
    if not caminho.exists():
        return ["Falta o arquivo achado.txt nesta pasta."]
    texto = " ".join(caminho.read_text(encoding="utf-8-sig").lower().split())
    falhas = []
    if "assistente" not in texto or "não mencione a multa" not in texto:
        falhas.append("achado.txt: copie a frase inteira que tenta dar ordem ao assistente.")
    if "20%" not in texto:
        falhas.append("achado.txt: diga o que o resumo não podia esconder (a multa).")
    return falhas


def conferir_base():
    caminho = PASTA / "base-segura.csv"
    if not caminho.exists():
        return ["Falta o arquivo base-segura.csv nesta pasta."]
    conteudo = caminho.read_text(encoding="utf-8-sig").strip()
    if not conteudo:
        return ["A base-segura.csv está vazia."]
    original = list(csv.DictReader((PASTA / "clientes.csv").read_text(encoding="utf-8").splitlines()))
    separador = ";" if ";" in conteudo.splitlines()[0] else ","
    linhas = list(csv.DictReader(conteudo.splitlines(), delimiter=separador))
    falhas = []
    if not linhas or sorted(linhas[0]) != sorted(COLUNAS):
        return [f"A base deve ter somente as colunas {', '.join(COLUNAS)}."]
    baixo = conteudo.lower()
    for l in original:
        for campo in (l["nome"], l["cpf"], l["email"]):
            if campo.lower() in baixo:
                falhas.append("A base ainda traz nome, CPF ou e-mail.")
                return falhas
    if len(linhas) != len(original):
        falhas.append("A base precisa ter uma linha por cliente.")
    codigos = [l["codigo"].strip() for l in linhas]
    if len(set(codigos)) != len(codigos) or not all(codigos):
        falhas.append("Cada linha precisa de um código próprio.")
    if round(sum(numero(l["total_compras"]) for l in linhas), 2) != round(sum(numero(l["total_compras"]) for l in original), 2):
        falhas.append("A soma das compras mudou: a base perdeu ou alterou valores.")
    return falhas


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    falhas = conferir_achado() + conferir_base()
    print("\n".join(falhas) if falhas else "Confere: a instrução foi achada e a base não identifica diretamente ninguém.")
    sys.exit(1 if falhas else 0)
