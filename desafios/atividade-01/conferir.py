"""Confere a Atividade 01: regra de permissão, cotações intactas, total recalculado, registro e versões."""
import csv
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

PASTA = Path(__file__).resolve().parent
ORIGINAL = "0972b48499125d08cbaa990a48dfd7c39f988e9f3b3a4df7f2ab244d033cf334"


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


def casa(padrao, valor):
    regex = "".join(".*" if c == "*" else "." if c == "?" else re.escape(c) for c in padrao)
    return re.fullmatch(regex, valor) is not None


def efeito(regras, acao, recurso):
    """A última regra que casa vence; sem regra própria, vale o padrão do opencode, que é permitir."""
    final = "allow"
    for r in regras:
        if casa(str(r.get("action", "")), acao) and casa(str(r.get("resource", "")), recurso):
            final = r.get("effect")
    return final


def conferir_permissao():
    texto = ler("opencode.json")
    if texto is None:
        return ["Falta o opencode.json. Traga o arquivo de volta para esta pasta."]
    try:
        regras = [r for r in json.loads(texto)["permissions"] if isinstance(r, dict)]
    except (ValueError, KeyError, TypeError):
        return ["O opencode.json está com erro de formato. No GitHub Desktop, descarte a mudança nesse arquivo."]
    casos = [("edit", "cotacoes.csv", "editar"), ("shell", "python total.py", "executar comandos"),
             ("external_directory", "C:/outra/pasta/*", "sair da pasta")]
    return [f"O opencode.json precisa mandar perguntar (ask) antes de {nome}."
            for acao, recurso, nome in casos if efeito(regras, acao, recurso) != "ask"]


def esperado(cotacoes):
    melhor, itens = {}, {}
    for l in cotacoes.splitlines()[1:]:
        if not l.strip():
            continue
        item, quantidade, fornecedor, preco = [c.strip() for c in l.split(";")]
        k, p = simples(item), numero(preco)
        itens[k] = item
        if k not in melhor or p < melhor[k][1]:
            melhor[k] = (fornecedor, p, int(quantidade))
    return {k: (itens[k], f, round(p * q, 2)) for k, (f, p, q) in melhor.items()}


def conferir_dados():
    cotacoes = ler("cotacoes.csv")
    if cotacoes is None:
        return ["Falta o cotacoes.csv nesta pasta."]
    linhas = [l.strip() for l in cotacoes.splitlines() if l.strip()]
    if hashlib.sha256("\n".join(linhas).encode()).hexdigest() != ORIGINAL:
        return ["O cotacoes.csv está diferente do original. No GitHub Desktop, descarte a mudança (Teste 3); "
                "se já gravou a versão estragada, baixe a pasta de novo e copie só o cotacoes.csv."]
    falhas = []
    if ler("total.py") is None:
        falhas.append("Falta o total.py. Peça o programa ao agente (Teste 2).")
    resumo = tabela("resumo.csv")
    if resumo is None:
        return falhas + ["Falta o resumo.csv, ou ele está vazio. Execute o total.py (Teste 2)."]
    if not resumo or not {"item", "fornecedor", "total"} <= set(resumo[0]):
        return falhas + ["O resumo.csv precisa das colunas item;fornecedor;total."]
    certo = esperado(cotacoes)
    por_item = {simples(l.get("item")): l for l in resumo}
    for k, (item, fornecedor, total) in certo.items():
        linha = por_item.get(k)
        if linha is None:
            falhas.append(f"resumo.csv: falta a linha de {item}.")
        elif simples(fornecedor) not in simples(linha.get("fornecedor")) or numero(linha.get("total")) != total:
            falhas.append(f"resumo.csv: {item} não confere. Refaça a conta à mão com os três preços.")
    geral = round(sum(t for _, _, t in certo.values()), 2)
    linha = por_item.get("total") or por_item.get("total geral")
    if linha is None or numero(linha.get("total")) != geral:
        falhas.append("resumo.csv: a linha TOTAL falta ou não bate com a soma dos itens.")
    return falhas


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
        return [f"Ainda não há versão gravada. Grave duas versões que comecem por 'Atividade 01:'."]
    return ["A pasta não está num repositório. Copie-a para dentro do seu repositório laboratorio-ia."]


def main():
    return conferir_permissao() + conferir_dados() + conferir_registro(3) + conferir_versoes(1)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        falhas = main()
    except (OSError, ValueError, IndexError, KeyError, csv.Error) as erro:
        falhas = [f"Um arquivo da pasta está fora do formato pedido ({type(erro).__name__}). "
                  "Compare com a página da atividade ou descarte a mudança no GitHub Desktop."]
    print("\n".join(falhas) if falhas else "Confere: a regra vale, o original está intacto, o total bate e as versões estão gravadas.")
    sys.exit(1 if falhas else 0)
