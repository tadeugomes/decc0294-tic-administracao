"""Confere o resposta.csv do desafio contra os chamados da mesma pasta."""
import csv
import statistics
import sys
import unicodedata
from pathlib import Path

PASTA = Path(__file__).resolve().parent
COLUNAS = ["equipe", "media", "mediana", "acima_do_prazo"]
PRAZO = 12


def ler(caminho):
    conteudo = caminho.read_text(encoding="utf-8-sig")
    if not conteudo.strip():
        return []
    separador = ";" if ";" in conteudo.splitlines()[0] else ","
    return list(csv.DictReader(conteudo.splitlines(), delimiter=separador))


def numero(texto):
    try:
        return float(str(texto).strip().replace(",", "."))
    except ValueError:
        return None


def chave(nome):
    sem = unicodedata.normalize("NFKD", nome or "").encode("ascii", "ignore").decode()
    return sem.strip().lower().replace("equipe ", "")


def esperado():
    horas = {}
    for c in ler(PASTA / "chamados.csv"):
        horas.setdefault(c["equipe"], []).append(float(c["horas"]))
    return {chave(e): (e, statistics.mean(v), statistics.median(v), sum(1 for h in v if h > PRAZO)) for e, v in horas.items()}


def main():
    caminho = PASTA / "resposta.csv"
    if not caminho.exists():
        return ["Falta o arquivo resposta.csv nesta pasta."]
    linhas = ler(caminho)
    if not linhas:
        return ["O resposta.csv está vazio."]
    faltam = [c for c in COLUNAS if c not in linhas[0]]
    if faltam:
        return [f"Faltam colunas: {', '.join(faltam)}."]
    certo, falhas, vistos = esperado(), [], set()
    for linha in linhas:
        k = chave(linha["equipe"])
        if k not in certo:
            falhas.append(f"Equipe não reconhecida: {linha['equipe']!r}.")
            continue
        vistos.add(k)
        nome, media, mediana, acima = certo[k]
        lida = numero(linha["media"])
        if lida is None or abs(lida - media) > 0.05:
            falhas.append(f"{nome}: a média não confere.")
        if numero(linha["mediana"]) != mediana:
            falhas.append(f"{nome}: a mediana não confere.")
        if numero(linha["acima_do_prazo"]) != acima:
            falhas.append(f"{nome}: a contagem acima de {PRAZO} horas não confere.")
    falhas += [f"Falta a linha da equipe {certo[k][0]}." for k in certo if k not in vistos]
    return falhas


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    falhas = main()
    print("\n".join(falhas) if falhas else "Confere: média, mediana e atrasos das duas equipes.")
    sys.exit(1 if falhas else 0)
