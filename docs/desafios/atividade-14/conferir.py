"""Confere a atividade 14: histórias, casos, ciclo de testes, regra, página e teste com outra pessoa."""
import contextlib
import csv
import importlib.util
import io
import math
import re
import sys
import unicodedata
from pathlib import Path

PASTA = Path(__file__).resolve().parent
sys.dont_write_bytecode = True


def simples(texto):
    """Minúsculas, sem acento e com espaços normalizados."""
    sem = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return " ".join(sem.lower().split())


def ler(nome):
    caminho = PASTA / nome
    if not caminho.is_file():
        return None
    dados = caminho.read_bytes()
    if dados[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return dados.decode("utf-16", errors="replace")
    return dados.decode("utf-8-sig", errors="replace")


def tabela(nome, colunas, falhas):
    texto = ler(nome)
    if texto is None:
        falhas.append(f"Falta o arquivo {nome}.")
        return None
    linhas = [l for l in texto.splitlines() if l.strip()]
    if not linhas:
        falhas.append(f"{nome} está vazio.")
        return None
    sep = ";" if ";" in linhas[0] else ","
    try:
        lidas = [[c.strip() for c in l] for l in csv.reader(linhas, delimiter=sep)]
    except csv.Error:
        falhas.append(f"{nome} não pôde ser lido. Grave de novo como CSV.")
        return None
    cabecalho = [simples(c) for c in lidas[0]]
    faltam = [c for c in colunas if c not in cabecalho]
    if faltam:
        falhas.append(f"{nome}: faltam as colunas {', '.join(faltam)}.")
        return None
    return [dict(zip(cabecalho, l + [""] * len(cabecalho))) for l in lidas[1:]]


def numero(texto):
    t = str(texto).strip().replace("R$", "").replace(" ", "")
    if "," in t:
        t = t.replace(".", "").replace(",", ".")
    try:
        valor = float(t)
    except ValueError:
        return None
    return valor if math.isfinite(valor) else None


def regra_certa(km, pedagio):
    """Devolve (total, campos recusados), conforme processo.txt."""
    k, p = numero(km), numero(pedagio)
    recusados = []
    if k is None or k <= 0 or k > 800:
        recusados.append("km")
    if p is None or p < 0:
        recusados.append("pedagio")
    return (None if recusados else round(k * 1.2 + p, 2)), recusados


def conferir_historias(falhas):
    linhas = tabela("historias.csv", ["id", "versao", "historia", "criterio"], falhas)
    if linhas is None:
        return
    boas = {"1": False, "2": False}
    for linha in linhas:
        ident = linha["id"] or "?"
        if not re.match(r"como .+, quero .+, para .+", simples(linha["historia"])):
            falhas.append(f"historias.csv, {ident}: use 'Como [cargo], quero [ação], para [resultado]'.")
        elif len(linha["criterio"].split()) < 6:
            falhas.append(f"historias.csv, {ident}: o critério de aceite precisa de seis palavras ou mais.")
        else:
            boas[linha["versao"]] = True
    if len(linhas) < 2:
        falhas.append("historias.csv: escreva a história da versão 1 e a da versão 2.")


def conferir_casos(falhas):
    linhas = tabela("casos.csv", ["id", "versao", "km", "pedagio", "esperado", "aprovacao"], falhas)
    if linhas is None:
        return []
    casos, vistos, cobertura = [], set(), set()
    for linha in linhas:
        ident, versao = linha["id"].upper(), linha["versao"]
        if not re.fullmatch(r"[A-Z]\d+", ident) or ident in vistos or versao not in ("1", "2"):
            falhas.append(f"casos.csv, {ident or '?'}: cada linha tem um id diferente (C01, C02...) e versao 1 ou 2.")
            continue
        vistos.add(ident)
        total, recusados = regra_certa(linha["km"], linha["pedagio"])
        esperado, aprovacao = simples(linha["esperado"]), simples(linha["aprovacao"])
        casos.append((ident, versao, aprovacao))
        if recusados:
            campo = esperado.replace("recusa", "").strip().replace("quilometros", "km")
            if not esperado.startswith("recusa") or campo not in recusados:
                falhas.append(f"casos.csv, {ident}: pela regra, o esperado é 'recusa {recusados[0]}'.")
        else:
            escrito = numero(esperado)
            if escrito is None or abs(escrito - total) > 0.005:
                falhas.append(f"casos.csv, {ident}: o total esperado não confere. Refaça km x 1,20 + pedágio.")
            if versao == "2" and aprovacao != ("sim" if total > 300 else "nao"):
                falhas.append(f"casos.csv, {ident}: confira a coluna aprovacao (acima de R$ 300,00 é 'sim').")
        km, pedagio = linha["km"].strip(), linha["pedagio"].strip()
        if versao == "1":
            if not km or not pedagio:
                cobertura.add("um campo em branco")
            if any(t and numero(t) is None for t in (km, pedagio)):
                cobertura.add("texto no lugar de número")
            if numero(km) == 0:
                cobertura.add("quilômetros zero")
            if (numero(km) or 0) > 800:
                cobertura.add("mais de 800 km")
            if not recusados and numero(pedagio) == 0:
                cobertura.add("pedágio zero aceito")
        elif not recusados:
            cobertura.add("versão 2 acima de R$ 300,00" if total > 300 else "versão 2 até R$ 300,00")
    faltam = [c for c in ("um campo em branco", "texto no lugar de número", "quilômetros zero", "mais de 800 km",
                          "pedágio zero aceito", "versão 2 acima de R$ 300,00", "versão 2 até R$ 300,00")
              if c not in cobertura]
    if faltam:
        falhas.append("casos.csv: falta caso para: " + "; ".join(faltam) + ".")
    return casos


def resultados(nome, falhas):
    texto = ler(nome)
    if texto is None:
        falhas.append(f"Falta {nome}: execute testar.py {nome} no momento do teste correspondente.")
        return None
    achados = {}
    for linha in texto.splitlines():
        marca = re.search(r"\b(PASSOU|FALHOU)\b", linha, re.I)
        if marca:
            for ident in re.findall(r"\b[A-Z]\d+\b", linha.upper()):
                achados.setdefault(ident, marca.group(1).upper())
    return achados


def conferir_ciclo(casos, falhas):
    antes = resultados("antes.txt", falhas)
    if antes is not None and casos:
        if any(antes.get(i) != "FALHOU" for i, _, _ in casos):
            falhas.append("antes.txt precisa mostrar todos os casos com FALHOU: rode o teste antes de existir regra.py.")
    v1 = resultados("v1.txt", falhas)
    if v1 is not None and any(v1.get(i) != "PASSOU" for i, v, _ in casos if v == "1"):
        falhas.append("v1.txt: algum caso da versão 1 não passou. Corrija regra.py e rode testar.py v1.txt de novo.")
    v2 = resultados("v2.txt", falhas)
    if v2 is not None and any(v2.get(i) != "PASSOU" for i, _, _ in casos):
        falhas.append("v2.txt: todos os casos, das duas versões, precisam passar.")


def conferir_regra(falhas):
    caminho = PASTA / "regra.py"
    if not caminho.is_file():
        falhas.append("Falta regra.py, com a função calcular.")
        return
    entradas = [("80", "0"), ("100", "12,50"), ("250", "18,40"), ("235", "18"), ("236", "18"), ("800", "0"),
                ("801", "0"), ("1", "0"), ("0", "10"), ("-5", "0"), ("", "10"), ("onze", "0"), ("100", ""),
                ("100", "-1")]
    entrada_antiga, sys.stdin = sys.stdin, io.StringIO()
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            especificacao = importlib.util.spec_from_file_location("regra_do_estudante", caminho)
            modulo = importlib.util.module_from_spec(especificacao)
            especificacao.loader.exec_module(modulo)
            saidas = [(e, modulo.calcular(*e)) for e in entradas]
        for (km, pedagio), saida in saidas:
            total, recusados = regra_certa(km, pedagio)
            caso = f"km '{km}' e pedágio '{pedagio}'"
            if recusados:
                mensagem = simples(saida["mensagem"])
                nomes = {"km": ("quilometr", "km"), "pedagio": ("pedagio",)}
                if saida["ok"]:
                    falhas.append(f"regra.py aceitou {caso}. A regra manda recusar.")
                elif not any(n in mensagem for r in recusados for n in nomes[r]):
                    falhas.append(f"regra.py: para {caso}, a mensagem não diz qual campo está errado.")
            elif not saida["ok"]:
                falhas.append(f"regra.py recusou {caso}. A regra manda aceitar.")
            elif abs(float(saida["total"]) - total) > 0.005:
                falhas.append(f"regra.py: o total de {caso} não confere.")
            elif bool(saida["precisa_aprovacao"]) != (total > 300):
                falhas.append(f"regra.py: para {caso}, a marca de aprovação do gestor não confere.")
    except BaseException as erro:
        falhas.append(f"regra.py não pôde ser testado ({type(erro).__name__}). Peça ao agente para manter só a "
                      "função calcular(km, pedagio), devolvendo ok, total, precisa_aprovacao e mensagem.")
    finally:
        sys.stdin = entrada_antiga


def conferir_pagina(falhas):
    texto = ler("produto.py")
    if texto is None:
        falhas.append("Falta produto.py, que abre a página no navegador.")
        return
    importa = re.search(r"^\s*(from\s+regra\s+import|import\s+regra)\b", texto, re.M)
    carrega = "regra.py" in texto and "exec_module" in texto  # também vale carregar o arquivo pelo caminho
    if not (importa or carrega) or re.search(r"^\s*def\s+calcular\b", texto, re.M):
        falhas.append("produto.py precisa usar a função de regra.py, sem repetir a regra.")
    if "127.0.0.1" not in texto or "0.0.0.0" in texto:
        falhas.append("produto.py: a página deve atender só este computador (endereço 127.0.0.1).")


def conferir_teste(falhas):
    texto = ler("teste.md")
    if texto is None:
        falhas.append("Falta teste.md.")
        return
    campos = {k: v.strip() for k, v in re.findall(r"^(\w+):[ \t]*(.*)$", texto, re.M)}
    vazios = [n for n in ("quem_testou", "tarefa_dada", "tempo_ate_concluir", "dado_errado_digitado",
                          "o_que_a_pagina_mostrou") if not campos.get(n)]
    if vazios:
        falhas.append(f"teste.md: preencha {', '.join(vazios)}.")
    achados = re.findall(r"^achado:[ \t]*(.+)\|[ \t]*([^|\n]+?)[ \t.]*$", texto, re.M)
    if not any(simples(c) in ("bloqueio", "incomodo") and "descreva o problema" not in a for a, c in achados):
        falhas.append("teste.md: registre ao menos um achado, terminado em '| bloqueio' ou '| incomodo'.")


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
        return [f"Ainda não há versão gravada. Grave duas versões que comecem por 'Atividade 14:'."]
    return ["A pasta não está num repositório. Copie-a para dentro do seu repositório laboratorio-ia."]


def main():
    falhas = []
    conferir_historias(falhas)
    casos = conferir_casos(falhas)
    conferir_ciclo(casos, falhas)
    conferir_regra(falhas)
    conferir_pagina(falhas)
    conferir_teste(falhas)
    return falhas + conferir_registro(5) + conferir_versoes(14)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    falhas = main()
    print("\n".join(falhas) if falhas else
          "Confere: os casos foram escritos antes, as duas versões passam e a regra recusa o dado errado.")
    sys.exit(1 if falhas else 0)
