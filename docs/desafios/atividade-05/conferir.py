"""Confere o critério, a lista de cobrança, o contexto medido, o AGENTS.md, a habilidade e o registro."""
import csv
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

PASTA = Path(__file__).resolve().parent
MATERIAL = ["titulos.csv", "regras-cobranca.txt", "manual-antigo.txt", "historico-emails.txt", "ata-reuniao.txt"]
NECESSARIOS = {"titulos.csv", "regras-cobranca.txt"}
ACOES = ("lembrete", "telefonema", "gerencia")
HOJE = date(2026, 11, 30)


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
        return [f"Ainda não há versão gravada. Grave duas versões que comecem por 'Atividade 05:'."]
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


def esperado():
    """Refaz a cobrança a partir de titulos.csv: título -> (dias, valor, ação)."""
    titulos, falha = ler_csv("titulos.csv", ["titulo", "vencimento", "valor", "pago_em"])
    if falha:
        raise ValueError(falha)
    certo = {}
    for t in titulos:
        dias = (HOJE - date.fromisoformat(t["vencimento"])).days
        if dias > 0 and not t["pago_em"]:
            acao = "lembrete" if dias <= 15 else "telefonema" if dias <= 60 else "gerencia"
            certo[t["titulo"]] = (dias, numero(t["valor"]), acao)
    return certo


def problemas(linhas, certo):
    """Aplica o critério a uma lista: título -> motivo."""
    achados, vistos = {}, set()
    for l in linhas:
        t = l["titulo"].upper()
        if t not in certo:
            achados[t] = "não devia estar na lista (pago ou não vencido)"
            continue
        dias, valor, acao = certo[t]
        if t in vistos:
            achados[t] = "aparece duas vezes"
        elif numero(l["dias"]) != dias:
            achados[t] = "os dias de atraso não conferem"
        elif numero(l["valor"]) != valor:
            achados[t] = "o valor não confere"
        elif acao not in simples(l["acao"]):
            achados[t] = "a ação não segue a faixa de atraso"
        vistos.add(t)
    for t in certo:
        if t not in vistos and t not in achados:
            achados[t] = "está vencido e em aberto, e falta na lista"
    return achados


def conferir_criterio():
    if not (PASTA / "criterio.py").is_file():
        return ["Falta o criterio.py (o critério escrito como programa)."]
    linhas, falha = ler_csv("reprovadas.csv", ["titulo"])
    if falha:
        return [falha]
    rascunho, falha = ler_csv("rascunho-antigo.csv", ["titulo", "dias", "valor", "acao"])
    if falha:
        return [falha]
    certo = set(problemas(rascunho, esperado()))
    dado = {l["titulo"].upper() for l in linhas}
    falhas = []
    if certo - dado:
        falhas.append(f"reprovadas.csv: o critério deixou passar {len(certo - dado)} título(s) com problema no rascunho.")
    if dado - certo:
        falhas.append(f"reprovadas.csv: estes títulos não têm problema no rascunho: {', '.join(sorted(dado - certo))}.")
    return falhas


def conferir_lista(nome):
    linhas, falha = ler_csv(nome, ["titulo", "cliente", "dias", "valor", "acao"])
    if falha:
        return [falha]
    return [f"{nome}, {t}: {motivo}." for t, motivo in sorted(problemas(linhas, esperado()).items())]


def conferir_contexto():
    linhas, falha = ler_csv("contexto.csv", ["arquivo", "caracteres", "entra"])
    if falha:
        return [falha]
    dado = {Path(l["arquivo"]).name.lower(): l for l in linhas}
    falhas = []
    for nome in MATERIAL:
        texto, falha = ler_texto(nome)
        if falha:
            falhas.append(falha)
            continue
        if nome not in dado:
            falhas.append(f"contexto.csv: falta a linha de {nome}.")
            continue
        if numero(dado[nome]["caracteres"]) != len(texto):
            falhas.append(f"contexto.csv: a contagem de {nome} não confere. Conte caracteres do texto, não bytes.")
        entra = simples(dado[nome]["entra"])
        if entra not in ("sim", "nao"):
            falhas.append(f"contexto.csv: preencha 'entra' de {nome} com sim ou nao.")
        elif (entra == "sim") != (nome in NECESSARIOS):
            falhas.append(f"contexto.csv: releia a tarefa e reveja se {nome} precisa entrar.")
    return falhas


def conferir_instrucoes():
    texto, falha = ler_texto("AGENTS.md")
    if falha:
        return [falha]
    falhas = []
    if len(re.findall(r"^\s*(?:[-*]|\d+\.)\s+\S", texto, re.M)) < 3:
        falhas.append("O AGENTS.md precisa de ao menos três regras, uma por item de lista.")
    if "regras-cobranca" not in texto:
        falhas.append("O AGENTS.md precisa dizer em que arquivo estão as regras em vigor.")
    return falhas


def conferir_habilidade():
    nome = ".opencode/skills/cobranca/SKILL.md"
    texto, falha = ler_texto(nome)
    if falha:
        return [falha]
    partes = re.match(r"---\s*\n(.*?)\n---\s*\n(.*)", texto, re.S)
    if not partes:
        return ["O SKILL.md precisa começar com o cabeçalho entre linhas ---."]
    falhas = []
    if not re.search(r"^name:\s*cobranca\s*$", partes.group(1), re.M):
        falhas.append("O cabeçalho do SKILL.md precisa de 'name: cobranca'.")
    if not re.search(r"^description:\s*\S.{20,}", partes.group(1), re.M):
        falhas.append("A 'description' deve dizer o que a habilidade faz e quando usar.")
    if not re.search(r"\b(pare|parada|espere|aguarde)\b", simples(partes.group(2))):
        falhas.append("O SKILL.md precisa dizer em que passo parar e esperar o seu ok.")
    return falhas


def conferir_passos():
    certo = esperado()
    falhas = []
    linhas, falha = ler_csv("atrasados.csv", ["titulo", "dias", "valor"])
    if falha:
        falhas.append(falha)
    elif sorted(l["titulo"].upper() for l in linhas) != sorted(certo):
        falhas.append("atrasados.csv: a lista de títulos vencidos e em aberto não confere.")
    linhas, falha = ler_csv("resumo.csv", ["acao", "quantidade", "total"])
    if falha:
        return falhas + [falha]
    for acao in ACOES:
        grupo = [v for _, v, a in certo.values() if a == acao]
        linha = next((l for l in linhas if acao in simples(l["acao"])), None)
        if linha is None:
            falhas.append(f"resumo.csv: falta a linha de {acao}.")
        elif numero(linha["quantidade"]) != len(grupo) or numero(linha["total"]) != round(sum(grupo), 2):
            falhas.append(f"resumo.csv: quantidade ou total de {acao} não confere.")
    return falhas


if __name__ == "__main__":
    relatar([
        ("o critério", conferir_criterio),
        ("cobranca.csv", lambda: conferir_lista("cobranca.csv")),
        ("contexto.csv", conferir_contexto),
        ("o AGENTS.md", conferir_instrucoes),
        ("cobranca-nova.csv", lambda: conferir_lista("cobranca-nova.csv")),
        ("a habilidade", conferir_habilidade),
        ("os passos", conferir_passos),
        ("o registro.md", lambda: conferir_registro(5)),
        ("as versões", lambda: conferir_versoes(5)),
    ], "critério, cobrança, contexto, instruções, habilidade e registro.")
