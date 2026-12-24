"""Confere o preenchimento do mapa.csv e soma as horas por destino."""
import csv
import sys
from pathlib import Path

PASTA = Path(__file__).resolve().parent
COLUNAS = ["tarefa", "horas_semana", "repete", "regra", "dado", "custo_erro", "destino", "justificativa"]
DESTINOS = ["automatizar", "apoiar", "manter"]


def numero(texto):
    try:
        return float(str(texto).strip().replace(",", "."))
    except ValueError:
        return None


def ler():
    caminho = PASTA / "mapa.csv"
    conteudo = caminho.read_text(encoding="utf-8-sig", errors="replace")
    separador = ";" if ";" in conteudo.splitlines()[0] else ","
    return list(csv.DictReader(conteudo.splitlines(), delimiter=separador))


def main():
    if not (PASTA / "mapa.csv").exists():
        return ["Falta o arquivo mapa.csv nesta pasta."], {}
    linhas = ler()
    linhas = [l for l in linhas if not (l.get("tarefa") or "").startswith("EXEMPLO")]
    if not linhas:
        return ["Nenhuma tarefa preenchida além da linha de exemplo."], {}
    faltam = [c for c in COLUNAS if c not in linhas[0]]
    if faltam:
        return [f"Faltam colunas: {', '.join(faltam)}."], {}
    falhas, horas = [], {d: 0.0 for d in DESTINOS}
    if len(linhas) < 8:
        falhas.append(f"São {len(linhas)} tarefas. O mínimo é 8.")
    for n, linha in enumerate(linhas, 1):
        nome = f"Tarefa {n}"
        if len((linha["tarefa"] or "").split()) < 3:
            falhas.append(f"{nome}: descreva com verbo e objeto (pelo menos três palavras).")
        h = numero(linha["horas_semana"])
        if h is None or h <= 0:
            falhas.append(f"{nome}: horas_semana precisa ser um número maior que zero.")
            h = 0
        notas = {}
        for coluna in ("repete", "regra", "dado", "custo_erro"):
            v = numero(linha[coluna])
            if v not in (1, 2, 3, 4, 5):
                falhas.append(f"{nome}: {coluna} precisa ser um número inteiro de 1 a 5.")
            notas[coluna] = v or 0
        destino = (linha["destino"] or "").strip().lower()
        if destino not in DESTINOS:
            falhas.append(f"{nome}: destino deve ser automatizar, apoiar ou manter.")
            continue
        horas[destino] += h
        if destino == "automatizar" and notas["custo_erro"] >= 4:
            falhas.append(f"{nome}: erro caro (nota 4 ou 5) pede uma pessoa. Use apoiar ou manter.")
        if destino == "automatizar" and (0 < notas["regra"] <= 2 or 0 < notas["dado"] <= 2):
            falhas.append(f"{nome}: sem regra escrita ou sem dado em arquivo, ainda não dá para automatizar.")
        if len((linha["justificativa"] or "").strip()) < 20:
            falhas.append(f"{nome}: escreva a justificativa (pelo menos 20 caracteres).")
    total = sum(horas.values())
    if total > 44:
        falhas.append(f"As horas somam {total:g}. Uma semana de trabalho tem no máximo 44 h.")
    return falhas, horas


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    falhas, horas = main()
    total = sum(horas.values())
    if total:
        for destino in DESTINOS:
            print(f"{destino:12} {horas[destino]:5.1f} h  {100 * horas[destino] / total:3.0f}%")
    print("\n".join(falhas) if falhas else "Confere: o mapa está completo e coerente.")
    sys.exit(1 if falhas else 0)
