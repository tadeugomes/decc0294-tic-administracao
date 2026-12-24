"""Confere codificacao.csv e resposta.csv do desafio contra a amostra sorteada da mesma pasta."""
import csv
import sys
import unicodedata
from collections import Counter
from pathlib import Path

PASTA = Path(__file__).resolve().parent
CATEGORIAS = ["entrega", "cobranca", "produto", "atendimento"]


def ler(caminho):
    conteudo = caminho.read_text(encoding="utf-8-sig")
    if not conteudo.strip():
        return []
    separador = ";" if ";" in conteudo.splitlines()[0] else ","
    return list(csv.DictReader(conteudo.splitlines(), delimiter=separador))


def chave(texto):
    sem = unicodedata.normalize("NFKD", texto or "").encode("ascii", "ignore").decode()
    return sem.strip().lower()


def numero(texto):
    try:
        return float(str(texto).replace("%", "").strip().replace(",", "."))
    except ValueError:
        return None


def medir(pares):
    n = len(pares)
    po = sum(1 for a, b in pares if a == b) / n
    ca, cb = Counter(a for a, _ in pares), Counter(b for _, b in pares)
    pe = sum(ca[c] * cb[c] for c in CATEGORIAS) / n ** 2
    return 100 * po, (po - pe) / (1 - pe) if pe < 1 else 1.0


def main():
    for nome in ("codificacao.csv", "resposta.csv"):
        if not (PASTA / nome).exists():
            return [f"Falta o arquivo {nome} nesta pasta."]
    linhas, resposta = ler(PASTA / "codificacao.csv"), ler(PASTA / "resposta.csv")
    if not linhas or any(c not in linhas[0] for c in ("id", "pessoa", "maquina")):
        return ["O codificacao.csv precisa das colunas id, pessoa e maquina."]
    sorteados = {l["id"] for l in ler(PASTA / "amostra.csv")}
    ids = [l["id"].strip() for l in linhas]
    if len(ids) != len(set(ids)) or set(ids) != sorteados:
        return [f"O codificacao.csv deve ter exatamente os {len(sorteados)} ids da amostra sorteada, uma vez cada."]
    falhas = []
    for coluna in ("pessoa", "maquina"):
        ruins = [l["id"] for l in linhas if chave(l[coluna]) not in CATEGORIAS]
        if ruins:
            falhas.append(f"Coluna {coluna}: categoria vazia ou fora do livro em {', '.join(ruins[:5])}.")
    if falhas:
        return falhas
    concordancia, kappa = medir([(chave(l["pessoa"]), chave(l["maquina"])) for l in linhas])
    if len(resposta) != 1 or any(c not in resposta[0] for c in ("concordancia", "kappa")):
        return ["O resposta.csv precisa de uma linha com as colunas concordancia e kappa."]
    lida_c, lida_k = numero(resposta[0]["concordancia"]), numero(resposta[0]["kappa"])
    if lida_c is None or abs(lida_c - concordancia) > 0.5:
        falhas.append("A concordância não confere com a codificacao.csv.")
    if lida_k is None or abs(lida_k - kappa) > 0.01:
        falhas.append("O kappa não confere com a codificacao.csv.")
    if concordancia == 100:
        print("Aviso: concordância de 100%. Confirme que a máquina não leu a sua coluna.")
    return falhas


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    falhas = main()
    print("\n".join(falhas) if falhas else "Confere: a amostra está completa e as duas medidas batem.")
    sys.exit(1 if falhas else 0)
