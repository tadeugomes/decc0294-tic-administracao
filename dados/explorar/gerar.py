"""Gera os dados fictícios do capítulo "Explorar e mostrar", as figuras e confere os números.

Uso: python dados/explorar/gerar.py
"""
import csv
import json
import random
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

PASTA = Path(__file__).resolve().parent
RAIZ = PASTA.parent.parent
CAP = RAIZ / "capitulos"
DESAFIO = RAIZ / "desafios" / "explorar"
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def gravar(caminho, colunas, linhas):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(colunas)
        w.writerows(linhas)


def br(n, casas=0):
    return f"{n:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def quartis(v):
    return statistics.quantiles(v, n=4, method="inclusive")


def entregas():
    r = random.Random(11)
    norte = [2] * 8 + [3] * 18 + [4] * 8 + [12, 14, 17, 19, 24, 30]
    sul = [4] * 12 + [5] * 16 + [6] * 11 + [8]
    r.shuffle(norte)
    r.shuffle(sul)
    return norte, sul


def mensal():
    vendas = [502, 500, 505, 504, 509, 508, 511, 514, 512, 517, 519, 521]
    anuncios = [20, 19, 21, 22, 23, 23, 25, 27, 26, 29, 31, 32]
    return vendas, anuncios


def svg_pontos(series, rotulos):
    """Um ponto por entrega, empilhados por número de dias, com média e mediana marcadas."""
    x0, passo, raio = 190, 29, 6.2
    partes = []
    for i, (nome, v) in enumerate(zip(rotulos, series)):
        base = 222 + i * 230
        cor = "var(--maquina)" if i == 0 else "var(--ok)"
        partes.append(f'<line x1="{x0}" y1="{base + 8}" x2="{x0 + 31 * passo}" y2="{base + 8}" stroke="var(--linha)" stroke-width="2"/>')
        partes.append(f'<text x="20" y="{base - 30}" font-weight="800">{nome}</text><text x="20" y="{base - 3}" font-size="19">40 entregas</text>')
        for dia, n in Counter(v).items():
            for k in range(n):
                partes.append(f'<circle cx="{x0 + dia * passo}" cy="{base - k * (2 * raio - 1.4)}" r="{raio}" fill="{cor}"/>')
        for d in range(0, 31, 5):
            partes.append(f'<text x="{x0 + d * passo}" y="{base + 48}" text-anchor="middle" font-size="18" fill="var(--fraco)">{d}</text>')
        media, mediana = statistics.mean(v), statistics.median(v)
        xm, xd = x0 + media * passo, x0 + mediana * passo
        topo = base - 150
        partes.append(f'<line x1="{xm}" y1="{topo + 20}" x2="{xm}" y2="{base + 8}" stroke="var(--pessoa)" stroke-width="4" stroke-dasharray="8 5"/>')
        partes.append(f'<text x="{x0 + 8.6 * passo}" y="{topo + 34}" fill="var(--pessoa)" font-weight="800">média {br(media, 1)}</text>')
        partes.append(f'<path d="M{xd} {base + 9} l-11 18 h22 z" fill="var(--risco)"/>')
        partes.append(f'<text x="{x0 + 8.6 * passo}" y="{topo + 64}" fill="var(--risco)" font-weight="800">mediana {br(mediana)}</text>')
    partes.append(f'<line x1="{x0 + 7 * passo + 14}" y1="34" x2="{x0 + 7 * passo + 14}" y2="460" stroke="currentColor" stroke-width="2" stroke-dasharray="3 6"/>')
    partes.append(f'<text x="{x0 + 7 * passo + 22}" y="24" font-size="19">prazo prometido: 7 dias</text>')
    partes.append(f'<text x="{x0 + 31 * passo}" y="526" text-anchor="end" font-size="19" fill="var(--fraco)">dias até a entrega</text>')
    return ('<svg viewBox="0 0 1100 532" role="img" aria-label="Dias de cada entrega das duas transportadoras, com média e mediana" '
            'style="width:100%;height:auto;max-height:455px;font-size:23px" fill="currentColor">' + "".join(partes) + "</svg>")


def svg_quartis(series, rotulos):
    """Diagrama de caixa das duas transportadoras."""
    x0, passo = 190, 29
    partes = []
    for i, (nome, v) in enumerate(zip(rotulos, series)):
        y = 62 + i * 98
        cor = "var(--maquina)" if i == 0 else "var(--ok)"
        q1, q2, q3 = quartis(v)
        aiq = q3 - q1
        dentro = [x for x in v if q1 - 1.5 * aiq <= x <= q3 + 1.5 * aiq]
        partes.append(f'<text x="20" y="{y + 8}" font-weight="800">{nome}</text>')
        partes.append(f'<line x1="{x0 + min(dentro) * passo}" y1="{y}" x2="{x0 + max(dentro) * passo}" y2="{y}" stroke="currentColor" stroke-width="3"/>')
        partes.append(f'<rect x="{x0 + q1 * passo}" y="{y - 28}" width="{max(aiq * passo, 4)}" height="56" rx="6" fill="{cor}" opacity=".85"/>')
        partes.append(f'<line x1="{x0 + q2 * passo}" y1="{y - 28}" x2="{x0 + q2 * passo}" y2="{y + 28}" stroke="var(--risco)" stroke-width="6"/>')
        for x in v:
            if x not in dentro:
                partes.append(f'<circle cx="{x0 + x * passo}" cy="{y}" r="7" fill="none" stroke="var(--risco)" stroke-width="3"/>')
        partes.append(f'<text x="{x0 + q1 * passo}" y="{y - 38}" font-size="20">metade do meio: {br(q1)} a {br(q3)} dias</text>')
    for d in range(0, 31, 5):
        partes.append(f'<text x="{x0 + d * passo}" y="220" text-anchor="middle" font-size="18" fill="var(--fraco)">{d}</text>')
    partes.append(f'<text x="{x0 - 20}" y="220" text-anchor="end" font-size="19" fill="var(--fraco)">dias</text>')
    return ('<svg viewBox="0 0 1100 228" role="img" aria-label="Diagrama de caixa dos prazos das duas transportadoras" '
            'style="width:100%;height:auto;font-size:23px" fill="currentColor">' + "".join(partes) + "</svg>")


def svg_dois_graficos(a, b, base_cortada):
    """Os mesmos dois números com a base no zero e com o eixo cortado."""
    partes = []
    for k, (titulo, base) in enumerate((("Eixo a partir do zero", 0), (f"Eixo a partir de {base_cortada}", base_cortada))):
        x = 60 + k * 560
        partes.append(f'<text x="{x}" y="34" font-weight="800">{titulo}</text>')
        partes.append(f'<line x1="{x}" y1="300" x2="{x + 450}" y2="300" stroke="currentColor" stroke-width="2"/>')
        for i, (rotulo, v) in enumerate((("janeiro", a), ("dezembro", b))):
            h = 230 * (v - base) / (b - base)
            bx = x + 60 + i * 200
            cor = "var(--fraco)" if i == 0 else "var(--maquina)"
            partes.append(f'<rect x="{bx}" y="{300 - h:.0f}" width="130" height="{h:.0f}" fill="{cor}"/>')
            partes.append(f'<text x="{bx + 65}" y="{290 - h:.0f}" text-anchor="middle" font-weight="800">{v}</text>')
            partes.append(f'<text x="{bx + 65}" y="330" text-anchor="middle">{rotulo}</text>')
    return ('<svg viewBox="0 0 1100 340" role="img" aria-label="Vendas de janeiro e dezembro com o eixo no zero e com o eixo cortado" '
            'style="width:100%;height:auto;max-height:295px;font-size:23px" fill="currentColor">' + "".join(partes) + "</svg>")


def svg_conclusao(v):
    """Gráfico final: proporção de entregas por faixa de prazo, com rótulos diretos."""
    faixas = [("até 3 dias", lambda d: d <= 3), ("4 a 7 dias", lambda d: 4 <= d <= 7), ("mais de 7 dias", lambda d: d > 7)]
    partes = []
    for i, (nome, fx) in enumerate(faixas):
        p = 100 * sum(1 for d in v if fx(d)) / len(v)
        y = 8 + i * 58
        cor = "var(--risco)" if i == 2 else "var(--fraco)"
        partes.append(f'<text x="250" y="{y + 31}" text-anchor="end" font-weight="700">{nome}</text>')
        partes.append(f'<rect x="265" y="{y}" width="{p * 10.5:.0f}" height="44" rx="6" fill="{cor}"/>')
        partes.append(f'<text x="{280 + p * 10.5:.0f}" y="{y + 32}" font-weight="800">{br(p)}%</text>')
    return ('<svg viewBox="0 0 1100 178" role="img" aria-label="Entregas da TransNorte por faixa de prazo" '
            'style="width:100%;height:auto;font-size:25px" fill="currentColor">' + "".join(partes) + "</svg>")


def html(nome, conteudo):
    (CAP / f"_explorar-{nome}.qmd").write_text("```{=html}\n" + conteudo + "\n```\n", encoding="utf-8", newline="\n")


def substituir_dados(nome, dados):
    exp = CAP / f"_explorar-{nome}.qmd"
    if exp.exists():
        t = re.sub(r"const DADOS = .*?;\n", lambda _: f"const DADOS = {json.dumps(dados)};\n", exp.read_text(encoding="utf-8"))
        exp.write_text(t, encoding="utf-8", newline="\n")


def resumo(v, prazo):
    q1, q2, q3 = quartis(v)
    return {"media": statistics.mean(v), "mediana": q2, "q1": q1, "q3": q3,
            "atrasadas": sum(1 for x in v if x > prazo), "maior": max(v)}


def main():
    norte, sul = entregas()
    gravar(PASTA / "entregas.csv", ["pedido", "transportadora", "dias"],
           [[f"E{i:03d}", "TransNorte" if i <= 40 else "ViaSul", d] for i, d in enumerate(norte + sul, 1)])
    vendas, anuncios = mensal()
    gravar(PASTA / "mensal.csv", ["mes", "vendas_mil", "anuncios_mil"], [[f"2026-{i:02d}", v, a] for i, (v, a) in enumerate(zip(vendas, anuncios), 1)])

    n, s = resumo(norte, 7), resumo(sul, 7)
    base = 495
    cresc_real = 100 * (vendas[-1] - vendas[0]) / vendas[0]
    cresc_desenho = 100 * ((vendas[-1] - base) - (vendas[0] - base)) / (vendas[0] - base)
    valores = {
        "média TransNorte": br(n["media"], 1), "média ViaSul": br(s["media"], 1),
        "mediana TransNorte": br(n["mediana"]), "mediana ViaSul": br(s["mediana"]),
        "soma TransNorte": br(sum(norte)), "soma ViaSul": br(sum(sul)),
        "atrasadas TransNorte": br(n["atrasadas"]), "atrasadas ViaSul": br(s["atrasadas"]),
        "% atrasadas TransNorte": br(100 * n["atrasadas"] / 40) + "%", "% atrasadas ViaSul": br(100 * s["atrasadas"] / 40, 1) + "%",
        "q TransNorte": f"{br(n['q1'])} a {br(n['q3'])}", "q ViaSul": f"{br(s['q1'])} a {br(s['q3'])}",
        "maior TransNorte": br(n["maior"]), "maior ViaSul": br(s["maior"]),
        "vendas janeiro": br(vendas[0]), "vendas dezembro": br(vendas[-1]),
        "crescimento das vendas": br(cresc_real, 1) + "%",
        "crescimento no desenho": br(cresc_desenho) + "%",
        "fator de distorção": br(cresc_desenho / cresc_real),
        "anúncios janeiro": br(anuncios[0]), "anúncios dezembro": br(anuncios[-1]),
        "crescimento dos anúncios": br(100 * (anuncios[-1] - anuncios[0]) / anuncios[0]) + "%",
    }
    for k, v in valores.items():
        print(f"{k}: {v}")
    assert n["media"] > s["media"] and n["mediana"] < s["mediana"]

    html("fig-pontos", svg_pontos([norte, sul], ["TransNorte", "ViaSul"]))
    html("fig-caixa", svg_quartis([norte, sul], ["TransNorte", "ViaSul"]))
    html("fig-eixo", svg_dois_graficos(vendas[0], vendas[-1], base))
    html("fig-final", svg_conclusao(norte))
    substituir_dados("media", {"normais": [d for d in norte if d <= 7], "atrasos": sorted(d for d in norte if d > 7)})
    substituir_dados("eixo", {"meses": MESES, "vendas": vendas, "anuncios": anuncios})

    r = random.Random(23)
    a = [r.choice([3, 4, 4, 5, 5, 5, 6]) for _ in range(44)] + [21, 26, 33, 38, 45, 52]
    b = [r.choice([6, 7, 7, 8, 8, 8, 9, 10]) for _ in range(49)] + [13]
    r.shuffle(a)
    r.shuffle(b)
    gravar(DESAFIO / "chamados.csv", ["chamado", "equipe", "horas"],
           [[f"H{i:03d}", "Azul" if i <= 50 else "Verde", h] for i, h in enumerate(a + b, 1)])
    for nome, v in (("Azul", a), ("Verde", b)):
        print("desafio", nome, resumo(v, 12))

    capitulo = CAP / "explorar.qmd"
    if capitulo.exists():
        texto = capitulo.read_text(encoding="utf-8") + "".join(f.read_text(encoding="utf-8") for f in CAP.glob("_explorar-fig-*.qmd"))
        fora = ["soma TransNorte", "soma ViaSul"]
        faltam = [f"{k} = {v}" for k, v in valores.items() if k not in fora and v not in texto]
        faltam += [f"{k} = {valores[k]}" for k in fora if valores[k] not in texto]
        if faltam:
            sys.exit("Números que não aparecem no capítulo: " + "; ".join(faltam))
        print(f"Conferido: {len(valores)} números calculados aparecem em explorar.qmd e nas figuras.")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
