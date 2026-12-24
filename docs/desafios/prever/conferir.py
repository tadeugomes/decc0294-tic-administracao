"""Confere o resposta.csv do desafio contra as notas da mesma pasta."""
import csv
import sys
from pathlib import Path

PASTA = Path(__file__).resolve().parent
COLUNAS = ["limiar", "vp", "fp", "fn", "vn", "custo"]
CUSTO_FP, CUSTO_FN = 60, 150
CORTES = [i / 20 for i in range(1, 20)]


def ler(caminho):
    conteudo = caminho.read_text(encoding="utf-8-sig")
    if not conteudo.strip():
        return []
    separador = ";" if ";" in conteudo.splitlines()[0] else ","
    return list(csv.DictReader(conteudo.splitlines(), delimiter=separador))


def numero(texto):
    t = str(texto).replace("R$", "").strip()
    if "," in t:
        t = t.replace(".", "").replace(",", ".")
    try:
        return float(t)
    except ValueError:
        return None


def medir(pares, corte):
    vp = sum(1 for p, y in pares if p >= corte and y)
    fp = sum(1 for p, y in pares if p >= corte and not y)
    fn = sum(1 for p, y in pares if p < corte and y)
    vn = len(pares) - vp - fp - fn
    return {"vp": vp, "fp": fp, "fn": fn, "vn": vn, "custo": fp * CUSTO_FP + fn * CUSTO_FN}


def main():
    caminho = PASTA / "resposta.csv"
    if not caminho.exists():
        return ["Falta o arquivo resposta.csv nesta pasta."]
    linhas = ler(caminho)
    if len(linhas) != 1:
        return ["O resposta.csv deve ter uma única linha: a do corte escolhido."]
    linha = linhas[0]
    faltam = [c for c in COLUNAS if c not in linha]
    if faltam:
        return [f"Faltam colunas: {', '.join(faltam)}."]
    pares = [(float(l["nota"]), int(l["cancelou"])) for l in ler(PASTA / "notas.csv")]
    corte = numero(linha["limiar"])
    if corte is None or not any(abs(corte - c) < 1e-9 for c in CORTES):
        return ["O limiar deve ser um dos cortes de 0,05 a 0,95, de 0,05 em 0,05."]
    certo = medir(pares, corte)
    falhas = [f"A coluna {k} não confere para o corte {linha['limiar']}." for k, v in certo.items() if numero(linha[k]) != v]
    if not falhas and certo["custo"] > min(medir(pares, c)["custo"] for c in CORTES):
        falhas.append("As contas estão certas, mas existe um corte com custo menor.")
    return falhas


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    falhas = main()
    print("\n".join(falhas) if falhas else "Confere: o corte escolhido é o de menor custo e as contas batem.")
    sys.exit(1 if falhas else 0)
