"""Confere a matriz.csv e a devolutiva.md do desafio: refaz a soma e o teste de sensibilidade."""
import csv
import re
import sys
import unicodedata
from pathlib import Path

PASTA = Path(__file__).resolve().parent
PROPOSTAS = ["X", "Y", "Z"]
COLUNAS = ["criterio", "peso", "escala", "proposta", "nota", "evidencia"]


def simples(texto):
    """Minúsculas, sem acento e com espaços normalizados, para comparar textos."""
    sem = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return " ".join(sem.lower().split())


def numero(texto):
    try:
        return float(str(texto).strip().replace(",", "."))
    except ValueError:
        return None


def ler_matriz(falhas):
    caminho = PASTA / "matriz.csv"
    if not caminho.exists():
        falhas.append("Falta o arquivo matriz.csv.")
        return {}
    linhas = list(csv.DictReader(caminho.read_text(encoding="utf-8-sig").splitlines(), delimiter=";"))
    if not linhas or any(c not in linhas[0] for c in COLUNAS):
        falhas.append("A matriz.csv precisa do cabeçalho " + ";".join(COLUNAS) + " e das linhas preenchidas.")
        return {}
    fonte = simples((PASTA / "propostas.txt").read_text(encoding="utf-8"))
    criterios = {}
    for n, linha in enumerate(linhas, 2):
        if linha.get(None) or any(linha[c] is None for c in COLUNAS):
            falhas.append(f"Linha {n}: são seis campos. Não use ponto e vírgula dentro da escala ou da evidência.")
            continue
        nome = (linha["criterio"] or "").strip()
        proposta = (linha["proposta"] or "").strip().upper()[-1:]
        peso, nota = numero(linha["peso"]), numero(linha["nota"])
        if not nome or proposta not in PROPOSTAS or peso is None:
            falhas.append(f"Linha {n}: informe critério, peso e proposta (X, Y ou Z).")
            continue
        c = criterios.setdefault(simples(nome), {"nome": nome, "peso": peso, "notas": {}})
        if c["peso"] != peso:
            falhas.append(f"Linha {n}: o critério '{nome}' aparece com dois pesos diferentes.")
        if len((linha["escala"] or "").strip()) < 10:
            falhas.append(f"Linha {n}: escreva a escala do critério '{nome}'.")
        if nota is None or not 0 <= nota <= 10:
            falhas.append(f"Linha {n}: a nota precisa estar entre 0 e 10.")
            continue
        evidencia = simples(linha["evidencia"] or "")
        if len(evidencia) < 6 or evidencia not in fonte:
            falhas.append(f"Linha {n}: a evidência precisa ser um trecho copiado de propostas.txt.")
        c["notas"][proposta] = nota
    if not 3 <= len(criterios) <= 4:
        falhas.append(f"Use de três a quatro critérios (há {len(criterios)}).")
    soma = sum(c["peso"] for c in criterios.values())
    if abs(soma - 100) > 0.01:
        falhas.append(f"Os pesos somam {soma:g}, e não 100.")
    for c in criterios.values():
        faltam = [p for p in PROPOSTAS if p not in c["notas"]]
        if faltam:
            falhas.append(f"Critério '{c['nome']}': falta a nota de {', '.join(faltam)}.")
    return criterios


def totais(criterios, pesos):
    return {p: sum(pesos[k] * c["notas"][p] for k, c in criterios.items()) / 100 for p in PROPOSTAS}


def vencedora(valores):
    return max(valores, key=valores.get)


def sensibilidade(criterios):
    """Move o maior peso 20 pontos para cima e para baixo e redistribui os demais."""
    pesos = {k: c["peso"] for k, c in criterios.items()}
    maior = max(pesos, key=pesos.get)
    base = vencedora(totais(criterios, pesos))
    resto = 100 - pesos[maior]
    for delta in (-20, 20):
        novo = min(100, max(0, pesos[maior] + delta))
        outros = {k: (p * (100 - novo) / resto if resto else 0) for k, p in pesos.items()}
        outros[maior] = novo
        if vencedora(totais(criterios, outros)) != base:
            return True, criterios[maior]["nome"]
    return False, criterios[maior]["nome"]


def main():
    falhas = []
    criterios = ler_matriz(falhas)
    if falhas:
        return falhas, ""
    valores = totais(criterios, {k: c["peso"] for k, c in criterios.items()})
    melhor = vencedora(valores)
    muda, nome_maior = sensibilidade(criterios)

    caminho = PASTA / "devolutiva.md"
    if not caminho.exists():
        return ["Falta o arquivo devolutiva.md."], ""
    campos = dict(re.findall(r"^(\w+):[ \t]*(.*)$", caminho.read_text(encoding="utf-8-sig"), re.M))
    for nome in ("recomendacao", "criterio_que_sustenta", "quem_fixou_os_pesos", "cargo_de_quem_assina",
                 "uso_de_ferramenta"):
        if len(campos.get(nome, "").strip()) < 4:
            falhas.append(f"devolutiva.md: preencha o campo {nome}.")
    if not re.search(rf"\bproposta {melhor.lower()}\b", simples(campos.get("recomendacao", ""))):
        falhas.append("devolutiva.md: a recomendação não cita a proposta que vence pela sua matriz "
                      "(escreva, por exemplo, 'Proposta X').")
    nota = numero(campos.get("nota_da_vencedora", ""))
    if nota is None or abs(nota - valores[melhor]) > 0.006:
        falhas.append("devolutiva.md: nota_da_vencedora não confere com a soma ponderada.")
    dito = simples(campos.get("sensibilidade", ""))
    esperado = "muda" if muda else "nao muda"
    if not dito.startswith(esperado):
        falhas.append(f"devolutiva.md: mova o peso de '{nome_maior}' 20 pontos para cima e para baixo. "
                      "Comece o campo sensibilidade por 'muda' ou 'nao muda', conforme o resultado.")
    resumo = " · ".join(f"{p}: {v:.2f}".replace(".", ",") for p, v in valores.items())
    return falhas, resumo


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    falhas, resumo = main()
    print("\n".join(falhas) if falhas else f"Confere. {resumo}")
    sys.exit(1 if falhas else 0)
