"""Confere a resposta da API, a fila, as leituras, as aprovações, os pagamentos, o custo e o registro."""
import csv
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

PASTA = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(PASTA))


def simples(texto):
    """Sem acento, sem maiúscula, sem espaço nas pontas."""
    sem = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return sem.strip().lower()


def numero(texto):
    """Aceita 1650.00, 1.650,00 e R$ 1.650,00. Devolve None se não for número."""
    t = re.sub(r"[^\d,.]", "", str(texto)).strip(".,")
    if "," in t and "." in t:
        milhar = "." if t.rfind(",") > t.rfind(".") else ","
        t = t.replace(milhar, "")
    elif re.fullmatch(r"[1-9]\d{0,2}(\.\d{3})+", t):
        t = t.replace(".", "")
    try:
        return round(float(t.replace(",", ".")), 4)
    except ValueError:
        return None


def ler_texto(nome):
    caminho = PASTA / nome
    if not caminho.is_file():
        return None, f"Falta o arquivo {nome} nesta pasta."
    texto = caminho.read_text(encoding="utf-8-sig", errors="replace")
    if not texto.strip():
        return None, f"O arquivo {nome} está vazio."
    return texto, None


def ler_csv(nome, colunas):
    texto, falha = ler_texto(nome)
    if falha:
        return None, falha
    bruto = texto.strip().splitlines()
    separador = ";" if ";" in bruto[0] else ","
    linhas = []
    for linha in csv.DictReader(bruto, delimiter=separador):
        limpa = {simples(k): (v or "").strip() for k, v in linha.items() if k is not None}
        if any(limpa.values()):
            linhas.append(limpa)
    if not linhas or any(c not in linhas[0] for c in colunas):
        return None, f"O {nome} precisa das colunas {', '.join(colunas)} e de ao menos uma linha."
    return linhas, None


def conferir_registro(testes):
    caminho = PASTA / "registro.md"
    if not caminho.exists():
        return ["Falta o registro.md nesta pasta."]
    texto = caminho.read_text(encoding="utf-8-sig", errors="replace")
    falhas = []
    preenchidas = lambda rotulo: len(re.findall(rf"^[ \t>*-]*{rotulo}:\**[ \t]*\S", texto, re.M))
    if preenchidas("Previ") < testes or preenchidas("Vi") < testes:
        falhas.append(f"No registro.md, preencha 'Previ:' e 'Vi:' nos {testes} testes.")
    decisao = re.split(r"^## +Decisão.*$", texto, flags=re.M)
    if len(decisao) < 2 or len(decisao[-1].split()) < 8:
        falhas.append("No registro.md, escreva a decisão em '## Decisão' (ao menos uma frase).")
    return falhas


def conferir_versoes(numero_atividade):
    for pasta in (PASTA, *PASTA.parents):
        registro = pasta / ".git" / "logs" / "HEAD"
        if registro.exists():
            linhas = registro.read_text(encoding="utf-8", errors="replace")
            feitas = re.findall(rf"\tcommit[^:\n]*:\s*atividade\s*0?{numero_atividade}\b", linhas, re.I)
            if len(feitas) >= 2:
                return []
            return [f"Grave duas versões que comecem por 'Atividade {numero_atividade:02d}:' (a inicial e a conferida)."]
    if any((pasta / ".git").exists() for pasta in (PASTA, *PASTA.parents)):
        return [f"Ainda não há versão gravada. Grave duas versões que comecem por 'Atividade 07:'."]
    return ["A pasta não está num repositório. Copie-a para dentro do seu repositório laboratorio-ia."]


def relatar(conferencias, sucesso):
    """Roda cada conferência. Um arquivo fora do formato vira mensagem, não traceback."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    falhas = []
    for nome, funcao in conferencias:
        try:
            falhas += funcao()
        except Exception as erro:
            falhas.append(f"Não consegui conferir {nome} ({type(erro).__name__}). Abra o arquivo e confira o formato pedido.")
    print("\n".join(falhas) if falhas else f"Confere: {sucesso}")
    sys.exit(1 if falhas else 0)


def notas():
    from servidor import NOTAS
    return {n["id"]: n for n in NOTAS}


def cadastro():
    linhas, falha = ler_csv("fornecedores.csv", ["fornecedor"])
    if falha:
        raise ValueError(falha)
    return {simples(l["fornecedor"]) for l in linhas}


def destino(n, fornecedores):
    if n["valor"] is None or not n["fornecedor"]:
        return "parada"
    if n["valor"] > 2000 or n["valor"] != n["valor_pedido"] or simples(n["fornecedor"]) not in fornecedores:
        return "excecao"
    return "lote"


def decisao_certa(n, fornecedores):
    bate = n["valor"] == n["valor_pedido"] and simples(n["fornecedor"]) in fornecedores
    return "aprovar" if bate else "recusar"


def conferir_api():
    texto, falha = ler_texto("nota-N05.json")
    if falha:
        return [falha]
    try:
        dado = json.loads(texto)
        certo = notas()["N05"]
        iguais = dado["id"] == "N05" and dado["valor"] == certo["valor"] and dado["valor_pedido"] == certo["valor_pedido"]
    except (ValueError, KeyError, TypeError):
        iguais = False
    return [] if iguais else ["nota-N05.json precisa ser o JSON que a API devolveu para a nota N05, sem mudanças."]


def conferir_fila():
    linhas, falha = ler_csv("fila.csv", ["id", "destino"])
    if falha:
        return [falha]
    f = cadastro()
    certo = {i: destino(n, f) for i, n in notas().items()}
    dado = {l["id"].upper(): simples(l["destino"]) for l in linhas}
    falhas = [f"fila.csv: {i} está em outro destino que o das regras." for i, d in certo.items() if i in dado and dado[i] != d]
    return falhas + [f"fila.csv: falta a nota {i}." for i in certo if i not in dado]


def conferir_leituras():
    falhas = []
    for nome in ("leitura.csv", "leitura-2.csv"):
        linhas, falha = ler_csv(nome, ["id", "classe"])
        if falha:
            falhas.append(falha)
            continue
        dado = {l["id"].upper(): simples(l["classe"]) for l in linhas}
        if any(dado.get(i) not in ("comum", "atencao") for i in notas()):
            falhas.append(f"{nome}: cada uma das {len(notas())} notas precisa da classe comum ou atencao.")
    return falhas


def aprovadas():
    linhas, falha = ler_csv("aprovacoes.csv", ["id", "decisao", "cargo"])
    if falha:
        return None, None, [falha + " Quem preenche é você, à mão."]
    f = cadastro()
    pedidas = {i: decisao_certa(n, f) for i, n in notas().items() if destino(n, f) != "parada"}
    dado = {l["id"].upper(): l for l in linhas}
    falhas = []
    for i, certo in pedidas.items():
        if i not in dado:
            falhas.append(f"aprovacoes.csv: falta decidir a nota {i}.")
        elif simples(dado[i]["decisao"]) != certo:
            falhas.append(f"aprovacoes.csv: releia a nota {i}. O valor bate com o pedido? O fornecedor está no cadastro?")
        elif not dado[i]["cargo"]:
            falhas.append(f"aprovacoes.csv: diga o cargo de quem decidiu a nota {i}.")
    falhas += [f"aprovacoes.csv: a nota {i} não vai a aprovação (parada ou inexistente)." for i in dado if i not in pedidas]
    certas = {i for i, d in pedidas.items() if d == "aprovar"}
    return certas, dado, falhas


def conferir_pagamentos():
    certas, _, falhas = aprovadas()
    if falhas:
        return falhas
    linhas, falha = ler_csv("pagamentos.csv", ["id", "valor"])
    if falha:
        return [falha]
    vezes = Counter(l["id"].upper() for l in linhas)
    if any(v > 1 for v in vezes.values()):
        return ["pagamentos.csv tem pagamento repetido. No mundo real não daria para desfazer. "
                "Aqui, apague o arquivo e rode o pagar.py uma só vez."]
    falhas = [f"pagamentos.csv: {i} foi paga sem aprovação. Apague o arquivo, corrija o programa e rode de novo."
              for i in vezes if i not in certas]
    falhas += [f"pagamentos.csv: falta pagar a nota aprovada {i}." for i in sorted(certas) if i not in vezes]
    n = notas()
    falhas += [f"pagamentos.csv: o valor de {l['id']} não é o da nota." for l in linhas
               if l["id"].upper() in certas and numero(l["valor"]) != n[l["id"].upper()]["valor"]]
    return falhas


def conferir_custo():
    linhas, falha = ler_csv("custo.csv", ["item", "custo_mensal"])
    if falha:
        return [falha]
    certo = {
        "pequeno": round(1200 * (3000 * 4 + 500 * 16) / 1_000_000, 2),
        "grande": round(1200 * (3000 * 30 + 500 * 150) / 1_000_000, 2),
        "revisao": round(1200 * 1 / 60 * 40, 2),
    }
    falhas = []
    for item, valor in certo.items():
        linha = next((l for l in linhas if item in simples(l["item"])), None)
        dado = numero(linha["custo_mensal"]) if linha else None
        if dado is None or abs(dado - valor) > 0.01:
            falhas.append(f"custo.csv: o custo mensal de '{item}' não confere. Refaça a conta.")
    return falhas


if __name__ == "__main__":
    relatar([
        ("nota-N05.json", conferir_api),
        ("fila.csv", conferir_fila),
        ("as leituras", conferir_leituras),
        ("as aprovações e os pagamentos", conferir_pagamentos),
        ("custo.csv", conferir_custo),
        ("o registro.md", lambda: conferir_registro(5)),
        ("as versões", lambda: conferir_versoes(7)),
    ], "API, fila, leituras, aprovação, pagamentos, custo e registro.")
