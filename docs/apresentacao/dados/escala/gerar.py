"""Gera os comentários fictícios do capítulo "Ler em escala", as figuras e confere os números.

Uso: python dados/escala/gerar.py
Os rótulos da "máquina" são SIMULADOS: nenhum modelo de linguagem foi usado. Os erros foram
programados (mais frequentes nas mensagens curtas do WhatsApp) para que o capítulo possa medi-los.
"""
import csv
import json
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

PASTA = Path(__file__).resolve().parent
RAIZ = PASTA.parent.parent
CAP = RAIZ / "capitulos"
DESAFIO = RAIZ / "desafios" / "escala"
CATS = ["Entrega", "Cobrança", "Produto", "Atendimento"]
CANAIS = ["site", "e-mail", "WhatsApp"]

FORMAIS = {
    "Entrega": ["O pedido {n} chegou com {d} dias de atraso.", "A encomenda {n} foi deixada no endereço errado.",
                "Até hoje não recebi o pedido {n}.", "A caixa do pedido {n} chegou amassada e aberta.",
                "O rastreio do pedido {n} está parado há {d} dias.", "Marcaram o pedido {n} como entregue, mas nada chegou."],
    "Cobrança": ["Fui cobrado duas vezes pelo pedido {n}.", "O valor debitado no pedido {n} é maior que o anunciado.",
                 "O estorno do pedido {n} não apareceu depois de {d} dias.", "O cupom não foi descontado na cobrança do pedido {n}.",
                 "Recebi boleto do pedido {n}, que já paguei.", "Cancelei o pedido {n} e a parcela continua sendo cobrada."],
    "Produto": ["O liquidificador do pedido {n} parou de funcionar em {d} dias.", "A cor do item do pedido {n} é diferente da foto.",
                "O produto do pedido {n} veio com peça faltando.", "A panela do pedido {n} descascou no primeiro uso.",
                "O tamanho do item do pedido {n} não corresponde ao anunciado.", "A qualidade do tecido do pedido {n} é muito inferior."],
    "Atendimento": ["Abri um chamado há {d} dias e ninguém respondeu.", "O atendente encerrou a conversa sem ouvir a pergunta.",
                    "Transferiram meu contato entre {d} setores sem resposta.", "Fui tratado com grosseria ao pedir uma informação.",
                    "O telefone de suporte chama e ninguém atende.", "Recebi respostas automáticas que não têm relação com a pergunta."],
}
CURTAS = {
    "Entrega": ["cade meu pedido??", "nada do pedido {n} ainda", "{d} dias esperando, parabens pela rapidez", "entregaram no vizinho de novo",
                "caixa veio toda destruida", "diz entregue. entregue pra quem?"],
    "Cobrança": ["cobraram 2x e ninguem resolve", "adorei pagar duas vezes, obrigado", "cade meu estorno?? ja falei com 3 atendentes",
                 "mando msg sobre o boleto e nada", "o desconto sumiu na hora de pagar", "continuam descontando a parcela do {n}"],
    "Produto": ["veio quebrado", "otimo, durou {d} dias inteiros", "nao é nada igual a foto", "faltou peça, como monto isso?",
                "ja descascou tudo", "tecido parece papel"],
    "Atendimento": ["ninguem responde aqui", "que atendimento maravilhoso, so o robo fala", "{d} dias sem retorno", "atendente muito grosso",
                    "so me jogam de um lado pro outro", "vcs leem o que a gente escreve?"],
}
# quantos comentários de cada categoria em cada canal (referência)
MISTURA = {"site": [200, 100, 130, 70], "e-mail": [80, 110, 70, 40], "WhatsApp": [80, 170, 60, 90]}
# chance de erro da máquina simulada, por canal e categoria, e para onde o erro vai
ERRO = {"site": [0.04, 0.05, 0.05, 0.08], "e-mail": [0.07, 0.10, 0.07, 0.10], "WhatsApp": [0.12, 0.48, 0.15, 0.20]}
DESTINO = {"Entrega": ["Atendimento", "Produto"], "Cobrança": ["Atendimento", "Atendimento", "Atendimento", "Entrega"],
           "Produto": ["Entrega"], "Atendimento": ["Entrega", "Cobrança"]}


def gravar(caminho, colunas, linhas):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(colunas)
        w.writerows(linhas)


def br(n, casas=0):
    return f"{n:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def comentarios(semente, mistura, prefixo="M"):
    r = random.Random(semente)
    linhas = []
    for canal in CANAIS:
        bloco = []
        for cat, n in zip(CATS, mistura[canal]):
            modelos = CURTAS[cat] if canal == "WhatsApp" else FORMAIS[cat]
            for _ in range(n):
                texto = r.choice(modelos).format(n=r.randint(1000, 9999), d=r.randint(3, 20))
                maquina = cat
                if r.random() < ERRO[canal][CATS.index(cat)]:
                    maquina = r.choice(DESTINO[cat])
                bloco.append([canal, texto, cat, maquina])
        r.shuffle(bloco)
        linhas += bloco
    return [[f"{prefixo}{i:04d}", *l] for i, l in enumerate(linhas, 1)]


def acerto(linhas):
    return sum(1 for l in linhas if l[3] == l[4]) / len(linhas)


def kappa(pares):
    n = len(pares)
    po = sum(1 for a, b in pares if a == b) / n
    ca, cb = Counter(a for a, _ in pares), Counter(b for _, b in pares)
    pe = sum(ca[c] * cb[c] for c in CATS) / n ** 2
    return po, pe, (po - pe) / (1 - pe)


def wilson(p, n, z=1.96):
    centro = (p + z * z / (2 * n)) / (1 + z * z / n)
    meia = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centro - meia, centro + meia


SVG = '<svg viewBox="0 0 {w} {h}" role="img" aria-label="{a}" style="width:100%;height:auto;font-size:{f}px" fill="currentColor">'


def svg_sorteio(linhas, sorteados):
    """Um quadrado por comentário, na ordem do arquivo: amostra sorteada e amostra das primeiras linhas."""
    partes = []
    for k, (titulo, marcados, cor) in enumerate((("As 120 primeiras linhas", {l[0] for l in linhas[:120]}, "var(--risco)"),
                                                  ("120 sorteadas", sorteados, "var(--ok)"))):
        x0 = 20 + k * 580
        partes.append(f'<text x="{x0}" y="28" font-weight="800">{titulo}</text>')
        for i, l in enumerate(linhas):
            x, y = x0 + (i % 40) * 13.5, 44 + (i // 40) * 8
            partes.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="11" height="6" fill="{cor if l[0] in marcados else "var(--linha)"}"/>')
        for canal, ini, fim in (("site", 0, 500), ("e-mail", 500, 800), ("WhatsApp", 800, 1200)):
            y = 44 + (ini + fim) / 80 * 8
            partes.append(f'<text x="{x0 + 545}" y="{y:.0f}" font-size="17" text-anchor="middle" transform="rotate(90 {x0 + 545} {y:.0f})">{canal}</text>')
    return SVG.format(w=1160, h=286, a="1.200 quadrados: as primeiras 120 linhas são todas do site; as 120 sorteadas se espalham pelos três canais", f=24) + "".join(partes) + "</svg>"


def svg_matriz(pares):
    partes = ['<text x="680" y="26" text-anchor="middle" font-weight="800">o que a máquina marcou</text>',
              '<text x="20" y="66" font-weight="800">o que a pessoa marcou</text>']
    conta = Counter(pares)
    for j, c in enumerate(CATS):
        partes.append(f'<text x="{365 + j * 185 + 45}" y="66" text-anchor="middle">{c}</text>')
    partes.append('<text x="1120" y="66" text-anchor="middle" font-weight="800">total</text>')
    for i, a in enumerate(CATS):
        y = 80 + i * 62
        partes.append(f'<text x="315" y="{y + 39}" text-anchor="end">{a}</text>')
        for j, b in enumerate(CATS):
            n = conta[(a, b)]
            x = 325 + j * 185
            if i == j:
                partes.append(f'<rect x="{x}" y="{y}" width="175" height="56" rx="10" fill="#0d8a6e"/><text x="{x + 87}" y="{y + 39}" text-anchor="middle" fill="#fff" font-weight="800">{n}</text>')
            else:
                op = 0.12 + min(n, 10) / 12 if n else 0.0
                partes.append(f'<rect x="{x}" y="{y}" width="175" height="56" rx="10" fill="var(--risco)" opacity="{op:.2f}" stroke="var(--linha)"/><rect x="{x}" y="{y}" width="175" height="56" rx="10" fill="none" stroke="var(--linha)"/><text x="{x + 87}" y="{y + 39}" text-anchor="middle">{n}</text>')
        partes.append(f'<text x="1120" y="{y + 39}" text-anchor="middle" font-weight="800">{sum(conta[(a, b)] for b in CATS)}</text>')
    partes.append('<text x="315" y="362" text-anchor="end" font-weight="800">total</text>')
    for j, b in enumerate(CATS):
        partes.append(f'<text x="{325 + j * 185 + 87}" y="362" text-anchor="middle" font-weight="800">{sum(conta[(a, b)] for a in CATS)}</text>')
    return SVG.format(w=1160, h=376, a="Matriz de concordância entre pessoa e máquina na amostra de 120", f=25) + "".join(partes) + "</svg>"


def svg_canais(valores):
    partes = []
    for i, (canal, v) in enumerate(valores):
        y = 12 + i * 72
        cor = "var(--risco)" if canal == "WhatsApp" else "var(--maquina)"
        partes.append(f'<text x="190" y="{y + 36}" text-anchor="end" font-weight="700">{canal}</text>')
        partes.append(f'<rect x="205" y="{y}" width="{v * 8.4:.0f}" height="54" rx="6" fill="{cor}"/>')
        partes.append(f'<text x="{220 + v * 8.4:.0f}" y="{y + 36}" font-weight="800">{br(v, 1)}%</text>')
    return SVG.format(w=1160, h=228, a="Acerto da máquina por canal", f=25) + "".join(partes) + "</svg>"


def svg_totais(ref, maq):
    ordem = sorted(CATS, key=lambda c: -ref[c])
    partes = ['<rect x="230" y="4" width="22" height="16" fill="var(--pessoa)"/><text x="260" y="19">referência (pessoa)</text>',
              '<rect x="520" y="4" width="22" height="16" fill="var(--maquina)"/><text x="550" y="19">máquina</text>']
    for i, c in enumerate(ordem):
        y = 36 + i * 78
        partes.append(f'<text x="210" y="{y + 41}" text-anchor="end" font-weight="700">{c}</text>')
        for k, (v, cor) in enumerate(((ref[c], "var(--pessoa)"), (maq[c], "var(--maquina)"))):
            partes.append(f'<rect x="230" y="{y + k * 33}" width="{v * 1.9:.0f}" height="30" rx="4" fill="{cor}"/><text x="{242 + v * 1.9:.0f}" y="{y + k * 33 + 23}">{br(v)}</text>')
    return SVG.format(w=1160, h=350, a="Total por categoria: referência e máquina", f=24) + "".join(partes) + "</svg>"


def main():
    linhas = comentarios(5, MISTURA)
    gravar(PASTA / "comentarios.csv", ["id", "canal", "texto", "referencia", "maquina_simulada"], linhas)
    amostra = random.Random(19).sample(linhas, 120)
    amostra.sort(key=lambda l: l[0])
    gravar(PASTA / "amostra-120.csv", ["id", "canal", "texto", "pessoa", "maquina_simulada"], amostra)

    pares = [(l[3], l[4]) for l in amostra]
    po, pe, k = kappa(pares)
    baixo, alto = wilson(po, 120)
    ref, maq = Counter(l[3] for l in linhas), Counter(l[4] for l in linhas)
    canais = [(c, 100 * acerto([l for l in linhas if l[1] == c])) for c in CANAIS]
    por_canal_amostra = Counter(l[1] for l in amostra)
    conc = sum(1 for a, b in pares if a == b)
    conv = linhas[:120]
    valores = {
        "comentários": br(len(linhas)),
        "concordâncias": br(conc), "concordância": br(100 * po, 1) + "%",
        "esperada ao acaso": br(pe, 3), "po": br(po, 3), "kappa": br(k, 2),
        "intervalo baixo": br(100 * baixo, 1) + "%", "intervalo alto": br(100 * alto, 1) + "%",
        "acerto total": br(100 * acerto(linhas), 1) + "%",
        "conveniência": br(100 * acerto(conv), 1) + "%",
    }
    for c, v in canais:
        valores[f"acerto {c}"] = br(v, 1) + "%"
        valores[f"amostra {c}"] = br(por_canal_amostra[c])
    for c in CATS:
        valores[f"referência {c}"] = br(ref[c])
        valores[f"máquina {c}"] = br(maq[c])
    for c, v in valores.items():
        print(f"{c}: {v}")
    print("conveniência só site:", set(l[1] for l in conv))
    assert max(ref, key=ref.get) != max(maq, key=maq.get)

    def html(nome, conteudo):
        (CAP / f"_escala-{nome}.qmd").write_text("```{=html}\n" + conteudo + "\n```\n", encoding="utf-8", newline="\n")

    html("fig-sorteio", svg_sorteio(linhas, {l[0] for l in amostra}))
    html("fig-matriz", svg_matriz(pares))
    html("fig-canais", svg_canais(canais))
    html("fig-totais", svg_totais(ref, maq))

    # dez comentários do experimento, escolhidos por canal e por tipo de erro
    r = random.Random(2)

    def um(canal, cat, erra, trecho=""):
        c = [l for l in linhas if l[1] == canal and l[3] == cat and (l[3] != l[4]) == erra and trecho in l[2]]
        return r.choice(c)

    dez = [um("site", "Entrega", False), um("WhatsApp", "Cobrança", True, "estorno"), um("e-mail", "Produto", False),
           um("WhatsApp", "Entrega", False, "parabens"), um("WhatsApp", "Cobrança", True, "cobraram 2x"), um("site", "Atendimento", False),
           um("WhatsApp", "Produto", True), um("e-mail", "Cobrança", False), um("WhatsApp", "Atendimento", False, "robo"),
           um("WhatsApp", "Cobrança", False, "duas vezes")]
    exp = CAP / "_escala-codificar.qmd"
    if exp.exists():
        dados = json.dumps([[l[1], l[2], CATS.index(l[3]), CATS.index(l[4])] for l in dez], ensure_ascii=False, separators=(",", ":"))
        t = re.sub(r"const DADOS = .*?;\n", lambda _: f"const DADOS = {dados};\n", exp.read_text(encoding="utf-8"))
        exp.write_text(t, encoding="utf-8", newline="\n")

    # desafio
    d = comentarios(31, {"site": [30, 18, 20, 12], "e-mail": [12, 18, 12, 8], "WhatsApp": [14, 30, 10, 16]}, "D")
    r = random.Random(7)
    r.shuffle(d)
    gravar(DESAFIO / "comentarios.csv", ["id", "canal", "texto"], [l[:3] for l in sorted(d, key=lambda l: l[0])])
    sorteio = sorted(r.sample(d, 40), key=lambda l: l[0])
    gravar(DESAFIO / "amostra.csv", ["id", "canal", "texto"], [l[:3] for l in sorteio])

    capitulo = CAP / "escala.qmd"
    if capitulo.exists():
        texto = capitulo.read_text(encoding="utf-8") + "".join(f.read_text(encoding="utf-8") for f in CAP.glob("_escala-fig-*.qmd"))
        fora = {f"amostra {c}" for c in ()}
        faltam = [f"{k} = {v}" for k, v in valores.items() if k not in fora and v not in texto]
        if faltam:
            sys.exit("Números que não aparecem no capítulo: " + "; ".join(faltam))
        print(f"Conferido: {len(valores) - len(fora)} números calculados aparecem em escala.qmd e nas figuras.")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
