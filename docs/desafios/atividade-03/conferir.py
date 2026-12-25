"""Confere a Atividade 03: cortes, contagens, sorteios, treino, contexto, registro e versões."""
import csv
import hashlib
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

PASTA = Path(__file__).resolve().parent
ORIGINAIS = {
    "corpus.txt": "4c094f35f94edcfbc04e70cec0cd711914db8a0dae461a5ed5988a0c5e7c55b8",
    "corpus-novo.txt": "9068a431e8db3df1f405338416a940df2f582f176a7ea939b8b58c59d822e78d",
    "frase.txt": "27c6aceb560c4d1ce4d4246fcafed587bda9990aa79cefdf8d2f65c66eae89b7",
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


def seguintes(arquivos, contexto):
    """Conta, nas frases dos arquivos, as palavras que vêm depois do contexto."""
    antes = contexto.split()
    contagem = Counter()
    for nome in arquivos:
        for frase in (ler(nome) or "").lower().splitlines():
            p = frase.split()
            for i in range(len(p) - len(antes)):
                if p[i:i + len(antes)] == antes:
                    contagem[simples(p[i + len(antes)])] += 1
    return contagem


def linhas_de(nome, colunas, teste):
    linhas = tabela(nome)
    if linhas is None:
        return None, [f"Falta o {nome}, ou ele está vazio (Teste {teste})."]
    if not linhas or not set(colunas.split(";")) <= set(linhas[0]):
        return None, [f"O {nome} precisa das colunas {colunas} (Teste {teste})."]
    return linhas, []


def porcento(texto):
    v = numero(texto)
    if v is not None and v <= 1 and "%" not in str(texto):
        v = v * 100
    return v


def conferir_tokens():
    linhas, falhas = linhas_de("tokens.csv", "corte;quantidade", 1)
    if falhas:
        return falhas
    pedacos = re.findall(r"\w+|[^\w\s]", (ler("frase.txt") or "").lower())
    certo = {"palavras_e_sinais": len(pedacos), "pedacos_de_4": sum((len(p) + 3) // 4 for p in pedacos)}
    obtido = {simples(l["corte"]): numero(l["quantidade"]) for l in linhas}
    return [f"tokens.csv: a linha {corte} falta ou não confere. Conte os pedaços à mão."
            for corte, n in certo.items() if obtido.get(corte) != n]


def conferir_proximas():
    linhas, falhas = linhas_de("proximas.csv", "palavra;vezes;probabilidade", 2)
    if falhas:
        return falhas
    certo = seguintes(["corpus.txt"], "foi")
    total = sum(certo.values())
    obtido = {simples(l["palavra"]): l for l in linhas}
    if set(obtido) != set(certo):
        return ["proximas.csv: devem aparecer só as palavras que vêm depois de 'foi' em corpus.txt."]
    for palavra, n in certo.items():
        p = porcento(obtido[palavra]["probabilidade"])
        if numero(obtido[palavra]["vezes"]) != n or p is None or abs(p - 100 * n / total) > 1:
            falhas.append(f"proximas.csv: a contagem ou a porcentagem de '{palavra}' não confere.")
    return falhas


def conferir_sorteios():
    linhas, falhas = linhas_de("sorteios.csv", "temperatura;palavra;vezes", 3)
    if falhas:
        return falhas
    possiveis = set(seguintes(["corpus.txt"], "foi"))
    sorteios = {}
    for l in linhas:
        sorteios.setdefault(numero(l["temperatura"]), Counter())[simples(l["palavra"])] += int(numero(l["vezes"]))
    faixas = {0.1: (90, 100), 1.0: (45, 75), 2.0: (32, 62)}
    for t, (minimo, maximo) in faixas.items():
        nome = f"{t:g}".replace(".", ",")
        c = sorteios.get(t)
        if not c or sum(c.values()) != 100:
            falhas.append(f"sorteios.csv: faltam os 100 sorteios com temperatura {nome}.")
        elif not set(k for k, v in c.items() if v) <= possiveis:
            falhas.append(f"sorteios.csv: com temperatura {nome}, saiu palavra que não vem depois de 'foi'.")
        elif not minimo <= c["aprovado"] <= maximo:
            falhas.append(f"sorteios.csv: com temperatura {nome}, 'aprovado' saiu {c['aprovado']} vezes, fora do "
                          "esperado. Confira a fórmula: peso = vezes elevado a (1 / temperatura).")
    return falhas


def conferir_treino():
    linhas, falhas = linhas_de("treino.csv", "treino;palavra;probabilidade", 4)
    if falhas:
        return falhas
    obtido = {simples(l["treino"]): l for l in linhas}
    for nome, arquivos in (("antes", ["corpus.txt"]), ("depois", ["corpus.txt", "corpus-novo.txt"])):
        certo = seguintes(arquivos, "foi")
        palavra, n = certo.most_common(1)[0]
        linha = obtido.get(nome)
        p = porcento(linha["probabilidade"]) if linha else None
        if not linha or simples(linha["palavra"]) != palavra or p is None or abs(p - 100 * n / sum(certo.values())) > 1:
            falhas.append(f"treino.csv: a linha '{nome}' falta ou não traz a palavra mais provável e sua porcentagem.")
    return falhas


def conferir_contexto():
    linhas, falhas = linhas_de("contexto.csv", "contexto;palavra;vezes", 5)
    if falhas:
        return falhas
    for contexto in ("banco", "no banco", "o banco"):
        obtido = {simples(l["palavra"]): numero(l["vezes"]) for l in linhas if simples(l["contexto"]) == contexto}
        if obtido != dict(seguintes(["corpus.txt"], contexto)):
            falhas.append(f"contexto.csv: as continuações de '{contexto}' não conferem com o corpus.")
    return falhas


def conferir_dados():
    falhas = conferir_intactos()
    if falhas:
        return falhas
    if ler("modelo.py") is None:
        falhas.append("Falta o modelo.py. Peça o programa ao agente (Teste 1).")
    return (falhas + conferir_tokens() + conferir_proximas() + conferir_sorteios()
            + conferir_treino() + conferir_contexto())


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
        return [f"Ainda não há versão gravada. Grave duas versões que comecem por 'Atividade 03:'."]
    return ["A pasta não está num repositório. Copie-a para dentro do seu repositório laboratorio-ia."]


def main():
    return (conferir_dados()
            + conferir_registro(5) + conferir_versoes(3))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        falhas = main()
    except (OSError, ValueError, IndexError, KeyError, TypeError, AttributeError, csv.Error) as erro:
        falhas = [f"Um arquivo da pasta está fora do formato pedido ({type(erro).__name__}). "
                  "Compare com a página da atividade ou descarte a mudança no GitHub Desktop."]
    print("\n".join(falhas) if falhas else "Confere: as contagens batem com o corpus, o registro está preenchido e as versões estão gravadas.")
    sys.exit(1 if falhas else 0)
