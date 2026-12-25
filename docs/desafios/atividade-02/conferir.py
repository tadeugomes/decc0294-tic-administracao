"""Confere a Atividade 02: horas, destinos pelas regras, exposição, prazo, registro e versões."""
import csv
import hashlib
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

PASTA = Path(__file__).resolve().parent
ORIGINAIS = {
    "tarefas.csv": "00b9c9a38ac03a8bcd86ee1837ec2a165d2e96507a8371e2e58eea5c6e3b2e68",
    "premissas.csv": "b0ef0aa7e4d7961a93255786eb4900c86a3902f5214f7cfb8ceaed2ee861813a",
    "ferias.csv": "c8ee27c56c3daaa270c1dd9eae41d67cb88ab7fbc7eb360bbecf5db9bb1fe098",
}


def ler(nome):
    caminho = PASTA / nome
    return caminho.read_text(encoding="utf-8-sig", errors="replace") if caminho.is_file() else None


def simples(texto):
    sem = unicodedata.normalize("NFKD", str(texto or "")).encode("ascii", "ignore").decode()
    return " ".join(sem.lower().split())


def numero(texto):
    t = re.sub(r"[^\d,.\-]", "", str(texto or ""))
    if "," in t and t.rfind(",") > t.rfind("."):
        t = t.replace(".", "").replace(",", ".")
    elif "," in t:
        t = t.replace(",", "")
    elif re.fullmatch(r"\d{1,3}(\.\d{3})+", t):
        t = t.replace(".", "")
    try:
        return round(float(t), 2)
    except ValueError:
        return None


def tabela(nome):
    """Linhas do CSV como dicionários, com os nomes de coluna simplificados."""
    conteudo = ler(nome)
    if conteudo is None or not conteudo.strip():
        return None
    linhas = [l for l in conteudo.splitlines() if l.strip()]
    separador = ";" if ";" in linhas[0] else ","
    matriz = list(csv.reader(linhas, delimiter=separador))
    colunas = [simples(c) for c in matriz[0]]
    return [dict(zip(colunas, (v.strip() for v in linha))) for linha in matriz[1:]]


def conferir_intactos():
    falhas = []
    for nome, certo in ORIGINAIS.items():
        texto = ler(nome)
        linhas = [l.strip() for l in (texto or "").splitlines() if l.strip()]
        if hashlib.sha256("\n".join(linhas).encode()).hexdigest() != certo:
            falhas.append(f"{nome} está faltando ou foi alterado. No GitHub Desktop, descarte a mudança nesse arquivo.")
    return falhas


def originais(nome):
    """Linhas de um CSV de entrada, já conferido como intacto."""
    return tabela(nome) or []


def saida(nome, colunas, teste):
    """Lê um arquivo produzido na atividade e devolve (linhas por chave, falhas)."""
    linhas = tabela(nome)
    if linhas is None:
        return None, [f"Falta o {nome}, ou ele está vazio (Teste {teste})."]
    pedidas = colunas.split(";")
    if linhas and "tarefa" in linhas[0] and "id" not in linhas[0]:
        for l in linhas:
            l["id"] = l["tarefa"]
    if not linhas or not set(pedidas) <= set(linhas[0]):
        return None, [f"O {nome} precisa das colunas {colunas} (Teste {teste})."]
    return {simples(l[pedidas[0]]): l for l in linhas}, []


def destino_certo(t):
    sim = lambda coluna: simples(t[coluna]) == "sim"
    if sim("erro_caro"):
        return "apoiar" if sim("ha_dado") else "manter"
    if sim("repete") and sim("tem_regra") and sim("ha_dado"):
        return "automatizar"
    return "apoiar" if sim("ha_dado") else "manter"


def conferir_horas(tarefas):
    linhas, falhas = saida("horas.csv", "id;horas;percentual", 1)
    if falhas:
        return falhas
    total = sum(numero(t["horas_semana"]) for t in tarefas)
    for t in tarefas:
        linha = linhas.get(simples(t["id"]))
        h = numero(t["horas_semana"])
        parte = numero(linha.get("percentual")) if linha else None
        if not linha or numero(linha.get("horas")) != h or parte is None or abs(parte - 100 * h / total) > 0.6:
            falhas.append(f"horas.csv: a linha de {t['id']} falta ou não confere (horas e percentual da semana).")
    linha = linhas.get("total")
    if not linha or numero(linha.get("horas")) != total:
        falhas.append("horas.csv: falta a linha TOTAL com a soma das horas.")
    return falhas


def conferir_destinos(tarefas):
    linhas, falhas = saida("destinos.csv", "id;destino", 2)
    if falhas:
        return falhas
    for t in tarefas:
        linha = linhas.get(simples(t["id"]))
        if not linha or simples(linha.get("destino")) != destino_certo(t):
            falhas.append(f"destinos.csv: {t['id']} não segue as regras de regras.txt. Aplique na ordem, "
                          "e anote no registro se discordar da regra.")
    return falhas


def conferir_exposicao(tarefas):
    linhas, falhas = saida("exposicao.csv", "medida;horas", 3)
    if falhas:
        return falhas
    premissas = {simples(p["destino"]): p for p in originais("premissas.csv")}
    expostas = liberadas = dobrada = 0.0
    for t in tarefas:
        destino, h = destino_certo(t), numero(t["horas_semana"])
        sai, conf = numero(premissas[destino]["parte_que_sai"]), numero(premissas[destino]["conferencia"])
        if destino != "manter":
            expostas += h
        liberadas += h * (sai - conf)
        dobrada += h * (sai - 2 * conf)
    certo = {"expostas": expostas, "liberadas": liberadas, "liberadas_conferencia_dobrada": dobrada}
    for medida, valor in certo.items():
        linha = linhas.get(medida)
        obtido = numero(linha.get("horas")) if linha else None
        if obtido is None or abs(obtido - valor) > 0.05:
            falhas.append(f"exposicao.csv: a linha {medida} falta ou não confere.")
    return falhas


def conferir_ferias():
    linhas, falhas = saida("ferias_situacao.csv", "pedido;situacao", 4)
    if falhas:
        return falhas
    for p in originais("ferias.csv"):
        if not p["pedido_em"]:
            certo = "sem data"
        else:
            dias = (date.fromisoformat(p["inicio_ferias"]) - date.fromisoformat(p["pedido_em"])).days
            certo = "no prazo" if dias >= 30 else "fora do prazo"
        linha = linhas.get(simples(p["pedido"]))
        if not linha or simples(linha.get("situacao")) != certo:
            falhas.append(f"ferias_situacao.csv: {p['pedido']} não confere. Conte os dias e olhe se há data.")
    return falhas


def conferir_dados():
    falhas = conferir_intactos()
    if falhas:
        return falhas
    for programa, teste in (("horas.py", 1), ("destinos.py", 2), ("exposicao.py", 3), ("prazo.py", 4)):
        if ler(programa) is None:
            falhas.append(f"Falta o {programa} (Teste {teste}).")
    tarefas = originais("tarefas.csv")
    return falhas + conferir_horas(tarefas) + conferir_destinos(tarefas) + conferir_exposicao(tarefas) + conferir_ferias()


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
        return [f"Ainda não há versão gravada. Grave duas versões que comecem por 'Atividade 02:'."]
    return ["A pasta não está num repositório. Copie-a para dentro do seu repositório laboratorio-ia."]


def main():
    return (conferir_dados()
            + conferir_registro(5) + conferir_versoes(2))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        falhas = main()
    except (OSError, ValueError, IndexError, KeyError, TypeError, AttributeError, csv.Error) as erro:
        falhas = [f"Um arquivo da pasta está fora do formato pedido ({type(erro).__name__}). "
                  "Compare com a página da atividade ou descarte a mudança no GitHub Desktop."]
    print("\n".join(falhas) if falhas else "Confere: as contas e as regras batem, o registro está preenchido e as versões estão gravadas.")
    sys.exit(1 if falhas else 0)
