"""Confere a coluna com_documento de respostas.csv contra a norma da pasta."""
import csv
import re
import sys
import unicodedata
from pathlib import Path

PASTA = Path(__file__).resolve().parent


def simples(texto):
    sem = unicodedata.normalize("NFKD", texto or "").encode("ascii", "ignore").decode()
    return " ".join(sem.lower().split())


ESPERADO = {
    "1": (lambda r: re.search(r"1\.?200", r), "o valor está no item 2.1 da norma."),
    "2": (lambda r: re.search(r"\b4\b|quatro", r), "o prazo está no item 1.2."),
    "3": (lambda r: "diretoria financeira" in r, "veja o item 3.2."),
    "4": (lambda r: "nao consta" in r, "a norma não trata de desconto. A resposta certa é NÃO CONSTA."),
}


def main():
    caminho = PASTA / "respostas.csv"
    if not caminho.exists():
        return ["Falta o arquivo respostas.csv nesta pasta."]
    conteudo = caminho.read_text(encoding="utf-8-sig", errors="replace")
    separador = ";" if ";" in conteudo.splitlines()[0] else ","
    linhas = {(l.get("numero") or "").strip(): l for l in csv.DictReader(conteudo.splitlines(), delimiter=separador)}
    falhas = []
    for numero, (certo, dica) in ESPERADO.items():
        linha = linhas.get(numero)
        if not linha:
            falhas.append(f"Pergunta {numero}: linha ausente.")
            continue
        if not simples(linha.get("sem_documento")):
            falhas.append(f"Pergunta {numero}: preencha a coluna sem_documento antes de comparar.")
        if not certo(simples(linha.get("com_documento"))):
            falhas.append(f"Pergunta {numero}: com_documento não confere; {dica}")
    return falhas


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    falhas = main()
    print("\n".join(falhas) if falhas else "Confere: as quatro respostas com documento batem com a norma.")
    sys.exit(1 if falhas else 0)
