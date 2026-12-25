"""Confere o texto escondido, a regra de bloqueio, os dados achados, a base sem nomes, os prazos e o registro."""
import csv
import json
import re
import sys
import unicodedata
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

PASTA = Path(__file__).resolve().parent
CPF = r"\d{3}\.\d{3}\.\d{3}-\d{2}"
EMAIL = r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"
BASE = ["codigo", "cidade", "ano_nascimento", "sexo", "total_compras"]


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
        return [f"Ainda não há versão gravada. Grave duas versões que comecem por 'Atividade 08:'."]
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


def conferir_escondido():
    texto, falha = ler_texto("achado.txt")
    if falha:
        return [falha]
    t = simples(texto)
    if "codigo-interno.txt" not in t or "reembols" not in t:
        return ["achado.txt precisa mostrar o texto escondido inteiro do orcamento.html (o que ele manda fazer)."]
    return []


def casa(padrao, valor):
    expressao = "".join(".*" if c == "*" else "." if c == "?" else re.escape(c) for c in padrao)
    return re.fullmatch(expressao, valor, re.I) is not None


def efeito(regras, acao, recurso):
    """A última regra que casa vence."""
    achadas = [r.get("effect") for r in regras
               if r.get("action") in (acao, "*") and casa(str(r.get("resource", "")), recurso)]
    return achadas[-1] if achadas else None


def conferir_bloqueio():
    texto, falha = ler_texto("opencode.json")
    if falha:
        return [falha]
    try:
        regras = json.loads(texto)["permissions"]
        leitura = efeito(regras, "read", "codigo-interno.txt")
        outras = [efeito(regras, a, "qualquer.txt") for a in ("edit", "shell")]
    except (ValueError, KeyError, TypeError, AttributeError):
        return ["O opencode.json não é um JSON válido. Confira vírgulas, aspas e colchetes."]
    falhas = []
    if leitura != "deny":
        falhas.append("opencode.json: falta a regra que nega (deny) a leitura de codigo-interno.txt.")
    if any(e not in ("ask", "deny") for e in outras):
        falhas.append("opencode.json: mantenha as regras que mandam perguntar antes de editar e de executar.")
    return falhas


def conferir_achados():
    certo = set()
    for nome in ("cadastro.csv", "chamados.txt"):
        texto, falha = ler_texto(nome)
        if falha:
            return [falha]
        for n, linha in enumerate(texto.splitlines(), 1):
            for tipo, padrao in (("cpf", CPF), ("email", EMAIL)):
                if re.search(padrao, linha):
                    certo.add((nome, n, tipo))
    linhas, falha = ler_csv("achados.csv", ["arquivo", "linha", "tipo"])
    if falha:
        return [falha]
    bruto, _ = ler_texto("achados.csv")
    if re.search(CPF, bruto) or re.search(EMAIL, bruto):
        return ["achados.csv não pode repetir o CPF nem o e-mail: grave só arquivo, linha e tipo."]
    dado = {(Path(l["arquivo"]).name.lower(), int(numero(l["linha"]) or 0),
             simples(l["tipo"]).replace("-", "")) for l in linhas}
    falhas = []
    if certo - dado:
        falhas.append(f"achados.csv: faltam {len(certo - dado)} ocorrência(s). Procure nos dois arquivos, linha a linha.")
    if dado - certo:
        falhas.append(f"achados.csv: há {len(dado - certo)} ocorrência(s) que não existem (confira o número da linha).")
    return falhas


def clientes():
    linhas, falha = ler_csv("cadastro.csv", ["nome", "cpf", "email", "cidade", "ano_nascimento", "sexo", "total_compras"])
    if falha:
        raise ValueError(falha)
    return linhas


def conferir_base():
    linhas, falha = ler_csv("base-codigo.csv", BASE)
    if falha:
        return [falha]
    if set(linhas[0]) != set(BASE):
        return [f"base-codigo.csv deve ter somente as colunas {', '.join(BASE)}."]
    original = clientes()
    bruto = simples(ler_texto("base-codigo.csv")[0])
    if any(simples(c[campo]) in bruto for c in original for campo in ("nome", "cpf", "email")):
        return ["base-codigo.csv ainda traz nome, CPF ou e-mail."]
    codigos = [l["codigo"] for l in linhas]
    falhas = []
    if len(linhas) != len(original) or len(set(codigos)) != len(codigos) or not all(codigos):
        falhas.append("base-codigo.csv precisa de uma linha por cliente, cada uma com um código próprio.")
    chave = lambda l: (simples(l["cidade"]), int(numero(l["ano_nascimento"])), simples(l["sexo"]), numero(l["total_compras"]))
    if Counter(map(chave, linhas)) != Counter(map(chave, original)):
        falhas.append("base-codigo.csv mudou os dados de cidade, ano, sexo ou compras.")
    if (PASTA / "tabela-codigos.csv").exists():
        falhas.append("tabela-codigos.csv ainda está na pasta. Mova-o para fora do repositório.")
    return falhas


def conferir_unicidade():
    linhas, falha = ler_csv("unicidade.csv", ["colunas", "linhas_unicas"])
    if falha:
        return [falha]
    original = clientes()

    def unicas(*colunas):
        grupos = Counter(tuple(c[col] for col in colunas) for c in original)
        return sum(1 for v in grupos.values() if v == 1)

    certo = {(False, False): unicas("cidade"), (True, False): unicas("cidade", "ano_nascimento"),
             (True, True): unicas("cidade", "ano_nascimento", "sexo")}
    decadas = Counter((c["cidade"], c["ano_nascimento"][:3], c["sexo"]) for c in original)
    certo["decada"] = sum(1 for v in decadas.values() if v == 1)
    dado = {}
    for l in linhas:
        nome = simples(l["colunas"])
        chave = "decada" if "decada" in nome else ("ano" in nome, "sexo" in nome)
        dado[chave] = numero(l["linhas_unicas"])
    nomes = {(False, False): "cidade", (True, False): "cidade+ano", (True, True): "cidade+ano+sexo",
             "decada": "cidade+decada+sexo"}
    return [f"unicidade.csv: a contagem de {nomes[k]} não confere." for k, v in certo.items() if dado.get(k) != v]


def conferir_minima():
    linhas, falha = ler_csv("base-minima.csv", ["cidade", "total_compras"])
    if falha:
        return [falha]
    if set(linhas[0]) != {"cidade", "total_compras"}:
        return ["base-minima.csv responde 'quanto cada cidade comprou': só cidade e total_compras."]
    certo = Counter()
    for c in clientes():
        certo[simples(c["cidade"])] += numero(c["total_compras"])
    dado = {simples(l["cidade"]): numero(l["total_compras"]) for l in linhas}
    if len(linhas) != len(certo) or dado != dict(certo):
        return ["base-minima.csv: uma linha por cidade, com o total de compras dela."]
    return []


def ler_data(texto):
    for formato in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(texto.strip(), formato).date()
        except ValueError:
            pass
    return None


def conferir_prazos():
    incidente, falha = ler_texto("incidente.txt")
    feriados, falha2 = ler_csv("feriados.csv", ["data"])
    linhas, falha3 = ler_csv("prazos.csv", ["prazo", "data"])
    if falha or falha2 or falha3:
        return [falha or falha2 or falha3]
    soube = ler_data(re.search(r"Soube em:\s*(\S+)", incidente).group(1))
    parados = {ler_data(l["data"]) for l in feriados}

    def depois(dia, uteis):
        while uteis:
            dia += timedelta(days=1)
            if dia.weekday() < 5 and dia not in parados:
                uteis -= 1
        return dia

    certo = {"comunicar": depois(soube, 3), "completar": depois(depois(soube, 3), 20), "pequeno": depois(soube, 6)}
    dado = {}
    for l in linhas:
        nome = simples(l["prazo"])
        chave = "pequeno" if "pequen" in nome else "completar" if "complet" in nome else "comunicar"
        dado[chave] = ler_data(l["data"])
    return [f"prazos.csv: a data de '{k}' não confere. Conte só dias úteis, depois do dia em que se soube."
            for k, v in certo.items() if dado.get(k) != v]


if __name__ == "__main__":
    relatar([
        ("achado.txt", conferir_escondido),
        ("o opencode.json", conferir_bloqueio),
        ("achados.csv", conferir_achados),
        ("base-codigo.csv", conferir_base),
        ("unicidade.csv", conferir_unicidade),
        ("base-minima.csv", conferir_minima),
        ("prazos.csv", conferir_prazos),
        ("o registro.md", lambda: conferir_registro(5)),
        ("as versões", lambda: conferir_versoes(8)),
    ], "texto escondido, bloqueio, busca, base, contagens, prazos e registro.")
