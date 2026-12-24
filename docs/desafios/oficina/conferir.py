"""Confere a pasta da oficina: arquivo original intacto, permissões, resumo e versões gravadas."""
import hashlib
import json
import re
import sys
from pathlib import Path

PASTA = Path(__file__).resolve().parent
ORIGINAL = "775ed42889fbf87b19c6eb441ec92563c0a2cf04c37399ef12321ffb4c64a8e4"


def ler(nome):
    caminho = PASTA / nome
    return caminho.read_text(encoding="utf-8-sig", errors="replace") if caminho.exists() else None


def main():
    falhas = []

    cotacoes = ler("cotacoes.csv")
    if cotacoes is None:
        falhas.append("Falta cotacoes.csv na pasta.")
    else:
        linhas = [l.strip() for l in cotacoes.splitlines() if l.strip()]
        if hashlib.sha256("\n".join(linhas).encode()).hexdigest() != ORIGINAL:
            falhas.append("cotacoes.csv foi alterado. No GitHub Desktop, descarte a mudança nesse arquivo.")

    try:
        regras = json.loads(ler("opencode.json") or "")["permissions"]
        pede = {r.get("action") for r in regras if r.get("effect") == "ask"}
    except (ValueError, KeyError, TypeError, AttributeError):
        pede = set()
    if "edit" not in pede:
        falhas.append("opencode.json precisa de uma regra com action edit e effect ask.")

    resumo = ler("resumo.md")
    if resumo is None:
        falhas.append("Falta resumo.md.")
    elif not re.search(r"(?<![\d.])2[. ]?300([,.]00)?(?!\d)", resumo):
        falhas.append("O total geral de resumo.md não confere. Refaça a conta item a item.")

    registro = ler(".git/logs/HEAD")
    if registro is None:
        falhas.append("A pasta ainda não é um repositório. Crie-o no GitHub Desktop.")
    elif sum("\tcommit" in l and not l.endswith(": Initial commit") for l in registro.splitlines()) < 2:
        falhas.append("Faltam versões: grave os arquivos iniciais e depois o resumo conferido.")

    return falhas


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    falhas = main()
    print("\n".join(falhas) if falhas else "Confere: ambiente pronto e primeiro trabalho salvo.")
    sys.exit(1 if falhas else 0)
