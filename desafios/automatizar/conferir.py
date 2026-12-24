"""Confere a fila, o desenho do fluxo e o custo mensal do desafio."""
import csv
import re
import sys
from pathlib import Path

PASTA = Path(__file__).resolve().parent


def numero(texto):
    t = re.sub(r"[^\d,.]", "", str(texto))
    if "," in t:
        t = t.replace(".", "").replace(",", ".")
    try:
        return round(float(t), 2)
    except ValueError:
        return None


def ler(nome, colunas):
    caminho = PASTA / nome
    if not caminho.exists():
        return None, f"Falta o arquivo {nome} nesta pasta."
    texto = caminho.read_text(encoding="utf-8-sig").strip().splitlines()
    if not texto:
        return None, f"O {nome} está vazio."
    separador = ";" if ";" in texto[0] else ","
    linhas = list(csv.DictReader(texto, delimiter=separador))
    if not linhas or any(c not in linhas[0] for c in colunas):
        return None, f"O {nome} precisa das colunas {', '.join(colunas)}."
    return linhas, None


def limpo(v):
    return (v or "").strip().lower().replace("ã", "a").replace("ç", "c")


def conferir_fila():
    fila, erro = ler("fila.csv", ["id", "destino"])
    if erro:
        return [erro]
    pedidos, _ = ler("pedidos.csv", ["id", "tipo", "valor", "reembolsos_anteriores"])
    certo = {}
    for p in pedidos:
        aprova = p["tipo"] == "reembolso" and (numero(p["valor"]) > 100 or int(p["reembolsos_anteriores"]) >= 2)
        certo[p["id"]] = "aprovacao" if aprova else "rascunho"
    dado = {l["id"].strip().upper(): limpo(l["destino"]) for l in fila}
    falhas = [f"{i}: destino diferente do que a regra manda." for i, d in certo.items() if i in dado and dado[i] != d]
    falhas += [f"{i}: falta na fila.csv." for i in certo if i not in dado]
    return falhas


def conferir_fluxo():
    fluxo, erro = ler("fluxo.csv", ["ordem", "passo", "quem", "irreversivel"])
    if erro:
        return [erro]
    try:
        fluxo.sort(key=lambda l: int(l["ordem"]))
    except ValueError:
        return ["fluxo.csv: a coluna ordem precisa ser um número."]
    falhas, aprovado, irreversiveis = [], False, 0
    for l in fluxo:
        quem = limpo(l["quem"])
        if quem not in ("programa", "modelo", "pessoa"):
            falhas.append(f"Passo {l['ordem']}: 'quem' deve ser programa, modelo ou pessoa.")
        if "aprov" in limpo(l["passo"]):
            if quem != "pessoa":
                falhas.append(f"Passo {l['ordem']}: a aprovação precisa ser de uma pessoa.")
            else:
                aprovado = True
        if limpo(l["irreversivel"]) == "sim":
            irreversiveis += 1
            if not aprovado:
                falhas.append(f"Passo {l['ordem']}: ação irreversível sem aprovação antes.")
    if irreversiveis < 2:
        falhas.append("Há dois passos irreversíveis neste fluxo: pagar e enviar. Marque os dois.")
    return falhas


def conferir_custo():
    custo, erro = ler("custo.csv", ["modelo", "custo_mensal"])
    if erro:
        return [erro]
    certo = {}
    for nome, entrada, saida in (("pequeno", 5, 30), ("grande", 25, 150)):
        certo[nome] = round(800 * (2000 * entrada + 400 * saida) / 1_000_000, 2)
    dado = {}
    for l in custo:
        for nome in certo:
            if nome in limpo(l["modelo"]):
                dado[nome] = numero(l["custo_mensal"])
    return [f"Custo do modelo {n}: não confere. Refaça a conta de entrada e de saída." for n in certo
            if dado.get(n) != certo[n]]


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    falhas = conferir_fila() + conferir_fluxo() + conferir_custo()
    print("\n".join(falhas) if falhas else "Confere: fila, fluxo e custo estão certos.")
    sys.exit(1 if falhas else 0)
