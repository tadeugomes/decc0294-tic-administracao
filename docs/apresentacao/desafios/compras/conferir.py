"""Confere o comparativo.csv do desafio contra as três propostas da mesma pasta."""
import csv
import re
import sys
import unicodedata
from pathlib import Path

PASTA = Path(__file__).resolve().parent
COLUNAS = ["fornecedor", "total_declarado", "total_calculado", "situacao"]


def numero(texto):
    t = re.sub(r"[^\d,.]", "", str(texto))
    if "," in t:
        t = t.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"\d{1,3}(\.\d{3})+", t):
        t = t.replace(".", "")
    try:
        return round(float(t), 2)
    except ValueError:
        return None


def chave(nome):
    sem = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode()
    return sem.strip().lower().split()[0] if sem.strip() else ""


def esperado():
    dados = {}
    for arquivo in sorted(PASTA.glob("proposta-*.txt")):
        texto = arquivo.read_text(encoding="utf-8")
        nome = re.search(r"Fornecedor: (.+?) \(", texto).group(1)
        soma = sum(int(q) * numero(p) for q, p in re.findall(r"^(\d+) \| .+? \| ([\d.,]+)$", texto, re.M))
        soma += numero(re.search(r"Frete \(R\$\): ([\d.,]+)", texto).group(1))
        declarado = numero(re.search(r"Total declarado \(R\$\): ([\d.,]+)", texto).group(1))
        dados[chave(nome)] = (nome, declarado, round(soma, 2))
    return dados


def main():
    caminho = PASTA / "comparativo.csv"
    if not caminho.exists():
        return ["Falta o arquivo comparativo.csv nesta pasta."]
    conteudo = caminho.read_text(encoding="utf-8-sig")
    if not conteudo.strip():
        return ["O comparativo.csv está vazio."]
    separador = ";" if ";" in conteudo.splitlines()[0] else ","
    linhas = list(csv.DictReader(conteudo.splitlines(), delimiter=separador))
    faltam = [c for c in COLUNAS if not linhas or c not in linhas[0]]
    if faltam:
        return [f"Faltam colunas: {', '.join(faltam)}."]
    falhas, vistos = [], set()
    certo = esperado()
    for linha in linhas:
        k = chave(linha["fornecedor"] or "")
        if k not in certo:
            falhas.append(f"Fornecedor não reconhecido: {linha['fornecedor']!r}.")
            continue
        vistos.add(k)
        nome, declarado, calculado = certo[k]
        if numero(linha["total_declarado"]) != declarado:
            falhas.append(f"{nome}: total declarado diferente do que está na proposta.")
        if numero(linha["total_calculado"]) != calculado:
            falhas.append(f"{nome}: a soma dos itens com o frete não confere.")
        divergente = "diverg" in (linha["situacao"] or "").lower()
        if divergente != (declarado != calculado):
            falhas.append(f"{nome}: a coluna situacao deve dizer 'divergente' ou 'confere' conforme os dois totais.")
    falhas += [f"Falta a linha de {certo[k][0]}." for k in certo if k not in vistos]
    return falhas


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    falhas = main()
    print("\n".join(falhas) if falhas else "Confere: as três propostas estão certas no comparativo.")
    sys.exit(1 if falhas else 0)
