"""Confere a atividade 12: regra, sorteio, leituras, concordância, kappa e margem, recalculados dos arquivos."""
import csv
import hashlib
import json
import math
import random
import re
import sys
import unicodedata
from collections import Counter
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
    for coluna in colunas:  # aceita "concordancia_%" ou "kappa_cohen" como cabeçalho
        parecidas = [k for k in linhas[0] if k and k.startswith(coluna)]
        if coluna not in linhas[0] and len(parecidas) == 1:
            for linha in linhas:
                linha[coluna] = linha.pop(parecidas[0])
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
        return [f"Ainda não há versão gravada. Grave duas versões que comecem por 'Atividade 12:'."]
    return ["A pasta não está num repositório. Copie-a para dentro do seu repositório laboratorio-ia."]


TESTES, NUMERO = 5, 12
CONFERE = "Confere: regra, amostra sorteada, leituras, concordância, kappa, margem, registro e versões."
CATEGORIAS = ["salario", "lideranca", "ferramentas", "carga"]
SEMENTE, TAMANHO, Z = 2026, 30, 1.96


def expressoes():
    achadas = {}
    for linha in (PASTA / "palavras-chave.txt").read_text(encoding="utf-8-sig").splitlines():
        if ":" in linha:
            categoria, lista = linha.split(":", 1)
            achadas[categoria.strip()] = [e.strip() for e in lista.split(",") if e.strip()]
    return achadas


def pela_regra(texto, chaves):
    limpo = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()
    achados = [(m.start(), categoria) for categoria, lista in chaves.items() for e in lista
               if (m := re.search(rf"\b{re.escape(e)}\b", limpo))]
    return min(achados)[1] if achados else "nenhuma"


def classificacao(nome, ids):
    """Lê um arquivo id,categoria que deve cobrir exatamente os ids pedidos."""
    linhas, falhas = ler(nome, ["id", "categoria"])
    if falhas:
        return None, falhas
    lidas = {l["id"]: chave(l["categoria"]) for l in linhas}
    if len(linhas) != len(lidas) or set(lidas) != set(ids):
        return None, [f"{nome} deve ter exatamente os {len(ids)} ids pedidos, uma vez cada."]
    return lidas, []


def conferir_livro():
    caminho = PASTA / "livro-de-codigos.md"
    if not caminho.exists():
        return ["Falta o livro-de-codigos.md. Escreva as quatro categorias e a regra de desempate."]
    texto = chave(caminho.read_text(encoding="utf-8-sig", errors="replace"))
    faltam = [c for c in CATEGORIAS + ["desempate"] if c not in texto]
    return [f"No livro-de-codigos.md falta: {', '.join(faltam)}."] if faltam else []


def conferir_permissao():
    try:
        regras = json.loads((PASTA / "opencode.json").read_text(encoding="utf-8-sig"))["permissions"]
        negados = {r.get("resource") for r in regras if r.get("action") == "read" and r.get("effect") == "deny"}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return ["Não consegui ler o opencode.json. No GitHub Desktop, descarte a mudança nesse arquivo."]
    faltam = [n for n in ("comentarios.csv", "pessoa.csv") if n not in negados]
    return [f"opencode.json precisa de uma regra read, deny para: {', '.join(faltam)}."] if faltam else []


def conferir_regra(comentarios, certa):
    lida, falhas = classificacao("regra.csv", certa)
    if falhas:
        return falhas
    erradas = [i for i in certa if lida[i] != certa[i]]
    if erradas:
        falhas.append(f"regra.csv: {len(erradas)} comentários não seguem a regra, por exemplo {', '.join(erradas[:3])}.")
    canais, falhas_canal = ler("canal.csv", ["canal", "total", "sem_categoria"])
    if falhas_canal:
        return falhas + falhas_canal
    lidas = {chave(l["canal"]): l for l in canais}
    for canal in ("formulario", "mural"):
        do_canal = [c["id"] for c in comentarios if c["canal"] == canal]
        sem = sum(certa[i] == "nenhuma" for i in do_canal)
        l = lidas.get(canal)
        if not l or numero(l["total"]) != len(do_canal) or numero(l["sem_categoria"]) != sem:
            falhas.append(f"canal.csv: a linha do canal {canal} não confere.")
    return falhas


def conferir_amostra(comentarios, sorteados):
    linhas, falhas = ler("amostra.csv", ["id", "canal", "texto"])
    if falhas:
        return falhas
    if sorted(l["id"] for l in linhas) != sorted(sorteados):
        return [f"amostra.csv: os ids não são os do sorteio de {TAMANHO} com a semente {SEMENTE} "
                "(random.Random(semente).sample sobre os ids na ordem do arquivo)."]
    if any(re.search(r"@|\(\d{2}\)\s*9?\d{4}-?\d{4}", l["texto"]) for l in linhas):
        return ["amostra.csv ainda tem telefone ou e-mail. Troque por [telefone] e [email] antes de o agente ler."]
    return []


def medir(a, b, ids):
    n = len(ids)
    observada = sum(a[i] == b[i] for i in ids) / n
    ca, cb = Counter(a[i] for i in ids), Counter(b[i] for i in ids)
    acaso = sum(ca[c] * cb[c] for c in ca) / n ** 2
    return observada, (observada - acaso) / (1 - acaso) if acaso < 1 else 1.0


def wilson(p, n):
    centro = (p + Z * Z / (2 * n)) / (1 + Z * Z / n)
    meia = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / (1 + Z * Z / n)
    return 100 * (centro - meia), 100 * (centro + meia)


def conferir_leituras(sorteados, certa):
    pessoa, falhas = classificacao("pessoa.csv", sorteados)
    agente, falhas_agente = classificacao("agente.csv", sorteados)
    falhas += falhas_agente
    for nome, lida in (("pessoa.csv", pessoa), ("agente.csv", agente)):
        fora = [i for i, c in (lida or {}).items() if c not in CATEGORIAS]
        if fora:
            falhas.append(f"{nome}: categoria vazia ou fora do livro em {', '.join(sorted(fora)[:5])}.")
    if falhas:
        return falhas
    pares = {"pessoa regra": (pessoa, certa), "pessoa agente": (pessoa, agente), "regra agente": (certa, agente)}
    linhas, falhas = ler("concordancia.csv", ["par", "concordancia", "kappa"])
    if falhas:
        return falhas
    lidas = {chave(l["par"]): l for l in linhas}
    for par, (a, b) in pares.items():
        observada, kappa = medir(a, b, sorteados)
        linha = lidas.get(par) or lidas.get(" ".join(par.split()[::-1]))
        if not linha:
            falhas.append(f"concordancia.csv: falta o par {par.replace(' ', '_')}.")
        elif not perto(linha["concordancia"], 100 * observada, 0.5) or not perto(linha["kappa"], kappa, 0.011):
            falhas.append(f"concordancia.csv, {par.replace(' ', '_')}: a concordância (em %) ou o kappa não confere.")
    margem, falhas_margem = ler("margem.csv", ["inferior", "superior"])
    if falhas_margem:
        return falhas + falhas_margem
    baixo, alto = wilson(medir(pessoa, agente, sorteados)[0], len(sorteados))
    if not perto(margem[0]["inferior"], baixo, 0.15) or not perto(margem[0]["superior"], alto, 0.15):
        falhas.append("margem.csv: o intervalo de Wilson da concordância pessoa e agente (em %) não confere.")
    if all(pessoa[i] == agente[i] for i in sorteados):
        print("Aviso: concordância de 100%. Confirme que o agente não leu a sua coluna.")
    return falhas


def conferir_trabalho():
    falhas = intacto("comentarios.csv", "c22699b5c3c169cd1e03c8d087456ec658bed13f5f6d36b1de4a045e1addf4aa")
    falhas += intacto("palavras-chave.txt", "d3410c568cbe632ea2fe7e81754dc7afbbd0b624694de8b270ecdad5f82c03a9")
    if falhas:
        return falhas
    comentarios, _ = ler("comentarios.csv", ["id", "canal", "texto"])
    chaves = expressoes()
    certa = {c["id"]: pela_regra(c["texto"], chaves) for c in comentarios}
    sorteados = random.Random(SEMENTE).sample([c["id"] for c in comentarios], TAMANHO)
    return (conferir_permissao() + conferir_livro() + conferir_regra(comentarios, certa)
            + conferir_amostra(comentarios, sorteados) + conferir_leituras(sorteados, certa))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        falhas = conferir_trabalho() + conferir_registro(TESTES) + conferir_versoes(NUMERO)
    except Exception as erro:  # arquivo em formato inesperado: avisa em vez de mostrar o rastro
        falhas = [f"Não consegui conferir ({type(erro).__name__}). Peça ao agente que grave de novo o último arquivo."]
    print("\n".join(falhas) if falhas else CONFERE)
    sys.exit(1 if falhas else 0)
