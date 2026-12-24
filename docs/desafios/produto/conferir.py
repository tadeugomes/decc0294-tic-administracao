"""Confere a ficha, o backlog, o registro do teste e a existência da página do desafio."""
import csv
import re
import sys
import unicodedata
from pathlib import Path

PASTA = Path(__file__).resolve().parent
GRUPOS = ("os gestores", "a equipe", "o setor", "todos", "usuarios", "os servidores", "a empresa", "clientes")
LIMITE = 8


def simples(texto):
    sem = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return " ".join(sem.lower().split())


def ler(nome, falhas):
    caminho = PASTA / nome
    if not caminho.exists():
        falhas.append(f"Falta o arquivo {nome}.")
        return ""
    return caminho.read_text(encoding="utf-8-sig")


def campos(texto):
    return {k: v.strip() for k, v in re.findall(r"^(\w+):[ \t]*(.*)$", texto, re.M)}


def ficha(falhas):
    c = campos(ler("ficha.md", falhas))
    for nome in ("usuario_cargo", "quem_faria_na_ausencia", "sinal_de_que_funcionou", "fica_de_fora"):
        if len(c.get(nome, "")) < 4:
            falhas.append(f"ficha.md: preencha {nome}.")
    if simples(c.get("usuario_cargo", "")) in GRUPOS:
        falhas.append("ficha.md: o usuário é um grupo. Escreva um cargo.")
    if len([p for p in c.get("passos_hoje", "").split("/") if p.strip()]) < 3:
        falhas.append("ficha.md: descreva ao menos três passos de hoje, separados por barra.")
    for nome in ("minutos_por_execucao", "vezes_por_mes"):
        if not re.fullmatch(r"\d+([.,]\d+)?", c.get(nome, "")):
            falhas.append(f"ficha.md: {nome} precisa ser um número.")


def backlog(falhas):
    linhas = list(csv.DictReader(ler("backlog.csv", falhas).splitlines(), delimiter=";"))
    if not 5 <= len(linhas) <= 10:
        falhas.append(f"backlog.csv: escreva de cinco a dez histórias (há {len(linhas)}).")
    esforco_v1, na_v1 = 0, 0
    for linha in linhas:
        ident = (linha.get("id") or "?").strip()
        if linha.get(None) or any(linha.get(k) is None for k in ("historia", "criterio", "valor", "esforco", "versao_1")):
            falhas.append(f"backlog.csv, {ident}: são seis campos separados por ponto e vírgula.")
            continue
        h = simples(linha["historia"])
        if not re.match(r"como .+, quero .+, para .+", h):
            falhas.append(f"backlog.csv, {ident}: use 'Como [cargo], quero [ação], para [resultado]'.")
        criterio = linha["criterio"].strip()
        if len(criterio.split()) < 6 or simples(criterio) in ("funcionar bem", "ficar bom"):
            falhas.append(f"backlog.csv, {ident}: o critério precisa de uma condição observável, com seis palavras ou mais.")
        notas = [linha["valor"].strip(), linha["esforco"].strip()]
        if not all(n.isdigit() and 1 <= int(n) <= 8 for n in notas):
            falhas.append(f"backlog.csv, {ident}: valor e esforço vão de 1 a 8.")
            continue
        if simples(linha["versao_1"]) == "sim":
            na_v1 += 1
            esforco_v1 += int(notas[1])
    if linhas and not na_v1:
        falhas.append("backlog.csv: marque 'sim' em versao_1 nas histórias da primeira versão.")
    if esforco_v1 > LIMITE:
        falhas.append(f"backlog.csv: a versão 1 soma esforço {esforco_v1}. O limite é {LIMITE}.")


def teste(falhas):
    texto = ler("teste.md", falhas)
    c = campos(texto)
    for nome in ("quem_testou", "tarefa_dada", "tempo_ate_concluir", "dado_errado_digitado", "o_que_a_pagina_mostrou"):
        if len(c.get(nome, "")) < 1:
            falhas.append(f"teste.md: preencha {nome}.")
    achados = re.findall(r"^achado:[ \t]*(.+)\|[ \t]*(\w+)[ \t]*$", texto, re.M)
    validos = [a for a, classe in achados if simples(classe) in ("bloqueio", "incomodo") and "descreva o problema" not in a]
    if not validos:
        falhas.append("teste.md: registre ao menos um achado, terminado em '| bloqueio' ou '| incomodo'.")


def pagina(falhas):
    html = ler("produto.html", falhas)
    if not html:
        return
    if not re.search(r"<input|<textarea|<select", html, re.I):
        falhas.append("produto.html: a página não tem campo para o usuário preencher.")
    if re.search(r"<(script|link|img)[^>]+(src|href)=[\"']https?://", html, re.I):
        falhas.append("produto.html: a página depende da internet. Deixe tudo dentro do arquivo.")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    falhas = []
    for parte in (ficha, backlog, teste, pagina):
        parte(falhas)
    print("\n".join(falhas) if falhas else "Confere. Falta a parte que o programa não vê: abrir a página diante de outra pessoa.")
    sys.exit(1 if falhas else 0)
