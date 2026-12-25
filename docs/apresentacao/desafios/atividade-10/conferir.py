"""Confere a atividade 10 recalculando tudo a partir de vagas.csv e mensal.csv e lendo os gráficos SVG."""
import csv
import hashlib
import re
import statistics
import sys
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

PASTA = Path(__file__).resolve().parent


def ler(nome, colunas):
    """Devolve (linhas, []) ou (None, [o que fazer]). Aceita , ou ; como separador."""
    caminho = PASTA / nome
    if not caminho.exists():
        return None, [f"Falta o arquivo {nome}. Peça ao agente que o grave nesta pasta."]
    try:
        texto = [l for l in caminho.read_text(encoding="utf-8-sig", errors="replace").splitlines() if l.strip()]
        if len(texto) < 2:
            return None, [f"{nome} está vazio ou só tem o cabeçalho. Peça ao agente que o grave de novo."]
        separador = ";" if texto[0].count(";") > texto[0].count(",") else ","
        linhas = [{(k or "").strip().lower(): (v or "").strip() for k, v in linha.items() if k is not None}
                  for linha in csv.DictReader(texto, delimiter=separador)]
    except (OSError, csv.Error):
        return None, [f"Não consegui ler {nome}. Peça ao agente que o grave de novo, como CSV em UTF-8."]
    faltam = [c for c in colunas if c not in linhas[0]]
    if faltam:
        return None, [f"Em {nome} faltam as colunas: {', '.join(faltam)}."]
    return linhas, []


def numero(texto):
    t = re.sub(r"[^\d,.\-]", "", str(texto))
    if "," in t:
        t = t.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"-?[1-9]\d{0,2}(\.\d{3})+", t):
        t = t.replace(".", "")
    try:
        return float(t)
    except ValueError:
        return None


def perto(texto, valor, folga=0.005):
    lido = numero(texto)
    return lido is not None and abs(lido - valor) <= folga


def chave(texto):
    sem = unicodedata.normalize("NFKD", texto or "").encode("ascii", "ignore").decode()
    return re.sub(r"[\s_\-]+", " ", sem).strip().lower()


def intacto(nome, resumo):
    caminho = PASTA / nome
    if not caminho.exists():
        return [f"Falta {nome} nesta pasta. No GitHub Desktop, descarte a exclusão ou copie o arquivo de novo."]
    linhas = [l.strip() for l in caminho.read_text(encoding="utf-8-sig", errors="replace").splitlines() if l.strip()]
    if hashlib.sha256("\n".join(linhas).encode()).hexdigest() != resumo:
        return [f"{nome} foi alterado. No GitHub Desktop, descarte a mudança nesse arquivo."]
    return []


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
            return [f"Grave duas versões que comecem por 'Atividade {numero_atividade:02d}:' (a inicial e a conferida)."]
    if any((pasta / ".git").exists() for pasta in (PASTA, *PASTA.parents)):
        return [f"Ainda não há versão gravada. Grave duas versões que comecem por 'Atividade 10:'."]
    return ["A pasta não está num repositório. Copie-a para dentro do seu repositório laboratorio-ia."]


TESTES, NUMERO = 5, 10
CONFERE = "Confere: resumo, dispersão, pontos, eixos, título, registro e versões."
META = 40


def ler_svg(nome):
    caminho = PASTA / nome
    if not caminho.exists():
        return None, [f"Falta o gráfico {nome}. Peça ao agente que o grave nesta pasta."]
    try:
        raiz = ET.fromstring(caminho.read_bytes())
    except (ET.ParseError, ValueError):
        return None, [f"{nome} não abre como SVG. Peça ao agente que o corrija e grave de novo."]
    return [(e.tag.split("}")[-1], e) for e in raiz.iter()], []


def por_consultoria():
    vagas, _ = ler("vagas.csv", ["vaga", "consultoria", "dias"])
    grupos = {}
    for v in vagas:
        grupos.setdefault(chave(v["consultoria"]), (v["consultoria"], []))[1].append(float(v["dias"]))
    return vagas, grupos


def quartis(valores, metodo):
    q1, _, q3 = statistics.quantiles(valores, n=4, method=metodo)
    fora = sum(1 for v in valores if v < q1 - 1.5 * (q3 - q1) or v > q3 + 1.5 * (q3 - q1))
    return q1, q3, fora


def linhas_das_consultorias(nome, colunas, grupos):
    linhas, falhas = ler(nome, ["consultoria", *colunas])
    if falhas:
        return {}, falhas
    lidas = {chave(l["consultoria"]).replace("consultoria ", ""): l for l in linhas}
    return lidas, [f"Em {nome} falta a linha da consultoria {grupos[k][0]}." for k in grupos if k not in lidas]


def conferir_resumo(grupos):
    lidas, falhas = linhas_das_consultorias("resumo.csv", ["media", "mediana"], grupos)
    for k, (nome, v) in grupos.items():
        if k not in lidas:
            continue
        if not perto(lidas[k]["media"], statistics.mean(v), 0.05):
            falhas.append(f"resumo.csv, {nome}: a média não confere.")
        if not perto(lidas[k]["mediana"], statistics.median(v)):
            falhas.append(f"resumo.csv, {nome}: a mediana não confere.")
    return falhas


def conferir_dispersao(grupos):
    colunas = ["q1", "q3", "atipicos", "acima_da_meta"]
    lidas, falhas = linhas_das_consultorias("dispersao.csv", colunas, grupos)
    for k, (nome, v) in grupos.items():
        if k not in lidas:
            continue
        linha = lidas[k]
        aceitos = [quartis(v, m) for m in ("inclusive", "exclusive")]
        if not any(perto(linha["q1"], a[0], 0.05) and perto(linha["q3"], a[1], 0.05) for a in aceitos):
            falhas.append(f"dispersao.csv, {nome}: os quartis não conferem.")
        if numero(linha["atipicos"]) not in [a[2] for a in aceitos]:
            falhas.append(f"dispersao.csv, {nome}: o número de atípicos não confere (regra das 1,5 amplitude).")
        if numero(linha["acima_da_meta"]) != sum(1 for x in v if x > META):
            falhas.append(f"dispersao.csv, {nome}: a contagem de vagas acima de {META} dias não confere.")
    return falhas


def conferir_pontos(vagas):
    elementos, falhas = ler_svg("pontos.svg")
    if falhas:
        return falhas
    pontos = [e for t, e in elementos if t == "circle" and "data-vaga" in e.attrib]
    dias = {v["vaga"]: float(v["dias"]) for v in vagas}
    if sorted(e.get("data-vaga") for e in pontos) != sorted(dias):
        return [f"pontos.svg precisa de um círculo por vaga, cada um com data-vaga: {len(dias)} ao todo. "
                f"Há {len(pontos)}."]
    pares = [(dias[e.get("data-vaga")], numero(e.get("cx", ""))) for e in pontos]
    if any(x is None for _, x in pares):
        return ["Em pontos.svg, todo círculo precisa do atributo cx."]
    md, mx = statistics.mean(d for d, _ in pares), statistics.mean(x for _, x in pares)
    inclinacao = sum((d - md) * (x - mx) for d, x in pares) / sum((d - md) ** 2 for d, _ in pares)
    largura = max(x for _, x in pares) - min(x for _, x in pares)
    if not largura or any(abs(mx + inclinacao * (d - md) - x) > 0.02 * largura for d, x in pares):
        return ["Em pontos.svg, a posição horizontal não é proporcional aos dias. As duas consultorias precisam "
                "da mesma escala em cx, sem transform; valores iguais se empilham na vertical."]
    return []


def alturas(nome, meses):
    elementos, falhas = ler_svg(nome)
    if falhas:
        return None, falhas
    lidas = {chave(e.get("data-mes"))[:3]: numero(e.get("height", "")) for t, e in elementos
             if t == "rect" and "data-mes" in e.attrib}
    if set(lidas) != set(meses) or any(not h or h <= 0 for h in lidas.values()):
        return None, [f"{nome} precisa de uma barra (rect) por mês, com data-mes ({', '.join(meses)}) e height."]
    return [lidas[m] for m in meses], []


def conferir_eixos():
    mensal, _ = ler("mensal.csv", ["mes", "candidaturas"])
    meses = [m["mes"] for m in mensal]
    valores = [float(m["candidaturas"]) for m in mensal]
    zero, falhas = alturas("eixo-zero.svg", meses)
    cortado, falhas_cortado = alturas("eixo-cortado.svg", meses)
    falhas += falhas_cortado
    if zero:
        razoes = [h / v for h, v in zip(zero, valores)]
        if max(razoes) / min(razoes) > 1.03:
            falhas.append("Em eixo-zero.svg, as alturas não são proporcionais aos valores: o eixo começa no zero?")
    if cortado:
        razoes = [h / v for h, v in zip(cortado, valores)]
        if max(razoes) / min(razoes) < 1.2:
            falhas.append("Em eixo-cortado.svg, o eixo não parece cortado. Ele deve começar em 600.")
    if falhas:
        return falhas
    linhas, falhas = ler("distorcao.csv", ["efeito_dados", "efeito_desenho", "fator"])
    if falhas:
        return falhas
    dados = 100 * (valores[-1] - valores[0]) / valores[0]
    desenho = 100 * (cortado[-1] - cortado[0]) / cortado[0]
    if not perto(linhas[0]["efeito_dados"], dados, 0.1):
        falhas.append("distorcao.csv: o efeito nos dados (em %, de janeiro a junho) não confere.")
    if not perto(linhas[0]["efeito_desenho"], desenho, 1):
        falhas.append("distorcao.csv: o efeito no desenho não bate com as alturas de eixo-cortado.svg.")
    if not perto(linhas[0]["fator"], desenho / dados, 0.5):
        falhas.append("distorcao.csv: o fator é o efeito no desenho dividido pelo efeito nos dados.")
    return falhas


def conferir_final():
    elementos, falhas = ler_svg("final.svg")
    if falhas:
        return falhas
    texto = lambda ident: " ".join(" ".join(e.itertext()) for _, e in elementos if e.get("id") == ident).split()
    if len(texto("titulo")) < 6:
        falhas.append('final.svg precisa de um título-conclusão, com id="titulo" e uma frase de pelo menos 6 palavras.')
    if not texto("fonte"):
        falhas.append('final.svg precisa da fonte dos dados, num texto com id="fonte".')
    return falhas


def conferir_trabalho():
    falhas = intacto("vagas.csv", "5550c0ebce7303641e7ba296597c9efe1b7185e39cf2078bad54018f2859bc02")
    falhas += intacto("mensal.csv", "3453ecd6790a172cce8412a3f44dc6763636b5823c33920aa9f76e582dfbd2c5")
    if falhas:
        return falhas
    vagas, grupos = por_consultoria()
    return (conferir_resumo(grupos) + conferir_dispersao(grupos) + conferir_pontos(vagas)
            + conferir_eixos() + conferir_final())


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        falhas = conferir_trabalho() + conferir_registro(TESTES) + conferir_versoes(NUMERO)
    except Exception as erro:  # arquivo em formato inesperado: avisa em vez de mostrar o rastro
        falhas = [f"Não consegui conferir ({type(erro).__name__}). Peça ao agente que grave de novo o último arquivo."]
    print("\n".join(falhas) if falhas else CONFERE)
    sys.exit(1 if falhas else 0)
