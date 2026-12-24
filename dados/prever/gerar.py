"""Gera os dados fictícios do capítulo "Prever, e até onde", ajusta o modelo e confere os números.

Uso: python dados/prever/gerar.py
Não usa biblioteca de aprendizado de máquina: a regressão logística é ajustada aqui mesmo.
"""
import csv
import json
import math
import random
import re
import sys
from pathlib import Path

PASTA = Path(__file__).resolve().parent
RAIZ = PASTA.parent.parent
CAP = RAIZ / "capitulos"
DESAFIO = RAIZ / "desafios" / "prever"
COLUNAS = ["meses_de_casa", "entregas_puladas", "reclamacoes", "pagamentos_atrasados", "gasto_medio"]
CUSTO_FP, CUSTO_FN = 30, 200


def gravar(caminho, colunas, linhas):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(colunas)
        w.writerows(linhas)


def br(n, casas=0):
    return f"{n:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def clientes(semente, n):
    r = random.Random(semente)
    linhas = []
    for _ in range(n):
        meses = r.randint(1, 36)
        puladas = r.choices(range(6), weights=[36, 26, 17, 11, 6, 4])[0]
        recl = r.choices(range(5), weights=[58, 24, 11, 5, 2])[0]
        atraso = r.choices(range(4), weights=[68, 20, 8, 4])[0]
        gasto = round(r.uniform(45, 180), 2)
        z = -2.55 + 0.75 * puladas + 0.8 * recl + 0.55 * atraso - 0.065 * meses
        cancelou = int(r.random() < 1 / (1 + math.exp(-z)))
        linhas.append([meses, puladas, recl, atraso, gasto, cancelou])
    return linhas


def ajustar(treino, voltas=2500, passo=0.4):
    """Regressão logística por descida do gradiente, com as colunas padronizadas."""
    k, n = len(COLUNAS), len(treino)
    media = [sum(l[j] for l in treino) / n for j in range(k)]
    desvio = [math.sqrt(sum((l[j] - media[j]) ** 2 for l in treino) / n) for j in range(k)]
    x = [[1.0] + [(l[j] - media[j]) / desvio[j] for j in range(k)] for l in treino]
    y = [l[k] for l in treino]
    peso = [0.0] * (k + 1)
    for _ in range(voltas):
        grad = [0.0] * (k + 1)
        for xi, yi in zip(x, y):
            erro = 1 / (1 + math.exp(-sum(a * b for a, b in zip(peso, xi)))) - yi
            for j in range(k + 1):
                grad[j] += erro * xi[j]
        peso = [p - passo * g / n for p, g in zip(peso, grad)]

    def prever(linha):
        z = peso[0] + sum(peso[j + 1] * (linha[j] - media[j]) / desvio[j] for j in range(k))
        return round(1 / (1 + math.exp(-z)), 3)

    return prever, peso, media, desvio


def decorador(treino):
    """Copia a resposta do cliente mais parecido do treino (vizinho mais próximo)."""
    k = len(COLUNAS)
    escala = [max(l[j] for l in treino) - min(l[j] for l in treino) or 1 for j in range(k)]

    def prever(linha):
        return min(treino, key=lambda t: sum(((t[j] - linha[j]) / escala[j]) ** 2 for j in range(k)))[k]

    return prever


def matriz(pares, limiar):
    vp = sum(1 for p, y in pares if p >= limiar and y)
    fp = sum(1 for p, y in pares if p >= limiar and not y)
    fn = sum(1 for p, y in pares if p < limiar and y)
    vn = sum(1 for p, y in pares if p < limiar and not y)
    return vp, fp, fn, vn


def custo(pares, limiar, cfp=CUSTO_FP, cfn=CUSTO_FN):
    _, fp, fn, _ = matriz(pares, limiar)
    return fp * cfp + fn * cfn


def svg_divisao(n_treino, n_teste):
    """Cada quadrado é um cliente: treino e teste."""
    r = random.Random(3)
    marca = [1] * n_teste + [0] * n_treino
    r.shuffle(marca)
    partes = []
    for i, teste in enumerate(marca):
        col, lin = i % 50, i // 50
        cor = "var(--pessoa)" if teste else "var(--maquina)"
        partes.append(f'<rect x="{20 + col * 16}" y="{10 + lin * 16}" width="13" height="13" rx="3" fill="{cor}"/>')
    partes.append(f'<rect x="850" y="44" width="34" height="34" rx="7" fill="var(--maquina)"/><text x="896" y="70" font-weight="800">{n_treino} para treinar</text>')
    partes.append('<text x="896" y="104" font-size="22">o modelo vê a resposta</text>')
    partes.append(f'<rect x="850" y="156" width="34" height="34" rx="7" fill="var(--pessoa)"/><text x="896" y="182" font-weight="800">{n_teste} para testar</text>')
    partes.append('<text x="896" y="216" font-size="22">guardados até o fim</text>')
    return ('<svg viewBox="0 0 1160 270" role="img" aria-label="800 quadrados, um por cliente: 600 de treino e 200 de teste" '
            'style="width:100%;height:auto;font-size:26px" fill="currentColor">' + "".join(partes) + "</svg>")


def svg_custo(pares, melhor):
    """Custo dos erros para cada limiar possível."""
    limiares = [i / 100 for i in range(1, 100)]
    valores = [custo(pares, t) for t in limiares]
    maximo = 10000
    X = lambda t: 110 + 980 * t
    Y = lambda c: 320 - 290 * min(c, maximo) / maximo
    partes = []
    for c in range(0, maximo + 1, 2000):
        partes.append(f'<line x1="110" y1="{Y(c):.0f}" x2="1090" y2="{Y(c):.0f}" stroke="var(--linha)"/><text x="98" y="{Y(c) + 7:.0f}" text-anchor="end" font-size="20" fill="var(--fraco)">R$ {br(c)}</text>')
    for t in (0, 0.2, 0.4, 0.6, 0.8, 1):
        partes.append(f'<text x="{X(t):.0f}" y="348" text-anchor="middle" font-size="20" fill="var(--fraco)">{br(t, 1)}</text>')
    partes.append('<text x="1090" y="376" text-anchor="end" font-size="20" fill="var(--fraco)">limiar: nota a partir da qual abordamos o cliente</text>')
    pontos = " ".join(f"{X(t):.0f},{Y(c):.0f}" for t, c in zip(limiares, valores))
    partes.append(f'<polyline points="{pontos}" fill="none" stroke="var(--maquina)" stroke-width="5"/>')
    for t, rotulo, cor, dx, dy in ((melhor, "menor custo", "var(--ok)", 14, 34), (0.5, "limiar 0,5", "var(--risco)", 14, 30)):
        c = custo(pares, t)
        partes.append(f'<circle cx="{X(t):.0f}" cy="{Y(c):.0f}" r="10" fill="{cor}"/>')
        partes.append(f'<text x="{X(t) + dx:.0f}" y="{Y(c) + dy:.0f}" font-weight="800" fill="{cor}">{rotulo}: R$ {br(c)} ({br(t, 2)})</text>')
    return ('<svg viewBox="0 0 1100 385" role="img" aria-label="Curva do custo dos erros conforme o limiar" '
            'style="width:100%;height:auto;max-height:300px;font-size:23px" fill="currentColor">' + "".join(partes) + "</svg>")


def main():
    base = clientes(semente=8, n=800)
    treino, teste = base[:600], base[600:]
    gravar(PASTA / "assinantes.csv", ["cliente", "conjunto", *COLUNAS, "cancelou"],
           [[f"A{i:03d}", "treino" if i <= 600 else "teste", *l] for i, l in enumerate(base, 1)])
    prever, peso, _, _ = ajustar(treino)
    pares = [(prever(l), l[-1]) for l in teste]
    gravar(PASTA / "teste-com-notas.csv", ["cliente", "nota", "cancelou"],
           [[f"A{i:03d}", f"{p:.3f}", y] for i, (p, y) in enumerate(pares, 601)])

    positivos = sum(y for _, y in pares)
    vp, fp, fn, vn = matriz(pares, 0.5)
    melhor = min((i / 100 for i in range(1, 100)), key=lambda t: (custo(pares, t), t))
    mvp, mfp, mfn, mvn = matriz(pares, melhor)
    teorico = CUSTO_FP / (CUSTO_FP + CUSTO_FN)
    dec = decorador(treino)
    acerto_dec_treino = 100 * sum(1 for l in treino if dec(l) == l[-1]) / len(treino)
    acerto_dec_teste = 100 * sum(1 for l in teste if dec(l) == l[-1]) / len(teste)
    ac_treino = 100 * sum(1 for l in treino if (prever(l) >= 0.5) == bool(l[-1])) / len(treino)
    pct = lambda a, b: br(100 * a / b) + "%"
    valores = {
        "clientes": br(len(base)), "treino": br(len(treino)), "teste": br(len(teste)),
        "cancelaram no total": br(sum(l[-1] for l in base)),
        "cancelaram no teste": br(positivos), "ficaram no teste": br(200 - positivos),
        "linha de base: acerto": br(100 * (200 - positivos) / 200, 1) + "%",
        "linha de base: custo": br(positivos * CUSTO_FN),
        "abordar todos: custo": br((200 - positivos) * CUSTO_FP),
        "modelo 0,5: acerto": br(100 * (vp + vn) / 200, 1) + "%",
        "vp": br(vp), "fp": br(fp), "fn": br(fn), "vn": br(vn),
        "custo 0,5": br(custo(pares, 0.5)),
        "melhor limiar": br(melhor, 2), "custo melhor": br(custo(pares, melhor)),
        "mvp": br(mvp), "mfp": br(mfp), "mfn": br(mfn), "mvn": br(mvn),
        "melhor: acerto": br(100 * (mvp + mvn) / 200, 1) + "%",
        "limiar teórico": br(teorico, 2),
        "precisão 0,5": pct(vp, vp + fp), "cobertura 0,5": pct(vp, positivos),
        "precisão melhor": pct(mvp, mvp + mfp), "cobertura melhor": pct(mvp, positivos),
        "marcados 0,5": br(vp + fp), "marcados melhor": br(mvp + mfp),
        "decorador treino": br(acerto_dec_treino) + "%", "decorador teste": br(acerto_dec_teste, 1) + "%",
        "modelo no treino": br(ac_treino, 1) + "%",
        "economia": br(positivos * CUSTO_FN - custo(pares, melhor)),
    }
    for k, v in valores.items():
        print(f"{k}: {v}")
    print("pesos:", [round(p, 2) for p in peso], "custo no limiar teórico:", custo(pares, teorico))

    (CAP / "_prever-fig-divisao.qmd").write_text("```{=html}\n" + svg_divisao(600, 200) + "\n```\n", encoding="utf-8", newline="\n")
    (CAP / "_prever-fig-custo.qmd").write_text("```{=html}\n" + svg_custo(pares, melhor) + "\n```\n", encoding="utf-8", newline="\n")
    exp = CAP / "_prever-limiar.qmd"
    if exp.exists():
        dados = json.dumps([[round(p * 1000), y] for p, y in pares], separators=(",", ":"))
        t = re.sub(r"const DADOS = .*?;\n", lambda _: f"const DADOS = {dados};\n", exp.read_text(encoding="utf-8"))
        exp.write_text(t, encoding="utf-8", newline="\n")

    # desafio: outro mês, notas do mesmo modelo, custos diferentes
    novo = clientes(semente=41, n=200)
    gravar(DESAFIO / "notas.csv", ["cliente", "nota", "cancelou"], [[f"B{i:03d}", f"{prever(l):.3f}", l[-1]] for i, l in enumerate(novo, 1)])
    pn = [(prever(l), l[-1]) for l in novo]
    for t in [i / 20 for i in range(1, 20)]:
        print("desafio", t, matriz(pn, t), custo(pn, t, 60, 150))

    capitulo = CAP / "prever.qmd"
    if capitulo.exists():
        texto = capitulo.read_text(encoding="utf-8") + "".join(f.read_text(encoding="utf-8") for f in CAP.glob("_prever-fig-*.qmd"))
        fora = {"mvn", "modelo no treino", "precisão melhor"}
        faltam = [f"{k} = {v}" for k, v in valores.items() if k not in fora and v not in texto]
        if faltam:
            sys.exit("Números que não aparecem no capítulo: " + "; ".join(faltam))
        print(f"Conferido: {len(valores) - len(fora)} números calculados aparecem em prever.qmd e nas figuras.")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
