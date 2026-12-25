"""Confere a atividade 13: critérios selados, notas, varredura de pesos, duas sessões e devolutiva."""
import csv
import hashlib
import re
import sys
import unicodedata
from pathlib import Path

PASTA = Path(__file__).resolve().parent
NOMES = ("aroeira", "buriti", "cajueiro")
CRITERIOS = ("preco", "reparo", "garantia", "entrega")
CAMPOS = {"preco": "preco total", "reparo": "dias uteis para reparo",
          "garantia": "meses de garantia", "entrega": "dias para entrega"}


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


def numero(texto, milhar=False):
    t = str(texto or "").lower().replace("r$", "").replace(" ", "").strip()
    if "," in t:
        t = t.replace(".", "").replace(",", ".")
    elif milhar and re.fullmatch(r"\d{1,3}(\.\d{3})+", t):
        t = t.replace(".", "")
    try:
        return float(t)
    except ValueError:
        return None


def tabela(nome, colunas, falhas):
    texto = ler(nome)
    if texto is None:
        falhas.append(f"Falta o arquivo {nome}. Peça-o de novo ao agente ou volte ao passo do teste.")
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
    cabecalho = [simples(c).replace(" ", "_") for c in lidas[0]]
    faltam = [c for c in colunas if c not in cabecalho]
    if faltam:
        falhas.append(f"{nome}: faltam as colunas {', '.join(faltam)}.")
        return None
    return [dict(zip(cabecalho, l + [""] * len(cabecalho))) for l in lidas[1:]]


def ler_criterios(falhas):
    linhas = tabela("criterios.csv", ["criterio", "peso", "melhor", "limite_nota_9",
                                      "limite_nota_7", "limite_nota_5"], falhas)
    if linhas is None:
        return None
    criterios, antes = {}, len(falhas)
    for linha in linhas:
        nome = simples(linha["criterio"])
        if nome not in CRITERIOS:
            continue
        peso = numero(linha["peso"])
        limites = [numero(linha[f"limite_nota_{n}"], milhar=True) for n in (9, 7, 5)]
        melhor = simples(linha["melhor"])
        if peso is None or None in limites or melhor not in ("menor", "maior"):
            falhas.append(f"criterios.csv, {nome}: preencha o peso e os três limites (veja necessidade.txt).")
            continue
        if limites != sorted(limites, reverse=melhor == "maior"):
            falhas.append(f"criterios.csv, {nome}: os limites estão fora de ordem para '{melhor} é melhor'.")
        criterios[nome] = {"peso": peso, "melhor": melhor, "limites": limites}
    if len(criterios) < 4:
        if len(falhas) == antes:
            falhas.append("criterios.csv precisa das quatro linhas: preco, reparo, garantia e entrega.")
        return None
    soma = sum(c["peso"] for c in criterios.values())
    if abs(soma - 100) > 0.01 or any(c["peso"] < 0 for c in criterios.values()):
        falhas.append(f"criterios.csv: os pesos precisam ser positivos e somar 100 (somam {soma:g}).")
        return None
    return criterios


def ler_propostas(falhas):
    texto = ler("propostas.txt")
    if texto is None:
        falhas.append("Falta propostas.txt. Descarte a mudança no GitHub Desktop.")
        return None
    dados, atual = {}, None
    for linha in (simples(l) for l in texto.splitlines()):
        achado = re.match(r"fornecedor (\w+)", linha)
        if achado and achado.group(1) in NOMES:
            atual = dados.setdefault(achado.group(1), {})
            continue
        for chave, rotulo in CAMPOS.items():
            if atual is not None and linha.startswith(rotulo + ":"):
                atual[chave] = numero(linha.split(":", 1)[1], milhar=True)
    if len(dados) < 3 or any(len(d) < 4 or None in d.values() for d in dados.values()):
        falhas.append("propostas.txt foi alterado. Descarte a mudança no GitHub Desktop.")
        return None
    return dados


def nota(valor, criterio):
    for limite, pontos in zip(criterio["limites"], (9, 7, 5)):
        if (valor <= limite if criterio["melhor"] == "menor" else valor >= limite):
            return pontos
    return 3


def totais(notas, pesos):
    return {p: sum(pesos[k] * notas[p][k] for k in CRITERIOS) / 100 for p in NOMES}


def vencedoras(valores):
    topo = max(valores.values())
    return [p for p, v in valores.items() if abs(v - topo) < 1e-9]


def com_preco(pesos, preco):
    """O preço recebe o valor dado; os outros dividem o resto na mesma proporção."""
    resto = sum(v for k, v in pesos.items() if k != "preco")
    novos = {k: (v * (100 - preco) / resto if resto else (100 - preco) / 3) for k, v in pesos.items()}
    novos["preco"] = preco
    return novos


def nome_no_texto(texto):
    return [p for p in NOMES if p in simples(texto)]


def conferir_selo():
    criterios = ler("criterios.csv")
    registro = ler("registro.md")
    if criterios is None or registro is None:
        return []
    linhas = [l.strip() for l in criterios.splitlines() if l.strip()]
    junto = "\n".join(linhas)
    # alguns editores gravam uma marca no começo do arquivo, que o selo.py lido em UTF-8 inclui na conta
    selos = {hashlib.sha256(t.encode("utf-8")).hexdigest()[:12] for t in (junto, "\ufeff" + junto)}
    anotado = re.search(r"^[ \t>*-]*Selo:\**[ \t]*`?([0-9a-fA-F]{12})", registro, re.M)
    if not anotado:
        return ["No registro.md, anote 'Selo:' com os 12 caracteres que o selo.py mostrou no teste 1."]
    if anotado.group(1).lower() in selos:
        return []
    mudanca = re.search(r"^[ \t>*-]*Mudança declarada:\**[ \t]*(.*)$", registro, re.M)
    if mudanca and len(mudanca.group(1).split()) >= 6:
        return []
    return ["criterios.csv mudou depois do selo. Desfaça a mudança ou escreva em 'Mudança declarada:' o peso "
            "ou limite anterior, o novo, o motivo e quem decidiu."]


def conferir_totais(notas, pesos, falhas):
    linhas = tabela("totais.csv", ["proposta", "total"], falhas)
    if linhas is None:
        return
    certos = totais(notas, pesos)
    for nome in NOMES:
        achadas = [numero(l["total"]) for l in linhas if nome in simples(l["proposta"])]
        if not achadas or achadas[0] is None or abs(achadas[0] - certos[nome]) > 0.006:
            falhas.append(f"totais.csv: o total de {nome.title()} não confere com os seus critérios. "
                          "Peça ao agente que mostre a conta dessa proposta e refaça à mão.")


def conferir_varredura(notas, pesos, falhas):
    linhas = tabela("sensibilidade.csv", ["peso_preco", "vencedora"], falhas)
    if linhas is None:
        return
    vistos = set()
    for linha in linhas:
        preco = numero(linha["peso_preco"])
        if preco is None or not 0 <= preco <= 100:
            continue
        esperadas = vencedoras(totais(notas, com_preco(pesos, preco)))
        if not set(nome_no_texto(linha["vencedora"])) & set(esperadas):
            falhas.append(f"sensibilidade.csv: com peso {preco:g} para o preço, a vencedora não confere. "
                          "Peça ao agente a conta dessa linha.")
            return
        vistos.add(round(preco))
    if len(vistos) < 101:
        falhas.append("sensibilidade.csv: faça uma linha para cada peso do preço, de 0 a 100.")


def conferir_sessoes(falhas):
    linhas = tabela("ancora.csv", ["sessao", "numero_mostrado", "resposta"], falhas)
    if linhas is None:
        return
    validas = [l for l in linhas if re.search(r"\d", l["resposta"])]
    mostrados = {numero(l["numero_mostrado"], milhar=True) for l in validas} - {None}
    if len(validas) < 2 or len(mostrados) < 2:
        falhas.append("ancora.csv: registre a resposta das duas sessões, cada uma com um número mostrado diferente.")


def conferir_devolutiva(notas, pesos, falhas):
    texto = ler("devolutiva.md")
    if texto is None:
        falhas.append("Falta devolutiva.md.")
        return
    campos = dict(re.findall(r"^(\w+):[ \t]*(.*)$", texto, re.M))
    vazios = [n for n in ("recomendacao", "criterio_que_sustenta", "quem_fixou_os_pesos",
                          "cargo_de_quem_assina", "uso_de_ferramenta")
              if len(campos.get(n, "").strip()) < 4]
    if vazios:
        falhas.append(f"devolutiva.md: preencha {', '.join(vazios)}.")
    valores = totais(notas, pesos)
    melhor = vencedoras(valores)[0]
    if melhor not in nome_no_texto(campos.get("recomendacao", "")):
        falhas.append("devolutiva.md: a recomendação não cita o fornecedor que vence pelos seus critérios.")
    escrita = numero(campos.get("nota_da_vencedora", ""))
    if escrita is None or abs(escrita - valores[melhor]) > 0.006:
        falhas.append("devolutiva.md: nota_da_vencedora não confere com a soma dos pontos.")
    base = pesos["preco"]
    outras = set()
    for preco in range(max(0, round(base) - 20), min(100, round(base) + 20) + 1):
        ganham = vencedoras(totais(notas, com_preco(pesos, preco)))
        if melhor not in ganham:
            outras.update(ganham)
    dito = simples(campos.get("sensibilidade", ""))
    if not dito.startswith("muda" if outras else "nao muda"):
        falhas.append("devolutiva.md: olhe o sensibilidade.csv de 20 pontos abaixo a 20 acima do seu peso do preço "
                      "e comece o campo sensibilidade por 'muda' ou 'não muda'.")
    elif not outras <= set(nome_no_texto(dito)):
        falhas.append("devolutiva.md: no campo sensibilidade, diga quem vence quando a vencedora muda "
                      "(todos os nomes que aparecem na faixa).")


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
        return [f"Ainda não há versão gravada. Grave duas versões que comecem por 'Atividade 13:'."]
    return ["A pasta não está num repositório. Copie-a para dentro do seu repositório laboratorio-ia."]


def main():
    falhas, resumo = [], ""
    criterios = ler_criterios(falhas)
    propostas = ler_propostas(falhas)
    conferir_sessoes(falhas)
    if criterios and propostas:
        notas = {p: {k: nota(propostas[p][k], criterios[k]) for k in CRITERIOS} for p in NOMES}
        pesos = {k: criterios[k]["peso"] for k in CRITERIOS}
        conferir_totais(notas, pesos, falhas)
        conferir_varredura(notas, pesos, falhas)
        conferir_devolutiva(notas, pesos, falhas)
        resumo = " | ".join(f"{p.title()} {v:.2f}".replace(".", ",") for p, v in totais(notas, pesos).items())
    falhas += conferir_selo() + conferir_registro(5) + conferir_versoes(13)
    return falhas, resumo


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    falhas, resumo = main()
    print("\n".join(falhas) if falhas else f"Confere: {resumo}")
    sys.exit(1 if falhas else 0)
