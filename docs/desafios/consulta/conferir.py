"""Confere o resultado.csv do desafio contra os pedidos e o cadastro da mesma pasta."""
import csv
import re
import sys
import unicodedata
from pathlib import Path

PASTA = Path(__file__).resolve().parent
COLUNAS = ["regiao", "pedidos", "total"]


def ler(caminho):
    conteudo = caminho.read_text(encoding="utf-8-sig")
    if not conteudo.strip():
        return []
    separador = ";" if ";" in conteudo.splitlines()[0] else ","
    return list(csv.DictReader(conteudo.splitlines(), delimiter=separador))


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
    sem = unicodedata.normalize("NFKD", nome or "").encode("ascii", "ignore").decode()
    sem = re.sub(r"[_\s]+", " ", sem).strip().lower()
    return "sem cadastro" if sem in ("", "sem cadastro", "sem regiao", "null", "none", "nao informado") else sem


def esperado():
    regiao = {c["id_cliente"]: c["regiao"] for c in ler(PASTA / "clientes.csv")}
    certo = {}
    for p in ler(PASTA / "pedidos.csv"):
        nome = regiao.get(p["id_cliente"], "sem cadastro")
        item = certo.setdefault(chave(nome), [nome, 0, 0.0])
        item[1] += 1
        item[2] += float(p["valor"])
    return certo


def main():
    caminho = PASTA / "resultado.csv"
    if not caminho.exists():
        return ["Falta o arquivo resultado.csv nesta pasta."]
    linhas = ler(caminho)
    if not linhas:
        return ["O resultado.csv está vazio."]
    faltam = [c for c in COLUNAS if c not in linhas[0]]
    if faltam:
        return [f"Faltam colunas: {', '.join(faltam)}."]
    certo, falhas, vistos = esperado(), [], set()
    total_certo = sum(v[1] for v in certo.values())
    total_lido = sum(numero(l["pedidos"]) or 0 for l in linhas)
    if total_lido > total_certo:
        falhas.append(f"O resultado tem {total_lido:.0f} pedidos e a planilha tem {total_certo}: há linhas repetidas pela junção.")
    elif total_lido < total_certo:
        falhas.append(f"O resultado tem {total_lido:.0f} pedidos e a planilha tem {total_certo}: há pedidos perdidos.")
    for linha in linhas:
        k = chave(linha["regiao"])
        if k not in certo or k in vistos:
            falhas.append(f"Região não reconhecida ou repetida: {linha['regiao']!r}.")
            continue
        vistos.add(k)
        nome, n, total = certo[k]
        if numero(linha["pedidos"]) != n:
            falhas.append(f"{nome}: o número de pedidos não confere.")
        if numero(linha["total"]) != round(total, 2):
            falhas.append(f"{nome}: o total não confere.")
    falhas += [f"Falta a linha '{certo[k][0]}'." for k in certo if k not in vistos]
    return falhas


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    falhas = main()
    print("\n".join(falhas) if falhas else "Confere: pedidos e totais por região batem com a planilha.")
    sys.exit(1 if falhas else 0)
