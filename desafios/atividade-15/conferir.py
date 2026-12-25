"""Confere a atividade 15: refazer.py, ensaio, busca de dado pessoal, LEIA-ME e banca.

Os programas que você pediu ao agente são testados em pastas temporárias, criadas e apagadas aqui.
Não é preciso que as outras atividades existam.
"""
import csv
import os
import re
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

PASTA = Path(__file__).resolve().parent
ATIVIDADES = [f"atividade-{n:02d}" for n in range(1, 15)]
PADROES = {
    "cpf": re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b"),
    "email": re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),
    "senha": re.compile(r"(senha|password|token|api_key)[ \t]*[:=][ \t]*\S", re.I),
}


def simples(texto):
    """Minúsculas, sem acento e com espaços normalizados."""
    sem = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return " ".join(sem.lower().split())


def ler(caminho):
    if not caminho.is_file():
        return None
    dados = caminho.read_bytes()
    if dados[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return dados.decode("utf-16", errors="replace")
    return dados.decode("utf-8-sig", errors="replace")


def tabela(caminho, colunas):
    """Linhas do CSV como dicionários, ou None quando o arquivo não serve."""
    texto = ler(caminho)
    linhas = [l for l in (texto or "").splitlines() if l.strip()]
    if not linhas:
        return None
    sep = ";" if ";" in linhas[0] else ","
    try:
        lidas = [[c.strip() for c in l] for l in csv.reader(linhas, delimiter=sep)]
    except csv.Error:
        return None
    cabecalho = [simples(c) for c in lidas[0]]
    if any(c not in cabecalho for c in colunas):
        return None
    return [dict(zip(cabecalho, l + [""] * len(cabecalho))) for l in lidas[1:]]


def rodar(programa, *argumentos):
    ambiente = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"}
    try:
        r = subprocess.run([sys.executable, str(PASTA / programa), *map(str, argumentos)], cwd=PASTA, env=ambiente,
                           stdin=subprocess.DEVNULL, capture_output=True, timeout=120)
    except subprocess.TimeoutExpired:
        return None
    return r.stdout.decode("utf-8", errors="replace") + r.stderr.decode("utf-8", errors="replace")


def situacoes(caminho):
    linhas = tabela(caminho, ["atividade", "situacao"])
    if linhas is None:
        return None
    return {simples(l["atividade"]): simples(l["situacao"]) for l in linhas}


def conferir_refazer(falhas):
    if not (PASTA / "refazer.py").is_file():
        falhas.append("Falta refazer.py (teste 1).")
        return
    with tempfile.TemporaryDirectory() as temporaria:
        raiz = Path(temporaria)
        mentira = {"atividade-01": "print('Confere: tudo certo.')\n",
                   "atividade-02": "import sys\nprint('Falta um arquivo.')\nsys.exit(1)\n",
                   "atividade-03": "raise RuntimeError('quebrou')\n",
                   "atividade-05": None}
        for nome, codigo in mentira.items():
            (raiz / nome).mkdir()
            if codigo:
                (raiz / nome / "conferir.py").write_text(codigo, encoding="utf-8")
        saida = raiz / "saida.csv"
        rodar("refazer.py", raiz, saida)
        obtido = situacoes(saida)
    if obtido is None:
        falhas.append("refazer.py não gravou o CSV pedido (atividade;situacao;detalhe) quando recebeu a pasta e a saída.")
        return
    esperado = {nome: "ausente" for nome in ATIVIDADES}
    esperado.update({"atividade-01": "confere", "atividade-02": "falhou", "atividade-03": "falhou",
                     "atividade-05": "falhou"})
    erradas = [f"{n} deveria ser '{s}'" for n, s in esperado.items() if obtido.get(n) != s]
    if erradas:
        falhas.append("refazer.py errou numa pasta de ensaio: " + "; ".join(erradas[:4]) + ".")


def conferir_relatorios(falhas):
    obtido = situacoes(PASTA / "refazer.csv")
    if obtido is None:
        falhas.append("Falta refazer.csv: execute refazer.py sem argumentos.")
    else:
        for nome in ATIVIDADES:
            existe = (PASTA.parent / nome).is_dir()
            dito = obtido.get(nome)
            if dito not in ("confere", "falhou", "ausente") or (dito == "ausente") == existe:
                falhas.append(f"refazer.csv não bate com o repositório em {nome}: execute refazer.py de novo.")
                break
    ensaio = situacoes(PASTA / "ensaio.csv")
    if ensaio is None or not {"confere", "falhou", "ausente"} <= set(ensaio.values()):
        falhas.append("ensaio.csv precisa mostrar as três situações: confere, falhou e ausente (teste 2).")


def conferir_varredura(falhas):
    if not (PASTA / "varrer.py").is_file():
        falhas.append("Falta varrer.py (teste 3).")
        return
    documento = "123" + ".456.789-" + "00"
    segredo = "xyz" + "987qwe"
    linhas = ["nada aqui", f"documento {documento}", "escreva para alguem" + "@exemplo.test",
              "tok" + f"en = {segredo}"]
    with tempfile.TemporaryDirectory() as temporaria:
        raiz = Path(temporaria) / "repo"
        (raiz / "sub").mkdir(parents=True)
        (raiz / "sub" / "alvo.txt").write_text("\n".join(linhas) + "\n", encoding="utf-8")
        (raiz / "limpo.csv").write_text("item;valor\ncaneta;2,50\n", encoding="utf-8")
        saida = Path(temporaria) / "saida.csv"
        tela = rodar("varrer.py", raiz, saida)
        achados = tabela(saida, ["arquivo", "linha", "tipo"])
        gravado = ler(saida) or ""
    if achados is None:
        falhas.append("varrer.py não gravou o CSV pedido (arquivo;linha;tipo) quando recebeu a pasta e a saída.")
        return
    vistos = {(simples(a["arquivo"]).replace("\\", "/").split("/")[-1], a["linha"], simples(a["tipo"]))
              for a in achados}
    for linha, tipo in (("2", "cpf"), ("3", "email"), ("4", "senha")):
        if ("alvo.txt", linha, tipo) not in vistos:
            falhas.append(f"varrer.py não achou o dado do tipo {tipo} na linha {linha} de um arquivo de ensaio.")
    if any(a == "limpo.csv" for a, _, _ in vistos):
        falhas.append("varrer.py acusou um arquivo que não tem dado pessoal nem senha.")
    if any(v in gravado + (tela or "") for v in (documento, segredo)):
        falhas.append("varrer.py copiou o valor encontrado. O relatório diz onde está, e não o que é.")
    if tabela(PASTA / "achados.csv", ["arquivo", "linha", "tipo"]) is None:
        falhas.append("Falta achados.csv: execute varrer.py sem argumentos.")


def conferir_rascunho(falhas):
    texto = ler(PASTA / "rascunho.txt") or ""
    restam = [tipo for tipo, padrao in PADROES.items() if padrao.search(texto)]
    if restam:
        falhas.append(f"rascunho.txt ainda tem: {', '.join(restam)}. Apague essas linhas e grave uma versão.")


def conferir_leia_me(falhas):
    texto = ler(PASTA / "LEIA-ME-colega.md")
    if texto is None:
        falhas.append("Falta LEIA-ME-colega.md.")
        return
    blocos = re.split(r"^## +(.*)$", texto, flags=re.M)[1:]
    secoes = {simples(t): corpo for t, corpo in zip(blocos[::2], blocos[1::2])}
    for titulo in ("O que é", "Como abrir", "Como refazer", "O que conferir à mão", "O que ainda não funciona"):
        if len(secoes.get(simples(titulo), "").split()) < 8:
            falhas.append(f"LEIA-ME-colega.md: escreva ao menos oito palavras em '{titulo}'.")
    if "refazer.py" not in secoes.get("como refazer", ""):
        falhas.append("LEIA-ME-colega.md: em 'Como refazer', diga como executar o refazer.py.")


def conferir_banca(falhas):
    texto = ler(PASTA / "banca.md")
    if texto is None:
        falhas.append("Falta banca.md.")
        return
    campos = {k: v.strip() for k, v in re.findall(r"^(\w+):[ \t]*(.*)$", texto, re.M)}
    if len(campos.get("quem_avaliou", "")) < 3:
        falhas.append("banca.md: escreva o cargo ou o papel de quem avaliou.")
    for nome in ("problema_ficou_claro", "demonstracao_funcionou", "disse_o_que_nao_funciona"):
        valor = simples(campos.get(nome, ""))
        if not re.match(r"(sim|nao)\b", valor) or len(valor.split()) < 4:
            falhas.append(f"banca.md, {nome}: comece por 'sim' ou 'não' e diga o que foi visto.")
    for nome in ("aonde_quer_chegar", "como_esta_agora", "proximo_passo"):
        if len(campos.get(nome, "").split()) < 5:
            falhas.append(f"banca.md: escreva ao menos cinco palavras em {nome}.")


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
            return [f"Grave duas versões que comecem por 'Atividade {numero_atividade:02d}:' "
                    "(a inicial e a conferida)."]
    if any((pasta / ".git").exists() for pasta in (PASTA, *PASTA.parents)):
        return [f"Ainda não há versão gravada. Grave duas versões que comecem por 'Atividade 15:'."]
    return ["A pasta não está num repositório. Copie-a para dentro do seu repositório laboratorio-ia."]


def resumo():
    obtido = situacoes(PASTA / "refazer.csv") or {}
    valores = [obtido.get(n) for n in ATIVIDADES]
    return ", ".join(f"{valores.count(s)} {s}" for s in ("confere", "falhou", "ausente"))


def main():
    falhas = []
    conferir_refazer(falhas)
    conferir_relatorios(falhas)
    conferir_varredura(falhas)
    conferir_rascunho(falhas)
    conferir_leia_me(falhas)
    conferir_banca(falhas)
    return falhas + conferir_registro(5) + conferir_versoes(15)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    falhas = main()
    print("\n".join(falhas) if falhas else
          f"Confere: o laboratório se refaz. Atividades anteriores: {resumo()}.")
    sys.exit(1 if falhas else 0)
