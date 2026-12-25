"""Confere a atividade 11 recalculando tudo a partir de consultas.csv e maio.csv."""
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
        return [f"Ainda não há versão gravada. Grave duas versões que comecem por 'Atividade 11:'."]
    return ["A pasta não está num repositório. Copie-a para dentro do seu repositório laboratorio-ia."]


TESTES, NUMERO = 5, 11
CONFERE = "Confere: linha de base, treino e teste, matriz, corte, mês seguinte, vazamento, registro e versões."
CUSTO_LIGACAO, CUSTO_VAZIO = 20, 80
VIZINHANCA = ["idade", "dias_espera", "faltas_anteriores", "distancia_km"]


def dados(nome):
    linhas, _ = ler(nome, ["faltou"])
    return [{k: (v if k in ("consulta", "mes") else float(v)) for k, v in l.items()} for l in linhas]


def celula(x):
    faixa = 0 if x["dias_espera"] <= 7 else 1 if x["dias_espera"] <= 20 else 2
    return min(int(x["faltas_anteriores"]), 2), faixa


def modelo(treino):
    grupos = {}
    for t in treino:
        grupos.setdefault(celula(t), []).append(t["faltou"])
    geral = sum(t["faltou"] for t in treino) / len(treino)
    return lambda x: sum(grupos[celula(x)]) / len(grupos[celula(x)]) if celula(x) in grupos else geral


def vizinho(treino):
    return lambda x: min(treino, key=lambda t: sum(abs(t[c] - x[c]) for c in VIZINHANCA))["faltou"]


def acerto(casos, previsao):
    return 100 * sum(previsao(x) == x["faltou"] for x in casos) / len(casos)


def medir(casos, nota, corte):
    marcado = [nota(x) >= corte - 1e-9 for x in casos]
    vp = sum(1 for m, x in zip(marcado, casos) if m and x["faltou"])
    fp = sum(1 for m, x in zip(marcado, casos) if m and not x["faltou"])
    fn = sum(1 for m, x in zip(marcado, casos) if not m and x["faltou"])
    return {"vp": vp, "fp": fp, "fn": fn, "vn": len(casos) - vp - fp - fn,
            "custo": fp * CUSTO_LIGACAO + fn * CUSTO_VAZIO}


def por_regra(nome, colunas):
    linhas, falhas = ler(nome, ["regra", *colunas])
    if falhas:
        return {}, falhas
    lidas = {}
    for l in linhas:
        regra = chave(l["regra"])
        for curta in ("ninguem", "todos", "modelo"):
            if curta in regra:
                lidas[curta] = l
    return lidas, []


def uma_linha(nome, colunas):
    linhas, falhas = ler(nome, colunas)
    if falhas:
        return None, falhas
    if len(linhas) != 1:
        return None, [f"{nome} deve ter uma única linha de valores."]
    return linhas[0], []


def conferir_base(teste):
    lidas, falhas = por_regra("base.csv", ["acerto", "custo"])
    if falhas:
        return falhas
    faltas = sum(x["faltou"] for x in teste)
    certo = {"ninguem": (100 * (len(teste) - faltas) / len(teste), faltas * CUSTO_VAZIO),
             "todos": (100 * faltas / len(teste), (len(teste) - faltas) * CUSTO_LIGACAO)}
    for regra, (a, custo) in certo.items():
        if regra not in lidas:
            falhas.append(f"Em base.csv falta a regra '{regra}'.")
        elif not perto(lidas[regra]["acerto"], a, 0.06) or not perto(lidas[regra]["custo"], custo):
            falhas.append(f"base.csv, regra '{regra}': acerto (em %) ou custo não confere.")
    return falhas


def conferir_decora(treino, teste):
    linha, falhas = uma_linha("decora.csv", ["acerto_treino", "acerto_teste"])
    if falhas:
        return falhas
    if not perto(linha["acerto_treino"], acerto(treino, vizinho(treino)), 0.06):
        falhas.append("decora.csv: o acerto no treino não confere. Cada caso do treino deve achar a si mesmo.")
    # há empates de distância: dois casos podem mudar conforme o desempate
    if not perto(linha["acerto_teste"], acerto(teste, vizinho(treino)), 2.6):
        falhas.append("decora.csv: o acerto no teste não confere. Vizinhos só podem vir do treino.")
    return falhas


def conferir_matriz(teste, nota):
    linha, falhas = uma_linha("matriz.csv", ["vp", "fp", "fn", "vn", "precisao", "cobertura"])
    if falhas:
        return falhas
    m = medir(teste, nota, 0.5)
    certo = {k: m[k] for k in ("vp", "fp", "fn", "vn")}
    certo["precisao"] = 100 * m["vp"] / (m["vp"] + m["fp"])
    certo["cobertura"] = 100 * m["vp"] / (m["vp"] + m["fn"])
    return [f"matriz.csv: a coluna {k} não confere para o corte 0,5." for k, v in certo.items()
            if not perto(linha[k], v, 0.6)]


def conferir_corte(teste, nota):
    linha, falhas = uma_linha("resposta.csv", ["limiar", "vp", "fp", "fn", "vn", "custo"])
    if falhas:
        return falhas
    cortes = [i / 20 for i in range(1, 20)]
    corte = numero(linha["limiar"])
    if corte is None or not any(abs(corte - c) < 1e-9 for c in cortes):
        return ["resposta.csv: o limiar deve ser um corte de 0,05 a 0,95, de 0,05 em 0,05."]
    certo = medir(teste, nota, corte)
    falhas = [f"resposta.csv: a coluna {k} não confere para o corte {linha['limiar']}."
              for k, v in certo.items() if not perto(linha[k], v)]
    if not falhas and certo["custo"] > min(medir(teste, nota, c)["custo"] for c in cortes):
        falhas.append("resposta.csv: as contas estão certas, mas existe um corte com custo menor.")
    return falhas


def conferir_maio(maio, nota):
    lidas, falhas = por_regra("maio-resposta.csv", ["custo"])
    if falhas:
        return falhas
    faltas = sum(x["faltou"] for x in maio)
    certo = {"modelo": medir(maio, nota, 0.2)["custo"], "todos": (len(maio) - faltas) * CUSTO_LIGACAO,
             "ninguem": faltas * CUSTO_VAZIO}
    for regra, custo in certo.items():
        if regra not in lidas or not perto(lidas[regra]["custo"], custo):
            falhas.append(f"maio-resposta.csv: falta a regra '{regra}' ou o custo não confere (corte 0,20).")
    return falhas


def conferir_vazamento(treino, teste):
    linha, falhas = uma_linha("vazamento.csv", ["acerto_teste"])
    if not falhas:
        faltaram = {t["duracao_atendimento"] == 0: t["faltou"] for t in treino}
        a = acerto(teste, lambda x: faltaram[x["duracao_atendimento"] == 0])
        if not perto(linha["acerto_teste"], a, 0.06):
            falhas.append("vazamento.csv: o acerto no teste, com a coluna duracao_atendimento, não confere.")
    colunas, falhas_colunas = ler("colunas.csv", ["coluna", "quando"])
    if falhas_colunas:
        return falhas + falhas_colunas
    lidas = {chave(l["coluna"]): chave(l["quando"]) for l in colunas}
    for nome in [*VIZINHANCA, "duracao_atendimento"]:
        lida = lidas.get(chave(nome), "")
        if lida not in ("antes", "depois"):
            falhas.append(f"colunas.csv: escreva 'antes' ou 'depois' na linha de {nome}.")
        elif (lida == "depois") != (nome == "duracao_atendimento"):
            falhas.append(f"colunas.csv: releia no LEIA-ME em que dia a coluna {nome} passa a existir.")
    return falhas


def conferir_trabalho():
    falhas = intacto("consultas.csv", "5d1d48738e1c2b0b11d1fdb7a5834cbe88010010f3aa2b3f8b30e5cae3cbc40c")
    falhas += intacto("maio.csv", "32f98c92d211f6774a5b4788ec6966145cf5e930637a57456738f23f52d34895")
    if falhas:
        return falhas
    base = dados("consultas.csv")
    treino = [x for x in base if x["mes"] != "abril"]
    teste = [x for x in base if x["mes"] == "abril"]
    nota = modelo(treino)
    return (conferir_base(teste) + conferir_decora(treino, teste) + conferir_matriz(teste, nota)
            + conferir_corte(teste, nota) + conferir_maio(dados("maio.csv"), nota)
            + conferir_vazamento(treino, teste))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        falhas = conferir_trabalho() + conferir_registro(TESTES) + conferir_versoes(NUMERO)
    except Exception as erro:  # arquivo em formato inesperado: avisa em vez de mostrar o rastro
        falhas = [f"Não consegui conferir ({type(erro).__name__}). Peça ao agente que grave de novo o último arquivo."]
    print("\n".join(falhas) if falhas else CONFERE)
    sys.exit(1 if falhas else 0)
