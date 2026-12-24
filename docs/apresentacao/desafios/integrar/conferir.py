"""Confere a pasta do projeto: arquivos, critérios com prova, roteiro e dado pessoal aparente."""
import csv
import re
import sys
import unicodedata
from pathlib import Path

PASTA = Path(__file__).resolve().parent
ESPERADOS = ("LEIA-ME.md", "ficha.md", "produto.html", "teste.md", "devolutiva.md", "criterios.csv", "roteiro.md")
CPF = re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b")


def simples(texto):
    sem = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return " ".join(sem.lower().split())


def ler(caminho):
    return caminho.read_text(encoding="utf-8-sig", errors="replace")


def main():
    falhas = [f"Falta o arquivo {n}." for n in ESPERADOS if not (PASTA / n).exists()]

    if (PASTA / "criterios.csv").exists():
        linhas = list(csv.DictReader(ler(PASTA / "criterios.csv").splitlines(), delimiter=";"))
        if len(linhas) < 4:
            falhas.append(f"criterios.csv: escreva ao menos quatro critérios (há {len(linhas)}).")
        usados = set()
        for n, linha in enumerate(linhas, 2):
            criterio, nome, trecho = ((linha.get(k) or "").strip() for k in ("criterio", "arquivo", "trecho"))
            if linha.get(None) or len(criterio.split()) < 6:
                falhas.append(f"criterios.csv, linha {n}: três campos, e o critério com seis palavras ou mais.")
                continue
            alvo = (PASTA / nome).resolve()
            if not nome or nome == "criterios.csv" or not alvo.is_relative_to(PASTA) or not alvo.is_file():
                falhas.append(f"criterios.csv, linha {n}: o arquivo '{nome}' não serve de prova ou não existe.")
                continue
            if len(trecho) < 8 or simples(trecho) not in simples(ler(alvo)):
                falhas.append(f"criterios.csv, linha {n}: o trecho não foi encontrado em {nome}.")
                continue
            usados.add(nome)
        if linhas and len(usados) < 3:
            falhas.append("criterios.csv: as provas precisam vir de ao menos três arquivos diferentes.")

    if (PASTA / "roteiro.md").exists():
        blocos = re.split(r"^## .*$", ler(PASTA / "roteiro.md"), flags=re.M)[1:]
        for n in range(4):
            if n >= len(blocos) or len(blocos[n].split()) < 10:
                falhas.append(f"roteiro.md: o bloco {n + 1} precisa de ao menos dez palavras.")

    for arquivo in sorted(PASTA.rglob("*")):
        if arquivo.is_file() and arquivo.suffix.lower() in (".md", ".csv", ".txt", ".html") and ".git" not in arquivo.parts:
            if CPF.search(ler(arquivo)):
                falhas.append(f"{arquivo.relative_to(PASTA)}: há um número com formato de CPF. Retire ou troque por código.")
    return falhas


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    falhas = main()
    print("\n".join(falhas) if falhas else "Confere. Agora entregue a pasta a outra pessoa.")
    sys.exit(1 if falhas else 0)
