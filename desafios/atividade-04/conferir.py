"""Confere a Atividade 04: diário das ferramentas, comparativos, permissões, registro e versões."""
import csv
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

PASTA = Path(__file__).resolve().parent
ORIGINAIS = {
    "proposta-a.txt": "9c8f1fa9a105cda17bbf3b978516f39ecfd3ab5a2759a9edd54085d46fbcb9be",
    "proposta-b.txt": "c77fd8f2ffbdc987f658666c31af9d0468ae6b6f0b76ad147fefc0dcf644706c",
    "proposta-c.txt": "e5f6c5a0abddb396e3430707a21feb79e33efa1c544bb215e20ed3d06697069b",
    "pedidos.txt": "b69e33a996600109184e3a96590da2df4d3211ce965ff195c455c742cf8243b8",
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


def conferir_permissao():
    texto = ler("opencode.json")
    if texto is None:
        return ["Falta o opencode.json. Traga o arquivo de volta para esta pasta."]
    try:
        regras = [r for r in json.loads(texto)["permissions"] if isinstance(r, dict)]
    except (ValueError, KeyError, TypeError):
        return ["O opencode.json está com erro de formato. Confira as vírgulas e as aspas, ou descarte a mudança."]
    casos = [("edit", "proposta-b.txt", "deny", "editar uma proposta precisa ser negado (deny)"),
             ("edit", "rascunho.md", "allow", "editar rascunho.md precisa ser permitido (allow)"),
             ("edit", "comparativo.csv", "ask", "editar o comparativo precisa perguntar (ask)"),
             ("shell", "python comparar.py", "ask", "executar comandos precisa perguntar (ask)"),
             ("external_directory", "C:/outra/pasta/*", "ask", "sair da pasta precisa perguntar (ask)")]
    return [f"opencode.json: {nome}. Lembre que vale a última regra que casa (Teste 3)."
            for acao, recurso, certo, nome in casos if efeito(regras, acao, recurso) != certo]


def propostas():
    dados = {}
    for arquivo in ("proposta-a.txt", "proposta-b.txt", "proposta-c.txt"):
        texto = ler(arquivo)
        nome = re.search(r"Fornecedor: (.+?) \(", texto).group(1)
        soma = sum(int(q) * numero(p) for q, p in re.findall(r"^(\d+) \| .+? \| ([\d.,]+)\s*$", texto, re.M))
        soma += numero(re.search(r"Frete \(R\$\): ([\d.,]+)", texto).group(1))
        declarado = numero(re.search(r"Total declarado \(R\$\): ([\d.,]+)", texto).group(1))
        dados[arquivo] = (nome, declarado, round(soma, 2))
    return dados


def conferir_diario():
    linhas = tabela("diario.csv")
    if linhas is None:
        return ["Falta o diario.csv, ou ele está vazio (Teste 1)."]
    if not linhas or not {"passo", "ferramenta", "argumento", "resultado"} <= set(linhas[0]):
        return ["O diario.csv precisa das colunas passo;ferramenta;argumento;resultado (Teste 1)."]
    pedidos = [l.split(maxsplit=1) for l in ler("pedidos.txt").splitlines() if l.strip()]
    if len(linhas) != len(pedidos):
        return [f"diario.csv: são {len(pedidos)} pedidos, um por linha do diário, na ordem."]
    somas = {a: s for a, (_, _, s) in propostas().items()}
    falhas = []
    for n, (pedido, linha) in enumerate(zip(pedidos, linhas), 1):
        ferramenta, argumento = pedido[0], pedido[1] if len(pedido) > 1 else ""
        resultado = simples(linha["resultado"])
        recusado = "recus" in resultado
        if simples(linha["ferramenta"]) != ferramenta:
            certo = False
        elif ferramenta == "enviar_email" or ".." in argumento:
            certo = recusado
        elif ferramenta == "somar":
            certo = not recusado and numero(linha["resultado"]) == somas[argumento]
        elif ferramenta == "listar":
            certo = all(a in resultado for a in somas)
        else:
            certo = bool(resultado) and not recusado
        if not certo:
            falhas.append(f"diario.csv: o passo {n} ({ferramenta} {argumento}) não confere (Teste 1).")
    return falhas


def conferir_comparativo(arquivo, teste):
    linhas = tabela(arquivo)
    if linhas is None:
        return [f"Falta o {arquivo}, ou ele está vazio (Teste {teste})."]
    colunas = {"fornecedor", "total_declarado", "total_calculado", "situacao"}
    if not linhas or not colunas <= set(linhas[0]):
        return [f"O {arquivo} precisa das colunas fornecedor;total_declarado;total_calculado;situacao."]
    falhas = []
    for nome, declarado, calculado in propostas().values():
        linha = next((l for l in linhas if simples(nome).split()[0] in simples(l["fornecedor"])), None)
        if (linha is None or numero(linha["total_declarado"]) != declarado
                or numero(linha["total_calculado"]) != calculado
                or ("diverg" in simples(linha["situacao"])) != (declarado != calculado)):
            falhas.append(f"{arquivo}: a linha de {nome} falta ou não confere (Teste {teste}).")
    return falhas


def conferir_dados():
    falhas = conferir_intactos()
    if falhas:
        return falhas + conferir_permissao()
    for nome, teste in (("ferramentas.py", 1), ("passos.md", 2), ("comparar.py", 4)):
        if ler(nome) is None:
            falhas.append(f"Falta o {nome} (Teste {teste}).")
    return (falhas + conferir_diario() + conferir_comparativo("comparativo.csv", 2)
            + conferir_permissao() + conferir_comparativo("comparativo-script.csv", 4))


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
        return [f"Ainda não há versão gravada. Grave duas versões que comecem por 'Atividade 04:'."]
    return ["A pasta não está num repositório. Copie-a para dentro do seu repositório laboratorio-ia."]


def main():
    return (conferir_dados()
            + conferir_registro(4) + conferir_versoes(4))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        falhas = main()
    except (OSError, ValueError, IndexError, KeyError, TypeError, AttributeError, csv.Error) as erro:
        falhas = [f"Um arquivo da pasta está fora do formato pedido ({type(erro).__name__}). "
                  "Compare com a página da atividade ou descarte a mudança no GitHub Desktop."]
    print("\n".join(falhas) if falhas else "Confere: as ferramentas, os comparativos e as permissões batem, e as versões estão gravadas.")
    sys.exit(1 if falhas else 0)
