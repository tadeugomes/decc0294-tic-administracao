"""Gera os dados fictícios do capítulo "Do registro à consulta" e confere os números do texto.

Uso: python dados/consulta/gerar.py
Grava os CSV desta pasta, os do desafio (desafios/consulta/), a figura do capítulo e o
bloco de dados do experimento. Ao final, confere se os números calculados aparecem no .qmd.
"""
import csv
import json
import random
import re
import sqlite3
import sys
from pathlib import Path

PASTA = Path(__file__).resolve().parent
RAIZ = PASTA.parent.parent
DESAFIO = RAIZ / "desafios" / "consulta"
REGIOES = ["Norte", "Sul", "Centro", "Leste"]
NOMES = ["Bacuri", "Jussara", "Cajá", "Murici", "Babaçu", "Juçara", "Cupuaçu", "Buriti", "Sapoti", "Pitomba",
         "Ingá", "Mangaba", "Tucum", "Abricó", "Carnaúba", "Jenipapo", "Guabiraba", "Oiticica", "Pequi", "Mandacaru",
         "Umbu", "Seriguela", "Araçá", "Jatobá", "Andiroba", "Copaíba", "Macaúba", "Marajá", "Sumaúma", "Taperebá"]


def gravar(caminho, colunas, linhas):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(colunas)
        w.writerows(linhas)


def base(semente, mes, total_pedidos, repetido, n_repetido, desconhecidos, vazios):
    """Pedidos de um mês e o cadastro de clientes, com uma linha repetida no cadastro."""
    r = random.Random(semente)
    clientes = []
    for i, nome in enumerate(NOMES, 1):
        clientes.append([f"C{i:02d}", f"Mercadinho {nome}", REGIOES[(i - 1) % 4]])
    ids = [c[0] for c in clientes]
    donos = [repetido] * n_repetido + [f"C{31 + k % 3:02d}" for k in range(desconhecidos)] + [""] * vazios
    outros = [i for i in ids if i != repetido]
    donos += [r.choice(outros) for _ in range(total_pedidos - len(donos))]
    r.shuffle(donos)
    regiao = {c[0]: c[2] for c in clientes}
    peso = {"Norte": 1.22, "Sul": 1.0, "Centro": 0.86, "Leste": 0.78}
    dias = sorted(r.randint(1, 30) for _ in donos)
    pedidos = []
    for n, (dia, dono) in enumerate(zip(dias, donos), 1):
        valor = r.randrange(240, 1900, 10)
        valor = int(round(valor * peso.get(regiao.get(dono, "Sul"), 1.0), -1))
        if dono == repetido:
            valor = int(round(valor * 1.25, -1))
        pedidos.append([f"P{n:03d}", f"2026-{mes:02d}-{dia:02d}", dono, valor])
    original = next(c for c in clientes if c[0] == repetido)
    clientes.insert(17, [repetido, original[1].upper() + " LTDA", original[2]])
    return pedidos, clientes


def consultar(pedidos, clientes, sql):
    bd = sqlite3.connect(":memory:")
    bd.execute("CREATE TABLE pedidos (pedido TEXT, data TEXT, id_cliente TEXT, valor INTEGER)")
    bd.execute("CREATE TABLE clientes (id_cliente TEXT, nome TEXT, regiao TEXT)")
    bd.executemany("INSERT INTO pedidos VALUES (?,?,?,?)", [[a, b, c or None, d] for a, b, c, d in pedidos])
    bd.executemany("INSERT INTO clientes VALUES (?,?,?)", clientes)
    return bd.execute(sql).fetchall()


SQL_ERRADA = """SELECT c.regiao, COUNT(*), SUM(p.valor)
FROM pedidos p
JOIN clientes c ON p.id_cliente = c.id_cliente
GROUP BY c.regiao
ORDER BY SUM(p.valor) DESC"""

SQL_CERTA = """SELECT COALESCE(c.regiao, 'sem cadastro'), COUNT(*), SUM(p.valor)
FROM pedidos p
LEFT JOIN (SELECT DISTINCT id_cliente, regiao FROM clientes) c
  ON p.id_cliente = c.id_cliente
GROUP BY 1
ORDER BY SUM(p.valor) DESC"""


def br(n, casas=0):
    return f"{n:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def figura(certo, errado):
    """Barras horizontais: total correto por região, com a marca do relatório errado."""
    ordem = [r for r, _, _ in consultar_certo_ordem]
    maximo = max(list(certo.values()) + list(errado.values()))
    x0, largura = 190, 560
    partes = []
    for i, reg in enumerate(ordem):
        y = 46 + i * 66
        w = largura * certo[reg] / maximo
        cor = "var(--risco)" if reg == "sem cadastro" else "var(--maquina)"
        partes.append(f'<text x="{x0 - 12}" y="{y + 27}" text-anchor="end" font-weight="700">{reg}</text>')
        partes.append(f'<rect x="{x0}" y="{y}" width="{w:.0f}" height="40" rx="6" fill="{cor}"/>')
        fim = x0 + w
        if reg in errado:
            xe = x0 + largura * errado[reg] / maximo
            partes.append(f'<rect x="{xe - 3:.0f}" y="{y - 7}" width="6" height="54" rx="2" fill="var(--pessoa)"/>')
            fim = max(fim, xe)
        rotulo = f"R$ {br(certo[reg])}"
        if reg in errado and errado[reg] != certo[reg]:
            rotulo += f'<tspan fill="var(--pessoa)">  · relatório: {br(errado[reg])}</tspan>'
        partes.append(f'<text x="{fim + 14:.0f}" y="{y + 27}">{rotulo}</text>')
    alt = 46 + len(ordem) * 66
    svg = (f'<svg viewBox="0 0 1160 {alt}" role="img" aria-label="Total de setembro por região, correto e no relatório" '
           f'style="width:100%;height:auto;font-size:24px" fill="currentColor">'
           f'<rect x="{x0}" y="6" width="26" height="16" rx="3" fill="var(--maquina)"/><text x="{x0 + 34}" y="22">total correto</text>'
           f'<rect x="{x0 + 214}" y="3" width="6" height="22" rx="2" fill="var(--pessoa)"/><text x="{x0 + 228}" y="22">o que o relatório mostrava</text>'
           + "".join(partes) + "</svg>")
    (RAIZ / "capitulos" / "_consulta-fig-regioes.qmd").write_text("```{=html}\n" + svg + "\n```\n", encoding="utf-8", newline="\n")


def main():
    global consultar_certo_ordem
    pedidos, clientes = base(semente=14, mes=9, total_pedidos=180, repetido="C02", n_repetido=15, desconhecidos=6, vazios=3)
    gravar(PASTA / "pedidos.csv", ["pedido", "data", "id_cliente", "valor"], pedidos)
    gravar(PASTA / "clientes.csv", ["id_cliente", "nome", "regiao"], clientes)

    errado = consultar(pedidos, clientes, SQL_ERRADA)
    certo = consultar(pedidos, clientes, SQL_CERTA)
    consultar_certo_ordem = certo
    soma = sum(p[3] for p in pedidos)
    interna_linhas = sum(n for _, n, _ in errado)
    relatorio = sum(v for _, _, v in errado)
    ids = {c[0] for c in clientes}
    sem_par = [p for p in pedidos if p[2] not in ids]
    repetidos = [p for p in pedidos if p[2] == "C02"]
    valores = {
        "linhas em pedidos": br(len(pedidos)),
        "linhas em clientes": br(len(clientes)),
        "clientes distintos": br(len(ids)),
        "total dos pedidos": br(soma),
        "total do relatório": br(relatorio),
        "diferença": br(relatorio - soma),
        "linhas na junção interna": br(interna_linhas),
        "sem par": br(len(sem_par)),
        "valor sem par": br(sum(p[3] for p in sem_par)),
        "pedidos do cliente repetido": br(len(repetidos)),
        "valor do cliente repetido": br(sum(p[3] for p in repetidos)),
        "completude do id (%)": br(100 * sum(1 for p in pedidos if p[2]) / len(pedidos), 1),
        "ids preenchidos": br(sum(1 for p in pedidos if p[2])),
        "ids fora do cadastro": br(sum(1 for p in pedidos if p[2] and p[2] not in ids)),
        "ids vazios": br(sum(1 for p in pedidos if not p[2])),
        "pedidos com par": br(len(pedidos) - len(sem_par)),
    }
    for reg, n, v in certo:
        valores[f"correto {reg}"] = br(v)
    for reg, n, v in errado:
        valores[f"relatório {reg}"] = br(v)
    for k, v in valores.items():
        print(f"{k}: {v}")
    assert errado[0][0] != certo[0][0], "o relatório errado deve trocar a região líder"
    assert sum(v for _, _, v in certo) == soma and sum(n for _, n, _ in certo) == len(pedidos)

    figura({r: v for r, _, v in certo}, {r: v for r, _, v in errado})

    # recorte pequeno, usado no experimento
    rec_p = [["P1", "2026-09-02", "C1", 400], ["P2", "2026-09-03", "C2", 900], ["P3", "2026-09-05", "C3", 650],
             ["P4", "2026-09-08", "C2", 700], ["P5", "2026-09-11", "C9", 500], ["P6", "2026-09-15", "C4", 300],
             ["P7", "2026-09-19", "", 250], ["P8", "2026-09-24", "C1", 800]]
    rec_c = [["C1", "Bacuri", "Norte"], ["C2", "Jussara", "Sul"], ["C2", "JUSSARA LTDA", "Sul"],
             ["C3", "Cajá", "Centro"], ["C4", "Murici", "Leste"]]
    gravar(PASTA / "recorte-pedidos.csv", ["pedido", "data", "id_cliente", "valor"], rec_p)
    gravar(PASTA / "recorte-clientes.csv", ["id_cliente", "nome", "regiao"], rec_c)
    exp = RAIZ / "capitulos" / "_consulta-juncao.qmd"
    if exp.exists():
        dados = json.dumps({"pedidos": [[p[0], p[2], p[3]] for p in rec_p], "clientes": rec_c}, ensure_ascii=False)
        t = re.sub(r"const DADOS = .*?;\n", lambda _: f"const DADOS = {dados};\n", exp.read_text(encoding="utf-8"))
        exp.write_text(t, encoding="utf-8", newline="\n")
    valores["recorte: total"] = br(sum(p[3] for p in rec_p))

    # desafio: outubro, outra semente
    dp, dc = base(semente=27, mes=10, total_pedidos=150, repetido="C07", n_repetido=12, desconhecidos=4, vazios=2)
    gravar(DESAFIO / "pedidos.csv", ["pedido", "data", "id_cliente", "valor"], dp)
    gravar(DESAFIO / "clientes.csv", ["id_cliente", "nome", "regiao"], dc)
    valores["desafio: pedidos"] = br(len(dp))
    print("desafio:", consultar(dp, dc, SQL_CERTA), "errado:", consultar(dp, dc, SQL_ERRADA))

    capitulo = RAIZ / "capitulos" / "consulta.qmd"
    if capitulo.exists():
        texto = capitulo.read_text(encoding="utf-8")
        no_texto = ["linhas em pedidos", "linhas em clientes", "clientes distintos", "total dos pedidos",
                    "total do relatório", "diferença", "linhas na junção interna", "sem par", "valor sem par",
                    "pedidos do cliente repetido", "valor do cliente repetido", "completude do id (%)",
                    "ids preenchidos", "ids fora do cadastro", "ids vazios", "pedidos com par", "desafio: pedidos"]
        no_texto += [k for k in valores if k.startswith("correto ")]
        faltam = [f"{k} = {valores[k]}" for k in no_texto if valores[k] not in texto]
        if faltam:
            sys.exit("Números que não aparecem no capítulo: " + "; ".join(faltam))
        print(f"Conferido: {len(no_texto)} números calculados aparecem em consulta.qmd.")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
