"""Confere a atividade 09 recalculando tudo a partir de compras.csv e fornecedores.csv."""
import csv
import hashlib
import re
import sys
import unicodedata
from pathlib import Path

PASTA = Path(__file__).resolve().parent


def ler(nome, colunas):
    """Devolve (linhas, []) ou (None, [o que fazer]). Aceita , ou ; como separador."""
    caminho = PASTA / nome
    if not caminho.exists():
        return None, [f"Falta o arquivo {nome}. Peça ao agente que o grave nesta pasta."]
    try:
        texto = [l for l in caminho.read_text(encoding="utf-8-sig", errors="replace").splitlines() if l.strip()]
        if len(texto) < 2:
            return None, [f"{nome} está vazio ou só tem o cabeçalho. Peça ao agente que o grave de novo."]
        separador = ";" if texto[0].count(";") > texto[0].count(",") else ","
        linhas = [{(k or "").strip().lower(): (v or "").strip() for k, v in linha.items() if k is not None}
                  for linha in csv.DictReader(texto, delimiter=separador)]
    except (OSError, csv.Error):
        return None, [f"Não consegui ler {nome}. Peça ao agente que o grave de novo, como CSV em UTF-8."]
    faltam = [c for c in colunas if c not in linhas[0]]
    if faltam:
        return None, [f"Em {nome} faltam as colunas: {', '.join(faltam)}."]
    return linhas, []


def numero(texto):
    t = re.sub(r"[^\d,.\-]", "", str(texto))
    if "," in t:
        t = t.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"-?[1-9]\d{0,2}(\.\d{3})+", t):
        t = t.replace(".", "")
    try:
        return float(t)
    except ValueError:
        return None


def perto(texto, valor, folga=0.005):
    lido = numero(texto)
    return lido is not None and abs(lido - valor) <= folga


def chave(texto):
    sem = unicodedata.normalize("NFKD", texto or "").encode("ascii", "ignore").decode()
    return re.sub(r"[\s_\-]+", " ", sem).strip().lower()


def intacto(nome, resumo):
    caminho = PASTA / nome
    if not caminho.exists():
        return [f"Falta {nome} nesta pasta. No GitHub Desktop, descarte a exclusão ou copie o arquivo de novo."]
    linhas = [l.strip() for l in caminho.read_text(encoding="utf-8-sig", errors="replace").splitlines() if l.strip()]
    if hashlib.sha256("\n".join(linhas).encode()).hexdigest() != resumo:
        return [f"{nome} foi alterado. No GitHub Desktop, descarte a mudança nesse arquivo."]
    return []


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
        return [f"Ainda não há versão gravada. Grave duas versões que comecem por 'Atividade 09:'."]
    return ["A pasta não está num repositório. Copie-a para dentro do seu repositório laboratorio-ia."]


TESTES, NUMERO = 5, 9
CONFERE = "Confere: originais intactos, junções, sem par, total por região, registro e versões."


def esperado():
    compras, _ = ler("compras.csv", ["compra", "id_fornecedor", "valor"])
    cadastro, _ = ler("fornecedores.csv", ["id_fornecedor", "regiao"])
    regiao = {f["id_fornecedor"]: f["regiao"] for f in cadastro}
    vezes = {}
    for f in cadastro:
        vezes[f["id_fornecedor"]] = vezes.get(f["id_fornecedor"], 0) + 1
    valor = lambda c: float(c["valor"])
    com_par = [c for c in compras if c["id_fornecedor"] in regiao]
    contagens = {
        "origem": (len(compras), sum(map(valor, compras))),
        "interna": (len(com_par), sum(map(valor, com_par))),
        "repetida": (sum(vezes.get(c["id_fornecedor"], 1) for c in compras),
                     sum(valor(c) * vezes.get(c["id_fornecedor"], 1) for c in compras)),
        "esquerda": (len(compras), sum(map(valor, compras))),
    }
    sem_par = {c["compra"]: valor(c) for c in compras if c["id_fornecedor"] not in regiao}
    regioes = {}
    for c in compras:
        nome = regiao.get(c["id_fornecedor"], "sem cadastro")
        item = regioes.setdefault(chave(nome), [nome, 0, 0.0])
        item[1] += 1
        item[2] += valor(c)
    return contagens, sem_par, regioes


def conferir_contagens(certo):
    linhas, falhas = ler("contagens.csv", ["consulta", "linhas", "soma"])
    if falhas:
        return falhas
    lidas = {chave(l["consulta"]): l for l in linhas}
    for nome, (n, soma) in certo.items():
        if nome not in lidas:
            falhas.append(f"Em contagens.csv falta a linha '{nome}'.")
        elif numero(lidas[nome]["linhas"]) != n or not perto(lidas[nome]["soma"], soma):
            falhas.append(f"Em contagens.csv, a linha '{nome}' não confere. Refaça a consulta do Teste 4.")
    return falhas


def conferir_sem_par(certo):
    linhas, falhas = ler("sem-par.csv", ["compra", "id_fornecedor", "valor"])
    if falhas:
        return falhas
    lidas = {l["compra"] for l in linhas}
    if lidas != set(certo) or len(linhas) != len(certo):
        return [f"O sem-par.csv deve listar só as compras sem cadastro, uma vez cada. "
                f"Há {len(linhas)} linhas e o número certo é outro, ou há compra trocada."]
    if any(not perto(l["valor"], certo[l["compra"]]) for l in linhas):
        return ["Em sem-par.csv, há valor diferente do de compras.csv."]
    return []


def conferir_resultado(certo):
    linhas, falhas = ler("resultado.csv", ["regiao", "compras", "total"])
    if falhas:
        return falhas
    vistas = set()
    for linha in linhas:
        k = chave(linha["regiao"])
        k = "sem cadastro" if k in ("", "null", "none", "sem regiao") else k
        if k not in certo or k in vistas:
            falhas.append(f"resultado.csv: região não reconhecida ou repetida: {linha['regiao']!r}.")
            continue
        vistas.add(k)
        nome, n, total = certo[k]
        if numero(linha["compras"]) != n:
            falhas.append(f"resultado.csv, {nome}: o número de compras não confere.")
        if not perto(linha["total"], total):
            falhas.append(f"resultado.csv, {nome}: o total não confere.")
    falhas += [f"resultado.csv: falta a linha '{certo[k][0]}'." for k in certo if k not in vistas]
    return falhas


def conferir_trabalho():
    falhas = intacto("compras.csv", "ef2c6abf1fe40562641c262cf9166827f3dd69b2c3c546cbfddf140d5bcf8d7f")
    falhas += intacto("fornecedores.csv", "2234176fb11242848f6a1c58d5fa12f830f37ec3c5fd61d80cc36c1b69e4c284")
    if falhas:
        return falhas
    programas = [p for p in PASTA.glob("*.py") if p.name != "conferir.py"]
    if not any("sqlite3" in p.read_text(encoding="utf-8", errors="replace") for p in programas):
        falhas.append("Não há um programa Python que use sqlite3 nesta pasta. Peça a consulta em SQL.")
    contagens, sem_par, regioes = esperado()
    return falhas + conferir_contagens(contagens) + conferir_sem_par(sem_par) + conferir_resultado(regioes)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        falhas = conferir_trabalho() + conferir_registro(TESTES) + conferir_versoes(NUMERO)
    except Exception as erro:  # arquivo em formato inesperado: avisa em vez de mostrar o rastro
        falhas = [f"Não consegui conferir ({type(erro).__name__}). Peça ao agente que grave de novo o último arquivo."]
    print("\n".join(falhas) if falhas else CONFERE)
    sys.exit(1 if falhas else 0)
