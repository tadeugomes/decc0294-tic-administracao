"""Confere os casos de desconto, o programa corrigido, o relatório, a amostra, os corretores e o registro."""
import csv
import json
import re
import subprocess
import sys
import unicodedata
from math import comb
from pathlib import Path

PASTA = Path(__file__).resolve().parent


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
        return [f"Ainda não há versão gravada. Grave duas versões que comecem por 'Atividade 06:'."]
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


def regra(valor, inad, vista, inicio=5000, teto=1000, inclui_inicio=True, inclui_teto=False,
          barra_primeiro=True, constante=None):
    """A regra de regra-desconto.txt. Os argumentos opcionais criam os programas com defeito."""
    if constante is not None:
        return constante
    if not barra_primeiro and vista and valor <= teto:
        return 2
    if inad:
        return 0
    if valor > inicio or (inclui_inicio and valor == inicio):
        return 8
    if valor > teto or (inclui_teto and valor == teto):
        return 4
    return 2 if vista else 0


DEFEITOS = {
    "trata os R$ 5.000 como se não entrassem no 8%": {"inclui_inicio": False},
    "dá desconto à vista a quem está inadimplente": {"barra_primeiro": False},
    "trata os R$ 1.000 como se já fossem 'acima'": {"inclui_teto": True},
    "responde sempre 0": {"constante": 0},
}


def sim(texto):
    t = simples(texto)
    if t not in ("sim", "nao"):
        raise ValueError(texto)
    return t == "sim"


def ler_casos():
    linhas, falha = ler_csv("casos.csv", ["valor", "inadimplente", "a_vista", "esperado"])
    if falha:
        return None, [falha]
    casos, falhas = [], []
    for n, l in enumerate(linhas, 2):
        try:
            casos.append((numero(l["valor"]) + 0, sim(l["inadimplente"]), sim(l["a_vista"]),
                          numero(l["esperado"]) + 0, n))
        except (ValueError, TypeError):
            falhas.append(f"casos.csv, linha {n}: use número em valor e esperado, e sim ou nao nas outras colunas.")
    return casos, falhas


def conferir_casos():
    casos, falhas = ler_casos()
    if casos is None:
        return falhas
    if len(casos) < 8:
        falhas.append(f"casos.csv tem {len(casos)} casos; são necessários ao menos 8.")
    for valor, inad, vista, esperado, n in casos:
        if regra(valor, inad, vista) != esperado:
            falhas.append(f"casos.csv, linha {n}: o esperado não segue a regra. Releia a ordem das condições.")
    if falhas:
        return falhas
    for nome, ajuste in DEFEITOS.items():
        if all(regra(v, i, a, **ajuste) == e for v, i, a, e, _ in casos):
            falhas.append(f"Nenhum caso pega o programa que {nome}.")
    return falhas


def conferir_resultado():
    casos, _ = ler_casos()
    linhas, falha = ler_csv("resultado.csv", ["valor", "inadimplente", "a_vista", "obtido"])
    if falha:
        return [falha]
    if casos and len(linhas) < len(casos):
        return ["resultado.csv tem menos linhas do que casos.csv. Rode de novo o rodar.py no desconto.py."]
    for n, l in enumerate(linhas, 2):
        certo = regra(numero(l["valor"]), sim(l["inadimplente"]), sim(l["a_vista"]),
                      inclui_inicio=False, barra_primeiro=False)
        if numero(l["obtido"]) != certo:
            return [f"resultado.csv, linha {n}: 'obtido' não é o que o desconto.py entregue devolve."]
    return []


def conferir_corrigido():
    programa = PASTA / "desconto_corrigido.py"
    if not programa.is_file():
        return ["Falta o desconto_corrigido.py."]
    grade = [(v, i, a) for v in (0, 500, 999.99, 1000, 1000.01, 4999.99, 5000, 5000.01, 12000)
             for i in (False, True) for a in (False, True)]
    codigo = ("import json, runpy, sys\n"
              "f = runpy.run_path(sys.argv[1])['desconto']\n"
              "print(json.dumps([f(*c) for c in json.loads(sys.argv[2])]))\n")
    try:
        r = subprocess.run([sys.executable, "-c", codigo, str(programa), json.dumps(grade)],
                           capture_output=True, text=True, timeout=30)
        saida = json.loads(r.stdout.strip().splitlines()[-1])
        errados = [c for c, obtido in zip(grade, saida) if obtido != regra(*c)]
    except (subprocess.TimeoutExpired, ValueError, IndexError):
        return ["O desconto_corrigido.py não roda. Ele precisa da função desconto(valor, inadimplente, a_vista)."]
    if errados:
        v, i, a = errados[0]
        return [f"desconto_corrigido.py erra em {len(errados)} caso(s). Exemplo: valor {v}, "
                f"inadimplente {'sim' if i else 'nao'}, à vista {'sim' if a else 'nao'}."]
    return []


def conferir_achados():
    linhas, falha = ler_csv("achados.csv", ["frase", "confere"])
    if falha:
        return [falha]
    vendas, falha = ler_csv("vendas.csv", ["mes", "pedidos", "valor"])
    if falha:
        return [falha]
    relatorio, falha = ler_texto("relatorio.txt")
    contrato, falha2 = ler_texto("contrato.txt")
    if falha or falha2:
        return [falha or falha2]
    total = lambda mes, col: sum(numero(l[col]) for l in vendas if l["mes"] == mes)
    soma, antes, pedidos = total("2026-10", "valor"), total("2026-09", "valor"), total("2026-10", "pedidos")
    frases = dict(re.findall(r"^(\d)\. (.+)$", relatorio, re.M))
    dito = lambda n: numero(re.findall(r"[\d.,]*\d", frases[n])[-1])
    certo = {"1": dito("1") == soma,
             "2": dito("2") == round((soma / antes - 1) * 100),
             "3": dito("3") == round(soma / pedidos)}
    for n in ("4", "5"):
        certo[n] = re.search(r'"(.+?)"', frases[n]).group(1) in contrato
    dado = {re.sub(r"\D", "", l["frase"])[:1]: simples(l["confere"]) for l in linhas}
    falhas = []
    for n, ok in certo.items():
        if n not in dado:
            falhas.append(f"achados.csv: falta a frase {n}.")
        elif dado[n] != ("sim" if ok else "nao"):
            falhas.append(f"achados.csv: a frase {n} não confere com a fonte. Refaça a conta ou procure o trecho.")
    return falhas


def conferir_amostra():
    linhas, falha = ler_csv("amostra.csv", ["amostra", "chance_simulada", "chance_calculada"])
    if falha:
        return [falha]
    dado = {numero(l["amostra"]): l for l in linhas}
    falhas = []
    for n in (30, 150):
        if n not in dado:
            falhas.append(f"amostra.csv: falta a amostra de {n}.")
            continue
        certo = 100 * (1 - comb(294, n) / comb(300, n))
        for coluna, folga in (("chance_calculada", 0.6), ("chance_simulada", 5)):
            valor = numero(dado[n][coluna])
            if valor is None or abs(valor - certo) > folga:
                falhas.append(f"amostra.csv, amostra de {n}: {coluna} está fora do esperado (use por cento).")
    return falhas


def conferir_corretores():
    respostas, falha = ler_csv("respostas.csv", ["id", "resposta"])
    if falha:
        return [falha]
    falhas = []
    julgamento, falha = ler_csv("julgamento.csv", ["id", "julgamento"])
    if falha:
        falhas.append(falha)
    else:
        dado = {l["id"].upper(): simples(l["julgamento"]) for l in julgamento}
        if any(dado.get(r["id"].upper()) not in ("certa", "errada") for r in respostas):
            falhas.append("julgamento.csv: julgue cada resposta com certa ou errada.")
        else:
            for r in respostas:
                certa = r["id"].upper() in ("R1", "R2", "R3", "R4")
                if dado[r["id"].upper()] != ("certa" if certa else "errada"):
                    falhas.append(f"julgamento.csv: releia {r['id']}. A pergunta é o desconto de R$ 5.000 em dia.")
    corretor, falha = ler_csv("corretor.csv", ["id", "exato", "contem"])
    if falha:
        return falhas + [falha]
    dado = {l["id"].upper(): l for l in corretor}
    for r in respostas:
        linha = dado.get(r["id"].upper())
        certo = {"exato": r["resposta"] == "8%", "contem": "8%" in r["resposta"]}
        if linha is None or any(simples(linha[c]) != ("passou" if v else "falhou") for c, v in certo.items()):
            falhas.append(f"corretor.csv: a linha {r['id']} não confere com o que cada corretor faz.")
    return falhas


if __name__ == "__main__":
    relatar([
        ("casos.csv", conferir_casos),
        ("resultado.csv", conferir_resultado),
        ("o programa corrigido", conferir_corrigido),
        ("achados.csv", conferir_achados),
        ("amostra.csv", conferir_amostra),
        ("os corretores", conferir_corretores),
        ("o registro.md", lambda: conferir_registro(5)),
        ("as versões", lambda: conferir_versoes(6)),
    ], "casos, programa, relatório, amostra, corretores e registro.")
