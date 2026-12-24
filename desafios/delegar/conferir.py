"""Confere o AGENTS.md, a habilidade de reposição e o pedido.csv do desafio."""
import csv
import math
import re
import sys
import unicodedata
from pathlib import Path

PASTA = Path(__file__).resolve().parent
COLUNAS = ["item", "embalagens", "unidades", "valor"]


def simples(texto):
    sem = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return sem.strip().lower()


def numero(texto):
    t = re.sub(r"[^\d,.]", "", str(texto))
    if "," in t:
        t = t.replace(".", "").replace(",", ".")
    try:
        return round(float(t), 2)
    except ValueError:
        return None


def esperado():
    regras = (PASTA / "regras-da-casa.txt").read_text(encoding="utf-8")
    saldos = {simples(l["item"]): int(l["saldo"])
              for l in csv.DictReader((PASTA / "estoque.csv").read_text(encoding="utf-8").splitlines())}
    certo = {}
    padrao = r"^(\w+):\s+mínimo (\d+)[^;]*;\s*(?:o fornecedor vende )?\w+ com (\d+);\s*R\$ ([\d.,]+)"
    for item, minimo, tamanho, preco in re.findall(padrao, regras, re.M):
        falta = int(minimo) - saldos[item]
        if falta > 0:
            n = math.ceil(falta / int(tamanho))
            certo[item] = (n, n * int(tamanho), round(n * numero(preco), 2))
    return certo


def conferir_arquivos():
    falhas = []
    agentes = PASTA / "AGENTS.md"
    if not agentes.exists():
        falhas.append("Falta o AGENTS.md nesta pasta.")
    elif len(re.findall(r"^\s*(?:[-*]|\d+\.)\s+\S", agentes.read_text(encoding="utf-8-sig"), re.M)) < 3:
        falhas.append("O AGENTS.md precisa de ao menos três regras, uma por item de lista.")
    habilidade = PASTA / ".opencode" / "skills" / "reposicao" / "SKILL.md"
    if not habilidade.exists():
        falhas.append("Falta o arquivo .opencode/skills/reposicao/SKILL.md.")
    else:
        texto = habilidade.read_text(encoding="utf-8-sig")
        cabecalho = re.match(r"---\s*\n(.*?)\n---\s*\n(.*)", texto, re.S)
        if not cabecalho:
            falhas.append("O SKILL.md precisa começar com o cabeçalho entre linhas ---.")
        else:
            if not re.search(r"^name:\s*reposicao\s*$", cabecalho.group(1), re.M):
                falhas.append("O cabeçalho do SKILL.md precisa de 'name: reposicao'.")
            if not re.search(r"^description:\s*\S.{20,}", cabecalho.group(1), re.M):
                falhas.append("A 'description' deve dizer o que a habilidade faz e quando usar.")
            if len(cabecalho.group(2).split()) < 20:
                falhas.append("O SKILL.md está sem os passos do procedimento.")
    return falhas


def conferir_pedido():
    caminho = PASTA / "pedido.csv"
    if not caminho.exists():
        return ["Falta o arquivo pedido.csv nesta pasta."]
    linhas_texto = caminho.read_text(encoding="utf-8-sig").strip().splitlines()
    if not linhas_texto:
        return ["O pedido.csv está vazio."]
    separador = ";" if ";" in linhas_texto[0] else ","
    linhas = list(csv.DictReader(linhas_texto, delimiter=separador))
    faltam = [c for c in COLUNAS if not linhas or c not in linhas[0]]
    if faltam:
        return [f"Faltam colunas no pedido.csv: {', '.join(faltam)}."]
    certo, falhas, vistos = esperado(), [], set()
    for linha in linhas:
        item = simples(linha["item"])
        if item not in certo:
            falhas.append(f"{linha['item']}: não precisa de reposição ou não existe no estoque.")
            continue
        vistos.add(item)
        n, unidades, valor = certo[item]
        if numero(linha["embalagens"]) != n:
            falhas.append(f"{item}: número de embalagens fechadas não confere.")
        if numero(linha["unidades"]) != unidades:
            falhas.append(f"{item}: quantidade de unidades não confere.")
        if numero(linha["valor"]) != valor:
            falhas.append(f"{item}: valor não confere.")
    falhas += [f"Falta o item {i} no pedido." for i in certo if i not in vistos]
    return falhas


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    falhas = conferir_arquivos() + conferir_pedido()
    print("\n".join(falhas) if falhas else "Confere: instruções, habilidade e pedido estão certos.")
    sys.exit(1 if falhas else 0)
